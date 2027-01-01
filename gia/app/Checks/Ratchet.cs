using System.Globalization;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace Gia;

/// Recalculate the production limits from measurements without trusting the recorded pass label.
public static partial class Ratchet
{
    internal static readonly string[] Flags = ["suspect_exposure", "unexpected_duplicates", "near_freeze_ranges", "large_changes"];

    static void Need(bool ok,string reason)
    {
        if (!ok) throw Failure.Refuse(reason);
    }

    static T Evidence<T>(Func<T> read)
    {
        try { return read(); }
        catch (Exception ex) when (ex is Failure { Code: not 3 } or IOException or UnauthorizedAccessException
                                  or ArgumentException or JsonException or OverflowException or FormatException)
        {
            throw Failure.Refuse($"incomplete or invalid ratchet evidence ({ex.Message})");
        }
    }

    static double Number(JsonNode? value)
    {
        if (value is JsonValue v && v.TryGetValue<double>(out double x))
        {
            Need(double.IsFinite(x),"invalid numeric measurement");
            return x;
        }
        Need(value.IsNumber(),"invalid numeric measurement");
        return value.Num();
    }

    static int Count(JsonNode? value)
    {
        Need(value.IsInt() && value.Int() >= 0,"invalid count");
        return value.Int();
    }

    /// Return every regression in measurement order, refusing evidence that cannot be evaluated.
    public static (JsonObject Metrics,string[] Failures) Measure(JsonObject checks,JsonObject render,int n) => Evidence(() =>
    {
        int frames = Count(checks["frames"]);
        string sha = checks["sha256"].Str();
        Need(frames > 0 && render["movie"].Str() == sha && render["frames"].Int() == frames,
            "render.json does not match the candidate");
        Need(checks.S("video") == "720x1280 30/1 H.264 High yuv420p BT.709" &&
             checks.S("audio") == "AAC-LC stereo 48000" && checks.B("faststart") && checks.S("full_decode") == "pass"
             && render.I("msaa") == 4 && Presets.IsDelivery(render.S("preset")),
            "format, decode, sample count or preset differs from the production rules");
        double seconds = Number(checks["duration_seconds"]);
        Need(checks["camera_frames"].Int() == frames
             && Math.Abs(seconds - frames / 30d) < .0001,"picture and sound clocks disagree");
        var audio = AudioEvidence.Read(checks);
        if (audio.Invalid is string invalid) throw Failure.Refuse(invalid);
        Need(Flags.All(key => checks[key] is JsonArray),"invalid picture flags");
        var flags = Flags.ToDictionary(key => key,key => checks[key].Arr().Count);
        var failures = Flags.Where(key => flags[key] != 0).ToList();
        if (!audio.LevelsPass) failures.Add("loudness or peak");
        if (!audio.SyncPass) failures.Add("sync");
        if (checks["status"].Str() != "pass" || checks["failures"] is not JsonArray { Count: 0 }) failures.Add("engine checks");
        var metrics = Data.Object(new
        {
            episode = n, sha256 = sha, frames, seconds, shots = Count(checks["shots"]), lines = Count(checks["voices"]),
            LUFS = audio.Loudness, dBTP = audio.Peak, max_lag_samples = audio.Lag, min_correlation = audio.Correlation, flags,
            zero_motion_noncut_frames = Count(checks["zero_motion_noncut_frames"]),
            internal_width = Count(render["internalWidth"]), map_taps = Count(render["mapTaps"]),
            msaa = render.I("msaa"), preset = render.S("preset")
        });
        return (metrics,failures.ToArray());
    });

    /// Report signed deltas for the values shared by all comparable films.
    public static JsonObject Difference(JsonObject current,JsonObject baseline) => Evidence(() =>
    {
        string[] keys = ["LUFS", "dBTP", "max_lag_samples", "min_correlation",
                         "zero_motion_noncut_frames", "internal_width", "map_taps"];
        var diff = new JsonObject();
        foreach (string key in keys)
        {
            double value = Number(current[key]) - Number(baseline[key]);
            diff[key] = double.Parse(value.ToString("F8",CultureInfo.InvariantCulture),CultureInfo.InvariantCulture);
        }
        return diff;
    });
}
