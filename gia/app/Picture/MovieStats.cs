using System.Text.Json.Nodes;

namespace Gia;

/// The measured worker, geometry and readback evidence for one movie or rehearsal.
public sealed class MovieStats
{
    public string Renderer { get; internal set; } = Movie.Identity;
    public int MeshWorkers { get; internal set; }
    public int Readbacks { get; set; }
    public bool NativeMesh { get; internal set; }
    public int NativeBatches { get; internal set; }
    public int SharedFrames { get; internal set; }
    public int PeakVertices { get; internal set; }
    public bool EncoderThread { get; internal set; }
    public bool ReusedMaps { get; internal set; }
    public string? WorkerFallback { get; internal set; }
    public bool NativeRGB { get; internal set; }
    public int EncodedFrames { get; internal set; }
    public double SetupSeconds { get; internal set; }
    public double MovieSeconds { get; internal set; }
    public string Device { get; internal set; } = "";
    public int Width { get; set; }
    public int Height { get; set; }
    public int Samples { get; internal set; }

    public JsonObject Json() => new()
    {
        ["renderer"] = Renderer, ["meshWorkers"] = MeshWorkers, ["readbacks"] = Readbacks,
        ["nativeMesh"] = NativeMesh, ["nativeBatches"] = NativeBatches, ["sharedFrames"] = SharedFrames,
        ["peakVertices"] = PeakVertices, ["encoderThread"] = EncoderThread, ["reusedMaps"] = ReusedMaps,
        ["workerFallback"] = WorkerFallback, ["nativeRGB"] = NativeRGB, ["encodedFrames"] = EncodedFrames,
        ["setupSeconds"] = SetupSeconds, ["movieSeconds"] = MovieSeconds, ["device"] = Device,
        ["width"] = Width, ["height"] = Height, ["samples"] = Samples
    };
}
