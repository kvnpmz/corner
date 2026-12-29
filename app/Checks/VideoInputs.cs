using System.Runtime.InteropServices;
using System.Text.Json;
using System.Text.Json.Nodes;
using Silk.NET.OpenGL;

namespace Gia;

public sealed record VideoOptions(bool Deep=false,bool Replay=false,bool Force=false,bool Legacy=false,
    int[]? Frames=null,bool Timing=false,bool VerifyInputs=false);

public static partial class VideoCheck
{
    public static string[] Gpu(HeadlessGL device) => [device.Gl.GetStringS(StringName.Vendor),device.Renderer,
        device.Gl.GetStringS(StringName.Version)];

    /// Read the device identity without opening a second context inside the same thread.
    public static string[] Gpu()
    {
        using var device = new HeadlessGL();
        return Gpu(device);
    }

    public static JsonObject Declared(Context ctx,IEnumerable<string> names)
    {
        var files = new JsonObject();
        foreach (var name in names.Distinct().Order(StringComparer.Ordinal))
        {
            string path = ctx.PathTo(name);
            Guard(File.Exists(path),$"invalid verification input {name}");
            files[Path.GetRelativePath(ctx.Root,path)] = Files.Sha(path);
        }
        return files;
    }

    /// Keep saved examples and pass records local to a single film.
    public static string Folder(Context ctx) => Files.Inside(ctx.Out,"cache","video-check",
        Files.Digest(ctx.Root+"\0"+ctx.Episode)[..16]);

    public static JsonObject Dependencies(Context ctx)
    {
        using var lua = new FilmLua(ctx.Film,ctx.House);
        if (!lua.Present("checks")) return [];
        var rules = lua.Read("checks").Obj();
        string[] names = lua.Has("checks","inputs") ? lua.Call("checks","inputs").Strings() : rules.A("inputs").Strings();
        return Declared(ctx,names.Select(name => Path.GetRelativePath(ctx.Root,Files.Inside(ctx.Film,name))));
    }

    /// Bind a pass to all the performance files, extra dependencies, renderer and verification options.
    public static string Fingerprint(Context ctx,VideoOptions options,JsonObject extra)
    {
        var files = Directed.Fingerprint(ctx);
        foreach (var name in new[] { "card.md","brief.md","notes.md","out/direction.json","out/prepared.json",
            "out/shots.json","out/animation.json","out/articulation.json","out/cameras.json","out/cues.json",
            "out/voices.json","out/performance.json","out/audio/sources.json" }.Concat(Mixer.Layers.Select(k => $"out/audio/{k}.wav")))
        {
            string path = Files.Inside(ctx.Film,name);
            if (File.Exists(path)) files[name] = Files.Sha(path);
        }
        var versions = new[] { typeof(CsCheck.PCG),typeof(KeraLua.Lua),typeof(GL),typeof(SkiaSharp.SKImage) }
            .ToDictionary(x => x.FullName!,x => x.Assembly.ManifestModule.ModuleVersionId.ToString());
        var env = new[] { "LIGHT","OLD_CAST","PALE","DRI_PRIME","LIBGL_ALWAYS_SOFTWARE" }
            .ToDictionary(k => k,Environment.GetEnvironmentVariable);
        return Directed.Digest(Directed.Encode(new { files, extra, versions, env, engine = RenderCut.Hashes(ctx),
            system = RuntimeInformation.FrameworkDescription, path = ctx.Settings.Text("drawing.path","native"),
            options.Deep, frames = options.Frames ?? [], options.Legacy }));
    }

    public static string? Cached(VideoOptions options,string path,string key,Func<string[]>? device=null)
    {
        if (Kept.Fresh || options.Force || options.Replay || !File.Exists(path)) return null;
        try
        {
            var record = Files.Load(path).Obj();
            if (record.S("key") != key || !record.S("summary").StartsWith("shots=",StringComparison.Ordinal)) return null;
            string checksum = record.S("checksum");
            record.Remove("checksum");
            if (checksum != Directed.Digest(Directed.Encode(record))) return null;
            return record.A("gpu").Strings().SequenceEqual((device ?? Gpu)()) ? record.S("summary") : null;
        }
        catch (Exception ex) when (ex is IOException or Failure or JsonException or InvalidOperationException or ArgumentException) { return null; }
    }

    public static void Remember(string path,string key,JsonObject extra,string[] gpu,string summary)
    {
        var record = Data.Object(new { key,extra,gpu,summary });
        record["checksum"] = Directed.Digest(Directed.Encode(record));
        Files.Save(path,record);
    }
}
