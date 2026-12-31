using System.Globalization;
using System.Text.Json;
using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Voicebank
{
    const string PocketBuild = "0faec46 (2026-12-14) Vulkan0";
    internal const string PocketVersion = "pockettts.cpp " + PocketBuild + " english_2026-04 F32 v1";
    // Only for locating older recordings, checking locks and preserving the per-tag seed.
    const string LegacyPocketVersion = "pocket-tts 3.3.0";

    static int PocketWorkers(Settings settings)
    {
        if (settings.Text("pocket.backend","vulkan") != "vulkan")
            throw Failure.Usage("Pocket TTS requires a hardware GPU. Set pocket.backend to vulkan");
        int count = settings.Number("pocket.workers",3);
        if (count is < 1 or > 3) throw Failure.Usage("Set pocket.workers to 1, 2 or 3");
        return count;
    }

    static string RunPocket(Context ctx, string[] arguments, Action<Stream>? send = null)
    {
        var info = ProcessTool.Run(ctx.Settings.Text("paths.pocket_tts"),arguments,ctx.Root,
            send == null ? 60 : 600,send).Require("Pocket TTS Vulkan");
        Require(info.StartsWith(PocketBuild+" ",StringComparison.Ordinal),"Pocket TTS",$"restore {PocketBuild}");
        return info;
    }

    internal static string CheckPocket(Context ctx)
    {
        int workers = PocketWorkers(ctx.Settings);
        return $"Pocket TTS {RunPocket(ctx,["--vulkan-check"])} • up to {workers} workers";
    }

    static uint TakeSeed(string voice, string text, string tag) =>
        uint.Parse(TakeKey(voice,text,tag)[..8], NumberStyles.HexNumber, CultureInfo.InvariantCulture);

    static bool HasLegacyTake(Context ctx, string voice, string text, string tag) =>
        File.Exists(Locate(ctx,TakePath(voice,text,tag)));

    /// Run just the missing raw readings in parallel. Lua repairs, audition order, locks and listening stay serial.
    static HashSet<string> RecordPocket(Context ctx, IEnumerable<JsonObject> specs, Action<string>? log)
    {
        var recorded = new HashSet<string>();
        var missing = new Dictionary<string,(string voice,string text,uint seed)>();
        foreach (var spec in specs)
        {
            string voice = spec.S("voice"), text = spec.S("delivery"), tag = spec.S("tag");
            if (Speaker(voice) != "pocket") continue;
            Require(voice != "jean",spec.S("id"),"Jean is retired. Use marv for new Marv readings");
            if (HasLegacyTake(ctx,voice,text,tag)) continue;
            var path = TakePath(voice,text,tag,MarvRevision,true);
            if (File.Exists(Locate(ctx,path))) continue;
            uint seed = TakeSeed(voice,text,tag);
            // UINT32_MAX asks the native backend for a random seed.
            missing.TryAdd(path,(voice,text,seed == uint.MaxValue ? 0u : seed));
        }
        if (missing.Count == 0) return recorded;

        int workers = Math.Min(PocketWorkers(ctx.Settings),missing.Count);
        var stage = ctx.PathTo(".build","pocket",Guid.NewGuid().ToString("N"));
        var jobs = missing.Select((pair,i) => new { relative = pair.Key, staged = Path.Combine(stage,$"{i}.wav"),
            request = new { pair.Value.voice, pair.Value.text, pair.Value.seed } }).ToArray();
        Resources.Cancel.ThrowIfCancellationRequested();
        Directory.CreateDirectory(stage);
        try
        {
            string device = RunPocket(ctx,["--vulkan-batch",workers.ToString(CultureInfo.InvariantCulture),stage],
                stream => JsonSerializer.Serialize(stream,jobs.Select(job => job.request)));
            log?.Invoke($"Pocket TTS {device} • GPU workers {workers} • new takes {jobs.Length}");
            // Validate the complete batch before publishing even the first recording.
            foreach (var job in jobs) ValidateRecording(Files.Inside(stage,job.staged),job.relative);
            foreach (var job in jobs)
            {
                Resources.Cancel.ThrowIfCancellationRequested();
                if (Store(ctx,job.relative,temp => File.Move(job.staged,temp))) recorded.Add(job.relative);
            }
            return recorded;
        }
        finally { if (Directory.Exists(stage)) Directory.Delete(stage,true); }
    }
}
