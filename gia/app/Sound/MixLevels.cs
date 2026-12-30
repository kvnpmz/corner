using System.Globalization;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.Data;

namespace Gia;

public sealed record MixLevels(double Loudness, double Peak, double? Spoken, double? Pauses);

public static partial class Mixer
{
    /// Root mean square in decibels, with empty regions left unmeasured.
    public static double? Db(ReadOnlySpan<float> x)
    {
        double energy = 0;
        foreach (float v in x) energy += (double)v * v;
        return Db(energy, x.Length);
    }

    static double? Db(double energy, int count) =>
        count == 0 ? null : Math.Round(10*Math.Log10(Math.Max(1e-16, energy/count)), 3);

    /// Split the samples into the union of the spoken intervals and the pauses between them.
    public static (double? Spoken, double? Pauses) Levels(ReadOnlySpan<float> x, JsonArray events, int samples)
    {
        Require(2L*samples <= x.Length && samples >= 0, "levels", "supply enough stereo samples for the film");
        var active = Active(events, samples);
        double spoken = 0, pauses = 0;
        int count = 0;
        for (int i = 0; i < samples; i++)
        {
            double left = x[i*2], right = x[i*2+1];
            double energy = left*left + right*right;
            if (active[i]) { spoken += energy; count++; }
            else pauses += energy;
        }
        return (Db(spoken, count*2), Db(pauses, (samples-count)*2));
    }

    public static string Separation(double? spoken, double? pauses, double minimum = 10)
    {
        if (spoken == null || pauses == null || spoken - pauses > minimum) return "";
        return $"speech versus pause level {spoken - pauses:F3} dB (need > {minimum} dB, speech {spoken}, pauses {pauses}). Check the mix between lines";
    }

    public static List<string> LevelIssues(double loudness, double peak)
    {
        var issues = new List<string>();
        if (loudness is not (>= -16.5 and <= -13.8)) issues.Add($"{loudness} LUFS (need -16.5 to -13.8)");
        if (!(peak <= -1) || !double.IsFinite(peak)) issues.Add($"{peak} dBTP (max -1)");
        return issues;
    }

    /// Get integrated loudness and true peak from the final FFmpeg summary.
    public static (double Loudness, double Peak) LoudnessSummary(string text)
    {
        int summary = text.LastIndexOf("Summary:", StringComparison.Ordinal);
        var body = summary < 0 ? text : text[(summary+8)..];
        double Read(string key, string unit)
        {
            var match = Regex.Match(body, $@"(?m)^\s*{key}:\s*([+-]?\d+(?:\.\d+)?)\s+{unit}\s*$", RegexOptions.CultureInvariant);
            if (!match.Success || !double.TryParse(match.Groups[1].Value, NumberStyles.Float, CultureInfo.InvariantCulture, out var value)
                || !double.IsFinite(value))
                throw new Failure($"Missing or invalid FFmpeg {key} ({unit}), inspect loudness.txt");
            return value;
        }
        return (Read("I", "LUFS"), Read("Peak", "dBFS"));
    }

    /// Read the first stereo track and discard only verified AAC padding at its end.
    public static float[] Decode(string movie, int samples)
    {
        var info = ProcessTool.Run("ffprobe", [
            "-v", "error", "-protocol_whitelist", "file,pipe", "-select_streams", "a:0", "-show_entries",
            "stream=channels,sample_rate", "-of", "json", movie
        ]).Require("ffprobe");
        var streams = JsonNode.Parse(info).Obj().A("streams");
        Require(streams.Count == 1 && streams[0].Obj().S("sample_rate") == "48000" && streams[0].Obj().I("channels") == 2,
            movie, "use stereo at 48000 Hz");
        var x = Wave.Decode(movie, 2);
        Require(samples > 0 && x.Length >= 2L*samples && x.Length <= 2L*(samples+1024), movie, "invalid decoded stereo or padding");
        foreach (float value in x)
            if (!(Math.Abs(value) < 1)) throw new Failure($"{movie}: invalid decoded stereo or padding");
        return x.Length == samples*2 ? x : x[..(samples*2)];
    }

    /// Measure the encoded soundtrack with padding for loudness and without padding for speech levels.
    public static MixLevels EncodedLevels(string mix, JsonArray events, int frames)
    {
        string dir = Directory.CreateDirectory(Path.Combine(Path.GetDirectoryName(Path.GetFullPath(mix))!, ".probe-" + Guid.NewGuid().ToString("N"))).FullName;
        try
        {
            string path = Path.Combine(dir, "probe.m4a");
            ProcessTool.Run("ffmpeg", [
                "-nostdin", "-v", "error", "-threads", "1", "-filter_threads", "1", "-ss", "0.0", "-i", mix,
                "-t", ((double)frames / Sound.Fps).ToString("R", CultureInfo.InvariantCulture),
                "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", path
            ], seconds: 120).Require("AAC encoder");
            var result = ProcessTool.Run("ffmpeg", [
                "-nostdin", "-hide_banner", "-nostats", "-xerror", "-threads", "1", "-filter_threads", "1", "-i", path,
                "-map", "0:a:0", "-af", "ebur128=peak=true:framelog=verbose", "-f", "null", "-"
            ], seconds: 120);
            result.Require("loudness");
            Require(result.Stderr.Contains("Summary:", StringComparison.Ordinal), mix, "missing FFmpeg loudness summary");
            var (loudness, peak) = LoudnessSummary(result.Stderr);
            int samples = checked(frames * Sound.Spf);
            var x = Decode(path, samples);
            var (spoken, pauses) = Levels(x, events, samples);
            return new(loudness, peak, spoken, pauses);
        }
        finally { Directory.Delete(dir, true); }
    }

    sealed record Measurement(string Key, MixLevels Levels, string Checksum);

    /// Reuse measurements for identical audio and intervals, always applying the film's current limits.
    public static MixLevels Precheck(string mix, JsonArray events, int frames, JsonObject checks, string? cacheFolder = null)
    {
        MixLevels Measure()
        {
            if (cacheFolder == null) return EncodedLevels(mix, events, frames);
            var identity = new
            {
                program = typeof(Mixer).Assembly.ManifestModule.ModuleVersionId,
                ffmpeg = ProcessTool.Run("ffmpeg", ["-version"]).Require("ffmpeg"),
                digest = Files.Sha(mix),
                frames,
                times = events.Select(Data.Obj).Select(e => new[] { e.I("startSample"), e.I("endSample") })
            };
            string key = Files.Digest(JsonSerializer.Serialize(identity));
            string file = Files.Inside(cacheFolder, "encoded-mix.json");
            string Digest(MixLevels levels) => Files.Digest(key + JsonSerializer.Serialize(levels));
            if (!Kept.Fresh && File.Exists(file))
            {
                try
                {
                    var old = JsonSerializer.Deserialize<Measurement>(File.ReadAllBytes(file));
                    if (old?.Key == key && old.Levels != null && old.Checksum == Digest(old.Levels)) return old.Levels;
                }
                catch (JsonException) { }
            }
            var result = EncodedLevels(mix, events, frames);
            Files.Save(file, new Measurement(key, result, Digest(result)));
            return result;
        }
        return CheckLevels(Measure(),checks);
    }

    public static MixLevels CheckLevels(MixLevels levels,JsonObject checks)
    {
        var issues = LevelIssues(levels.Loudness, levels.Peak);
        string problem = Separation(levels.Spoken, levels.Pauses, checks.N("min_separation_db", 10));
        if (problem.Length > 0) issues.Add(problem);
        Require(issues.Count == 0, "encoded mix", string.Join(". ", issues));
        return levels;
    }
}
