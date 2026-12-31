using System.Numerics;
using System.Runtime.InteropServices;
using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Voicebank
{
    public delegate float[] Repair(string id, string name, float[] raw);

    public static string Night(Context ctx) => Files.Inside(ctx.Out,"checks","night");
    public static string Options(Context ctx) => Files.Inside(Night(ctx),"options.json");

    /// Write exactly the signed mono PCM samples that will be passed to the listener.
    public static byte[] Pcm16(float[] quantized, int rate = Sound.Rate)
    {
        using var stream = new MemoryStream();
        using var writer = new BinaryWriter(stream);
        int bytes = checked(2 * quantized.Length);
        writer.Write("RIFF"u8);
        writer.Write(36 + bytes);
        writer.Write("WAVEfmt "u8);
        writer.Write(16);
        writer.Write((short)1);
        writer.Write((short)1);
        writer.Write(rate);
        writer.Write(rate * 2);
        writer.Write((short)2);
        writer.Write((short)16);
        writer.Write("data"u8);
        writer.Write(bytes);
        foreach (float value in quantized) writer.Write((short)Math.Clamp((int)(value * 32768),short.MinValue,short.MaxValue));
        return stream.ToArray();
    }

    internal static string Locate(Context ctx, string relative)
    {
        var local = Files.Inside(ctx.Root, relative);
        if (File.Exists(local)) return local;
        var old = Files.Inside(ctx.Settings.Text("paths.corner"), relative);
        return File.Exists(old) ? old : local;
    }

    static void ValidateRecording(string path, string relative) =>
        Require(Deviation(Sound.Wav(path)) > .004, relative, "near-silent take, audition a replacement");

    /// Validate new audio before making its name visible. A concurrent winner keeps its recording.
    static bool Store(Context ctx, string relative, Action<string> produce)
    {
        var path = Files.Inside(ctx.Root,relative);
        var folder = Path.GetDirectoryName(path)!;
        Directory.CreateDirectory(folder);
        string temp = Path.Combine(folder, "." + Guid.NewGuid().ToString("N") + ".wav");
        try
        {
            produce(temp);
            ValidateRecording(temp,relative);
            try { File.Move(temp, path, false); return true; }
            catch (IOException) when (File.Exists(Files.Inside(ctx.Root,relative))) { Sound.Wav(path); return false; }
        }
        finally { File.Delete(temp); }
    }

    public static double Deviation(ReadOnlySpan<float> x)
    {
        if (x.Length == 0) return 0;
        double sum = 0, squares = 0;
        foreach (float v in x) { sum += v; squares += (double)v*v; }
        return Math.Sqrt(Math.Max(0, squares/x.Length - Math.Pow(sum/x.Length,2)));
    }

    /// Fetch one specified reading. Only an audition may synthesize a missing file.
    public static JsonObject Take(Context ctx, JsonObject spec, bool generate = false, Repair? repair = null, IVoice? synthesizer = null, Action<string>? log = null) =>
        ReadTake(ctx,spec,generate,repair,synthesizer,log,generate && synthesizer == null ? RecordPocket(ctx,[spec],log) : null);

    static JsonObject ReadTake(Context ctx, JsonObject spec, bool generate, Repair? repair, IVoice? synthesizer,
        Action<string>? log, HashSet<string>? recorded, string? expectedEngine = null)
    {
        string id = spec.S("id"), voice = spec.S("voice"), delivery = spec.S("delivery"), tag = spec.S("tag");
        string engine = Speaker(voice);
        var tool = synthesizer ?? Parts.Voices[engine];
        // Old recordings are read-only. All new Pocket recordings must have come from the Vulkan batch.
        bool pocket = synthesizer == null && engine == "pocket";
        bool vulkan = pocket && (expectedEngine != null ? expectedEngine == PocketVersion : !HasLegacyTake(ctx,voice,delivery,tag));
        string version = pocket && !vulkan ? LegacyPocketVersion : tool.Version;
        bool made = false;
        string Fetch(string name, bool allow)
        {
            string relative = TakePath(voice,delivery,name,MarvRevision,vulkan);
            if (!File.Exists(Locate(ctx,relative)))
            {
                if (!allow || pocket) throw new Failure($"{id}: no recording at {relative}, restore it or run gia build {ctx.Episode} voices");
                uint seed = TakeSeed(voice,delivery,name);
                made=Store(ctx,relative,temp => tool.Record(ctx, voice, delivery, temp, seed));
            }
            return relative;
        }
        string relative = Fetch(tag,generate);
        made |= recorded?.Remove(relative) == true;
        string file = Locate(ctx,relative);
        string hash = Files.Sha(file);
        float[]? audition=null;
        if (generate && log!=null)
        {
            audition=Sound.Wav(file);
            int n=audition.Length;
            log($"{id} 0 {(n+Sound.Spf-1)/Sound.Spf} {(double)n/Sound.Rate:F2} {spec.S("text")}");
            log(made ? "audition: 0 cached, 1 generated" : "audition: 1 cached, 0 generated");
        }
        bool shorten = spec.ContainsKey("shorten");
        string fix = spec.S("repair");
        if (shorten || fix.Length > 0)
        {
            var raw = Sound.Raw(file);
            float[] changed;
            if (shorten)
            {
                var span = spec.A("shorten");
                Require(fix.Length == 0 && span.Count == 2, id, "use shorten separately from a custom repair");
                int first = span[0].Int(), end = span[1].Int();
                fix = $"shorten-{first}-{end}";
                changed = Sound.Shorten(raw,first,end);
            }
            else changed = (repair ?? throw new Failure($"{id}: define the repair in checks.lua or sound.lua"))(id,fix,raw);
            Require(changed.Length > 0 && changed.All(float.IsFinite),id,"bad repaired signal");
            Require(Files.Sha(file) == hash,id,"source changed during repair");
            tag += $"-{fix}-{hash[..16]}";
            relative = TakePath(voice,delivery,tag,MarvRevision,vulkan);
            if (generate && !File.Exists(Locate(ctx,relative))) Store(ctx,relative,path => Wave.WriteMono(path,changed));
            relative = Fetch(tag,false);
            file = Locate(ctx,relative);
            Require(Sound.Raw(file).AsSpan().SequenceEqual(changed),id,"use a new repair name for new processing");
            hash = Files.Sha(file);
        }
        var samples = audition!=null && !shorten && fix.Length==0 ? audition : Sound.Wav(file);
        Require(Deviation(samples) > .004,id,"near-silent take, audition a replacement");
        Require(Files.Sha(file) == hash,id,"recording changed while reading it");
        var e = new JsonObject { ["id"] = id, ["speaker"] = spec.S("speaker"), ["text"] = spec.S("text") };
        if (delivery != spec.S("text")) e["delivery"] = delivery;
        return e.Merge(Object(new { direction = spec.S("direction"), voice, engine = version, take = tag, path = relative,
            sha256 = hash, start = 0, end = (samples.Length + Sound.Spf - 1)/Sound.Spf, samples = samples.Length }));
    }

    static double Correlate(ReadOnlySpan<float> samples, int lag)
    {
        var sum = Vector<float>.Zero;
        int n = samples.Length-lag;
        int i = 0;
        for (; i + Vector<float>.Count <= n; i += Vector<float>.Count)
            sum += new Vector<float>(samples[i..]) * new Vector<float>(samples[(i+lag)..]);
        double result = Vector.Sum(sum);
        for (; i < n; i++) result += samples[i] * samples[i+lag];
        return result;
    }

    public static int[] Pitch(ReadOnlySpan<float> x)
    {
        var pitches = new List<float>();
        for (int j = 0; j < x.Length - 2400; j += 480)
        {
            var window = x.Slice(j,2400);
            if (Deviation(window) <= .025) continue;
            double high = double.NegativeInfinity;
            int lag = 145;
            for (int k = 145; k < 650; k++)
            {
                double value = Correlate(window,k);
                if (value > high) { lag = k; high = value; }
            }
            if (high > .38 * Correlate(window,0)) pitches.Add(Sound.Rate/(float)lag);
        }
        if (pitches.Count == 0) return [0,0,0];
        var values = CollectionsMarshal.AsSpan(pitches);
        return [(int)Math.Round(Dsp.Percentile(values,10)),(int)Math.Round(Dsp.Percentile(values,50)),(int)Math.Round(Dsp.Percentile(values,90))];
    }
}
