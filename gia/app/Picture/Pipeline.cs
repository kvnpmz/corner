using System.Collections.Concurrent;
using System.Runtime.ExceptionServices;

namespace Gia;

/// A completed geometry job. Its arrays remain owned by this frame until the renderer consumes them.
public readonly record struct PreparedFrame<T>(int Frame, T Value, int Vertices, bool Shared, int NativeBatches);

public static class Pipeline
{
    public const int SlotVertices = 120_000;

    /// Convert a bottom-up RGBA readback to top-down RGB and measure the darkest pixel.
    public static int Rgb24(int width, int height, ReadOnlySpan<byte> rgba, Span<byte> rgb)
    {
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(width);
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(height);
        int length = checked(width * height);
        ArgumentOutOfRangeException.ThrowIfLessThan(rgba.Length, checked(4 * length), nameof(rgba));
        ArgumentOutOfRangeException.ThrowIfLessThan(rgb.Length, checked(3 * length), nameof(rgb));
        if (rgba.Overlaps(rgb)) throw new ArgumentException("Use separate storage for the RGB copy.", nameof(rgb));
        int minimum = 255 * 65536;
        for (int y = 0, k = 0; y < height; y++)
        {
            int i = (height - y - 1) * width * 4;
            for (int x = 0; x < width; x++, i += 4)
            {
                int r = rgb[k++] = rgba[i];
                int g = rgb[k++] = rgba[i + 1];
                int b = rgb[k++] = rgba[i + 2];
                minimum = Math.Min(minimum, 19595 * r + 38470 * g + 7471 * b);
            }
        }
        return (minimum + 32768) >> 16;
    }

    /// Share standard arrays between threads directly. Oversized or nonstandard arrays retain their precision.
    public static PreparedFrame<T> Build<T>(int frame, Func<T> prepare, Func<T, IEnumerable<Array>> blocks,
                                            int capacity = SlotVertices, bool portable = false)
    {
        using var scope = Mesh.Measure(portable);
        T value = prepare();
        int count = 0;
        bool standard = true;
        foreach (var block in blocks(value))
        {
            int rows = block.Rank == 1 ? block.Length / Packed.Stride : block.GetLength(0);
            standard &= block is float[] && block.Length % Packed.Stride == 0 ||
                        block is float[,] && block.GetLength(1) == Packed.Stride;
            count = checked(count + rows);
        }
        return new(frame, value, count, standard && count <= capacity && capacity > 0, scope.NativeBatches);
    }

    /// Queue each GPU download once and consume the oldest slot before allowing reuse.
    public static IEnumerable<(int Frame, byte[] Image)> Pictures<T>(IEnumerable<PreparedFrame<T>> scenes,
        IReadOnlyList<int> frames, Action<T, int> queue, Func<int, byte[]> receive, MovieStats stats,
        CancellationToken cancel = default)
    {
        if (frames.Count == 0) yield break;
        if (stats.Readbacks < 1) throw new Failure("At least one readback buffer is required.");
        Queue<(int Frame, int Slot)> pending = new(stats.Readbacks);
        int index = 0;
        foreach (var scene in scenes)
        {
            cancel.ThrowIfCancellationRequested();
            if (index >= frames.Count || scene.Frame != frames[index])
                throw new Failure($"Geometry out of order at picture {index}.");
            stats.PeakVertices = Math.Max(stats.PeakVertices, scene.Vertices);
            stats.NativeBatches += scene.NativeBatches;
            if (scene.Shared) stats.SharedFrames++;
            int slot = index++ % stats.Readbacks;
            queue(scene.Value, slot);
            pending.Enqueue((scene.Frame, slot));
            if (pending.Count == stats.Readbacks) yield return Receive();
        }
        if (index != frames.Count) throw new Failure($"Geometry stopped at picture {index} of {frames.Count}.");
        while (pending.Count > 0) yield return Receive();

        (int Frame, byte[] Image) Receive()
        {
            cancel.ThrowIfCancellationRequested();
            var (frame, slot) = pending.Dequeue();
            var image = receive(slot);
            if (image.Length != checked(stats.Width * stats.Height * 3))
                throw new Failure($"Wrong RGB readback size at frame {frame}");
            return (frame, image);
        }
    }

    /// Bound the RGB queue and wake the opposite side on producer, consumer or cancellation failure.
    public static void Encode(Func<CancellationToken, IEnumerable<(int Frame, byte[] Image)>> frames,
                              Action<Func<int, byte[]>, CancellationToken> encoder, int first, int end,
                              CancellationToken cancel = default)
    {
        if (end <= first) throw new ArgumentException("Empty encode range.");
        cancel.ThrowIfCancellationRequested();
        using var stop = CancellationTokenSource.CreateLinkedTokenSource(cancel);
        using var queue = new BlockingCollection<(int Frame, byte[] Image)>(3);
        using var complete = new ManualResetEventSlim();
        int received = first;
        ExceptionDispatchInfo? error = null;

        byte[] Take(int expected)
        {
            if (received >= end) throw new Failure("Encoder asked for a frame beyond the end.");
            if (!queue.TryTake(out var item, Timeout.Infinite, stop.Token))
                throw new Failure($"Frame source closed before frame {received}.");
            if (item.Frame != expected || item.Frame != received)
                throw new Failure($"Encoder expected {received}, got {item.Frame} for {expected}");
            if (++received == end) complete.Wait(stop.Token);
            stop.Token.ThrowIfCancellationRequested();
            return item.Image;
        }

        void Fail(Exception ex)
        {
            Interlocked.CompareExchange(ref error, ExceptionDispatchInfo.Capture(ex), null);
            stop.Cancel();
        }

        void Consume()
        {
            try
            {
                encoder(Take, stop.Token);
                if (received != end) throw new Failure("Encoder stopped before the last frame.");
            }
            catch (Exception ex) { Fail(ex); }
        }

        var thread = new Thread(Consume) { IsBackground = true, Name = "gia-encode" };
        thread.Start();
        try
        {
            int produced = 0;
            foreach (var frame in frames(stop.Token))
            {
                if (frame.Frame != first + produced)
                    throw new Failure($"Encoder expected {first + produced}, got {frame.Frame}.");
                if (++produced > end - first) throw new Failure("Frame source supplied extra pictures.");
                queue.Add(frame, stop.Token);
            }
            if (produced != end - first) throw new Failure("Frame source stopped before the last frame.");
            complete.Set();
        }
        catch (Exception ex) { Fail(ex); }
        finally
        {
            queue.CompleteAdding();
            thread.Join();
        }
        cancel.ThrowIfCancellationRequested();
        error?.Throw();
    }
}
