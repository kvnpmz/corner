using System.Collections.Concurrent;
using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
public sealed class MovieSteps : IDisposable
{
    readonly MovieStats stats = new() { Width = 1, Height = 1, Readbacks = 3 };
    readonly List<int> shown = [];
    readonly ConcurrentQueue<int> ready = new();
    readonly ManualResetEventSlim second = new();
    PipelineWorkers<PreparedFrame<float[][]>>? jobs;
    int[] frames = [];
    int drawingThread, encoderThread;
    Vec[] points = [], colours = [];
    Face[] faces = [];
    UV[] uv = [];
    PreparedFrame<float[]> native, portable;
    (int Frame, byte[] Image)[] nativeImages = [], portableImages = [];

    [Given("geometry for multiple pictures is in flight")]
    public void Geometry()
    {
        frames = Enumerable.Range(11, 22).ToArray();
        jobs = new(frames, 3, () => (Build, null));
        Assert.True(second.Wait(TimeSpan.FromSeconds(10)));
    }

    PreparedFrame<float[][]> Build(int f)
    {
        if (f == frames[0] && !second.Wait(TimeSpan.FromSeconds(10))) throw new TimeoutException();
        var scene = Pipeline.Build(f, () => new[] { Material(f), Material(-f), Material(f + 1) }, layers => layers);
        ready.Enqueue(f);
        if (f == frames[1]) second.Set();
        return scene;

        static float[] Material(float value) => Enumerable.Repeat(value, 24).ToArray();
    }

    [When("the rendering stages progress at different speeds")]
    public void Schedule()
    {
        drawingThread = Environment.CurrentManagedThreadId;
        Dictionary<int, byte[]> pending = [];
        void Queue(float[][] layers, int slot)
        {
            Assert.Equal(drawingThread, Environment.CurrentManagedThreadId);
            var f = layers[0][0];
            Assert.All(layers[0], x => Assert.Equal(f, x));
            Assert.All(layers[1], x => Assert.Equal(-f, x));
            Assert.All(layers[2], x => Assert.Equal(f + 1, x));
            pending.Add(slot, [(byte)f, 0, 0]);
        }

        byte[] Receive(int slot)
        {
            Assert.True(pending.Remove(slot, out var result));
            return result;
        }

        Pipeline.Encode(stop => Pipeline.Pictures(jobs!.Read(), frames, Queue, Receive, stats, stop), (take, _) =>
        {
            encoderThread = Environment.CurrentManagedThreadId;
            foreach (int f in frames) shown.Add(take(f)[0]);
        }, frames[0], frames[^1] + 1);
        Assert.Empty(pending);
    }

    [Then("pictures reach the encoder in the requested order")]
    public void InOrder()
    {
        Assert.NotEqual(frames[0], ready.First());
        Assert.Equal(frames, shown);
        Assert.Equal(3, jobs!.Count);
        Assert.NotEqual(drawingThread, encoderThread);
        Assert.Equal(6, stats.PeakVertices);
        Assert.Equal(22, stats.SharedFrames);
        jobs.Dispose();
    }

    [Then("geometry or encoder failure propagates")]
    public void Failures()
    {
        int[] sequence = Enumerable.Range(1, 14).ToArray();
        foreach (int workers in new[] { 0, 3 })
        {
            using var pool = new PipelineWorkers<int>(sequence, workers,
                () => (f => f == 4 ? throw new ArgumentException("rig failed") : f, null));
            using var answers = pool.Read().GetEnumerator();
            foreach (int f in sequence.Take(3))
            {
                Assert.True(answers.MoveNext());
                Assert.Equal(f, answers.Current);
            }
            Assert.Equal("rig failed", Assert.Throws<ArgumentException>(() => answers.MoveNext()).Message);
        }
        var ex = Assert.Throws<IOException>(() => Pipeline.Encode(
            _ => sequence.Select(f => (f, new byte[] { (byte)f })),
            (_, _) => throw new IOException("pipe failed"), 1, 15));
        Assert.Equal("pipe failed", ex.Message);
    }

    [Then("the current production profile rejects a silent fallback to sequential rendering")]
    public void NeverSerial()
    {
        foreach (int count in new[] { 1, 2, 3, 10 })
        {
            JsonObject proof = new()
            {
                ["renderer"] = Movie.Identity, ["encodedFrames"] = count,
                ["meshWorkers"] = Math.Min(count, 3), ["readbacks"] = Math.Min(count, 3), ["encoderThread"] = true
            };
            Movie.CheckPipeline(proof, count);
            foreach (var (key, value) in new JsonObject
            {
                ["meshWorkers"] = 0, ["readbacks"] = 0, ["encoderThread"] = false,
                ["workerFallback"] = "unavailable", ["renderer"] = "other", ["encodedFrames"] = count - 1
            })
            {
                var invalid = proof.DeepClone().AsObject();
                invalid[key] = value?.DeepClone();
                Assert.Contains("pipeline evidence", Assert.Throws<Failure>(() => Movie.CheckPipeline(invalid, count)).Message);
            }
        }
    }

    [Given("the same supported geometry and ordered readback requests")]
    public void Inputs()
    {
        var rng = new Rng(16);
        Vec[] Points() => Enumerable.Range(0, 300).Select(_ => new Vec(rng.Random(), rng.Random(), rng.Random())).ToArray();
        points = Points();
        faces = Enumerable.Range(0, 500).Select(_ => new Face(rng.Integers(300), rng.Integers(300), rng.Integers(300))).ToArray();
        uv = points.Select(_ => new UV(rng.Random(), rng.Random())).ToArray();
        colours = Points();
        frames = [40, 3, 3, 17, 0, 90, 41, 5];
    }

    [When("optimized and reference paths are compared")]
    public void Compare()
    {
        float[] Prepare()
        {
            var mesh = new Mesh();
            mesh.Add(points, faces, uv, colours, soft: .6);
            return mesh.Pack()["grain"];
        }
        native = Pipeline.Build(0, Prepare, data => [data]);
        portable = Pipeline.Build(0, Prepare, data => [data], portable: true);
        nativeImages = Pictures(true);
        portableImages = Pictures(false);
    }

    (int Frame, byte[] Image)[] Pictures(bool optimized)
    {
        Dictionary<int, byte[]> slots = [];
        void Queue(int f, int slot) => slots.Add(slot, [(byte)f, 4, 5, 0, (byte)(f + 1), 6, 7, 0]);
        byte[] Receive(int slot)
        {
            Assert.True(slots.Remove(slot, out var rgba));
            byte[] image = new byte[6];
            if (optimized) Packed.Rgb24(1, 2, rgba, image);
            else Pipeline.Rgb24(1, 2, rgba, image);
            return image;
        }
        var scenes = frames.Select(f => new PreparedFrame<int>(f, f, 0, false, 0));
        var settings = new MovieStats { Width = 1, Height = 2, Readbacks = 3 };
        var result = Pipeline.Pictures(scenes, frames, Queue, Receive, settings).ToArray();
        Assert.Empty(slots);
        return result;
    }

    [Then("the geometry agrees within its numerical test tolerance")]
    public void Same()
    {
        Assert.Equal(1, native.NativeBatches);
        Assert.Equal(0, portable.NativeBatches);
        Assert.Equal(1500, native.Vertices);
        Assert.Equal(18000, native.Value.Length);
        Assert.Equal(portable.Value, native.Value);
    }

    [Then("oversized or nonstandard geometry keeps its precision")]
    public void Precision()
    {
        var large = new float[6, 12];
        var other = new double[2, 12];
        large[5, 11] = (float)Math.PI;
        other[1, 11] = Math.PI;
        foreach (var block in new Array[] { large, other })
        {
            var kept = Pipeline.Build(8, () => block, data => [data], capacity: 5);
            Assert.False(kept.Shared);
            Assert.Equal(block.GetLength(0), kept.Vertices);
            Assert.Same(block, kept.Value);
        }
        Assert.Equal((float)Math.PI, large[5, 11]);
        Assert.Equal(Math.PI, other[1, 11]);
    }

    [Then("the returned pictures preserve orientation and order")]
    public void Flipped()
    {
        foreach (var pictures in new[] { nativeImages, portableImages })
        {
            Assert.Equal(frames, pictures.Select(p => p.Frame));
            foreach (var (f, image) in pictures)
                Assert.Equal(new byte[] { (byte)(f + 1), 6, 7, (byte)f, 4, 5 }, image);
        }
    }

    public void Dispose()
    {
        jobs?.Dispose();
        second.Dispose();
    }
}
