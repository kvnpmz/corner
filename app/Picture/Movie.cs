using System.Diagnostics;
using System.Text.Json.Nodes;

namespace Gia;

/// Build geometry ahead on dedicated workers while the calling thread owns the graphics context.
public static class Movie
{
    public const string Identity = "app/Picture/Movie.cs@1";
    public const int GeometryWorkers = 3, Buffers = 3;

    /// Run independent calls in parallel, reporting results and failures in call order.
    public static IEnumerable<T> Apart<T>(IEnumerable<Func<T>> calls, int workers = 0, CancellationToken cancel = default)
    {
        var jobs = calls.ToArray();
        int count = workers == 0 ? Capacity.Detect().Workers("current", useful: jobs.Length) : Math.Min(workers, jobs.Length);
        using var pool = new PipelineWorkers<T>(Enumerable.Range(0, jobs.Length).ToArray(), count < 2 ? 0 : count,
            () => (i => jobs[i](), null), cancel);
        foreach (var result in pool.Read()) yield return result;
    }

    public static void CheckPipeline(MovieStats stats, int count) => CheckPipeline(stats.Json(), count);

    /// Refuse incomplete evidence even if the encoder wrote a playable file.
    public static void CheckPipeline(JsonObject stats, int count)
    {
        if (count <= 0 || stats.S("renderer") != Identity || stats.I("meshWorkers") != Math.Min(GeometryWorkers, count) ||
            stats.I("readbacks") != Math.Min(Buffers, count) || !stats.B("encoderThread") ||
            stats["workerFallback"] != null || stats.I("encodedFrames") != count)
            throw new Failure("Missing or incomplete movie pipeline evidence, rebuild through gia build.");
    }

    /// Open a stage on this thread and yield upright RGB pictures in the requested order.
    public static IEnumerable<(int Frame, byte[] Image)> Studio(Context ctx, Performance show, IReadOnlyList<int> frames,
        int width, int samples, bool strict = false, MovieStats? stats = null, int? deliver = null, bool portable = false,
        CancellationToken cancel = default, Renderer? stage = null)
    {
        cancel.ThrowIfCancellationRequested();
        if (stage != null && (!stage.Serves(ctx,show) || stage.InternalWidth != width || stage.Width != (deliver ?? width) ||
            stage.Height != checked((deliver ?? width)*16)/9 || stage.Samples != samples))
            throw new Failure("Reuse a stage only for the active film with the same dimensions and MSAA.");
        portable |= Parts.Painter(ctx).Portable;
        long started = Stopwatch.GetTimestamp();
        if (width < 1 || samples < 0 || deliver is < 1) throw new Failure("Invalid studio dimensions or sampling.");
        foreach (int f in frames)
            if ((uint)f >= show.Plan.Frames) throw new Failure($"Frame {f} outside the edit.");
        stats ??= new();
        int requested = Math.Min(GeometryWorkers, frames.Count);
        stats.Readbacks = Math.Min(Buffers, frames.Count);
        stats.NativeMesh = !portable;
        if (frames.Count == 0) yield break;

        (Func<int, PreparedFrame<PictureFrame>>, IDisposable) OpenWorker()
        {
            using var setup = Mesh.Measure(portable);
            var worker = new Play(ctx, show);
            PreparedFrame<PictureFrame> Prepare(int f)
            {
                var result = Pipeline.Build(f, () => worker.Prepare(f), Blocks, portable: portable);
                if (result.Value.Frame != f) throw new Failure($"Geometry out of order at {f}.");
                return result;
            }
            return (Prepare, worker);
        }

        static IEnumerable<Array> Blocks(PictureFrame picture)
        {
            foreach (var layer in picture.Layers)
                if (layer.Mesh != null)
                    foreach (var block in layer.Mesh.Values) yield return block;
        }

        using var jobs = new PipelineWorkers<PreparedFrame<PictureFrame>>(frames, requested, OpenWorker, cancel);
        stats.MeshWorkers = jobs.Count;
        if (strict && jobs.Count != requested) throw new Failure("Cannot start all production movie workers.");
        using var scope = Mesh.Measure(portable);
        using var play = stage == null ? new Play(ctx, show) : null;
        using var own = play == null ? null : new Renderer(play, width, samples, reuse: true, deliver: deliver, portable: portable);
        var renderer = stage ?? own!;
        int output = deliver ?? width;
        if (renderer.Width != output || renderer.Height != checked(output * 16) / 9 || renderer.Samples != samples)
            throw new Failure("Stage changed requested dimensions or MSAA.");
        stats.Width = renderer.Width;
        stats.Height = renderer.Height;
        stats.Device = renderer.Device;
        stats.Samples = renderer.Samples;
        stats.NativeRGB = renderer.Native;
        stats.ReusedMaps = renderer.ReusedMaps;
        stats.SetupSeconds = Stopwatch.GetElapsedTime(started).TotalSeconds;
        foreach (var image in Pipeline.Pictures(jobs.Read(), frames, renderer.Queue, renderer.Receive, stats, cancel))
            yield return image;
        stats.MovieSeconds = Stopwatch.GetElapsedTime(started).TotalSeconds;
    }

    /// Encode an absolute frame range. Observe the clean picture before applying its captions.
    public static MovieStats Encode(Context ctx, Performance show, string path, int width, int samples,
        int first, int end, string mix, string mode, Action<int, byte[]>? observe = null, SubtitleTrack? burn = null,
        bool production = false, CancellationToken cancel = default, bool portable = false)
    {
        if (first < 0 || first >= end || end > show.Plan.Frames) throw new Failure($"Invalid movie range [{first},{end})");
        if (production && burn == null) throw new Failure("A production movie needs its subtitles.");
        Presets.Check(ctx, path, mode);
        var stats = new MovieStats();
        var frames = Enumerable.Range(first, end - first).ToArray();
        long started = Stopwatch.GetTimestamp();

        IEnumerable<(int Frame, byte[] Image)> Pictures(CancellationToken stop)
        {
            double began=Telemetry.Seconds;
            foreach (var (frame, image) in Studio(ctx, show, frames, width, samples, production, stats, portable: portable, cancel: stop))
            {
                if (Jobs.Worker && (frame%30==0 || frame==end-1)) Console.WriteLine($"{frame} {Telemetry.Seconds-began:F2}");
                observe?.Invoke(frame, image);
                yield return (frame, burn == null ? image : burn.Burn(image, width, frame));
            }
        }

        void Write(Func<int, byte[]> take, CancellationToken stop)
        {
            stats.EncoderThread = true;
            Presets.Encode(ctx, take, path, width, first, end, mix, mode, stop);
        }

        Pipeline.Encode(Pictures, Write, first, end, cancel);
        stats.EncodedFrames = end - first;
        if (production) CheckPipeline(stats, stats.EncodedFrames);
        stats.MovieSeconds = Stopwatch.GetElapsedTime(started).TotalSeconds;
        return stats;
    }
}
