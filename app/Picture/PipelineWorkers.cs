using System.Collections.Concurrent;
using System.Runtime.ExceptionServices;

namespace Gia;

/// A bounded ring of jobs. Each worker opens its own state, and failures appear at their requested frame.
public sealed class PipelineWorkers<T> : IDisposable
{
    sealed class Slot : IDisposable
    {
        public readonly SemaphoreSlim Ready = new(0, 1);
        public int Frame;
        public T Value = default!;
        public ExceptionDispatchInfo? Error;
        public void Dispose() => Ready.Dispose();
    }

    readonly IReadOnlyList<int> frames;
    readonly Thread[] threads;
    readonly Slot[] slots;
    readonly BlockingCollection<Slot> work = new();
    readonly CancellationTokenSource stop;
    readonly Func<(Func<int, T> Build, IDisposable? Owner)> open;
    readonly CountdownEvent started;
    ExceptionDispatchInfo? fatal;
    bool disposed, consumed;
    public int Count => threads.Length;

    public PipelineWorkers(IReadOnlyList<int> frames, int workers, Func<(Func<int, T> Build, IDisposable? Owner)> open,
                           CancellationToken cancel = default)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(workers);
        this.frames = frames;
        this.open = open;
        int count = Math.Min(workers, frames.Count);
        stop = CancellationTokenSource.CreateLinkedTokenSource(cancel);
        started = new CountdownEvent(count);
        slots = new Slot[Math.Min(checked(2 * count), frames.Count)];
        threads = new Thread[count];
        try
        {
            for (int i = 0; i < slots.Length; i++)
            {
                slots[i] = new Slot { Frame = frames[i] };
                work.Add(slots[i]);
            }
            for (int i = 0; i < count; i++)
            {
                var thread = new Thread(Run) { IsBackground = true, Name = $"gia-geometry-{i + 1}" };
                thread.Start();
                threads[i] = thread;
            }
            started.Wait(stop.Token);
            fatal?.Throw();
        }
        catch
        {
            Dispose();
            fatal?.Throw();
            throw;
        }
    }

    void Run()
    {
        try
        {
            var (build, owner) = open();
            using (owner)
            {
                started.Signal();
                foreach (var slot in work.GetConsumingEnumerable(stop.Token))
                {
                    try { slot.Value = build(slot.Frame); }
                    catch (Exception ex) { slot.Error = ExceptionDispatchInfo.Capture(ex); }
                    slot.Ready.Release();
                }
            }
        }
        catch (OperationCanceledException) when (stop.IsCancellationRequested) { }
        catch (Exception ex)
        {
            Interlocked.CompareExchange(ref fatal, ExceptionDispatchInfo.Capture(ex), null);
            stop.Cancel();
        }
    }

    public IEnumerable<T> Read()
    {
        ObjectDisposedException.ThrowIf(disposed, this);
        if (consumed) throw new InvalidOperationException("A frame sequence can only be read once.");
        consumed = true;
        if (frames.Count == 0) yield break;
        if (threads.Length == 0)
        {
            var (build, owner) = open();
            using (owner)
                foreach (int f in frames)
                {
                    stop.Token.ThrowIfCancellationRequested();
                    yield return build(f);
                }
            yield break;
        }
        for (int i = 0; i < frames.Count; i++)
        {
            var slot = slots[i % slots.Length];
            try { slot.Ready.Wait(stop.Token); }
            catch (OperationCanceledException)
            {
                fatal?.Throw();
                throw;
            }
            slot.Error?.Throw();
            yield return slot.Value;
            slot.Value = default!;
            int next = i + slots.Length;
            if (next < frames.Count)
            {
                slot.Frame = frames[next];
                work.Add(slot, stop.Token);
            }
        }
    }

    public void Dispose()
    {
        if (disposed) return;
        disposed = true;
        stop.Cancel();
        work.CompleteAdding();
        foreach (var thread in threads) thread?.Join();
        foreach (var slot in slots) slot?.Dispose();
        started.Dispose();
        work.Dispose();
        stop.Dispose();
    }
}
