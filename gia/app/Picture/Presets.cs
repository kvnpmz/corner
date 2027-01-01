using System.Text;
using System.Text.RegularExpressions;

namespace Gia;

/// Select the iteration encoder only for work that cannot become a delivery.
public static partial class Presets
{
    public static bool IsDelivery(string preset) =>
        Parts.Encoders.TryGetValue(preset, out var encoder) && encoder.Delivery != null;

    public static string Preset(Context ctx, string? mode)
    {
        if (mode is "turn" or "fit" or "clip" or "workprint") return "superfast";
        string preset = ctx.Settings.Text("encoding.delivery", "fast");
        return IsDelivery(preset) ? preset : throw Failure.Usage($"Unknown delivery encoder {preset}");
    }

    [GeneratedRegex(@"\Apart\d+\.mp4\z", RegexOptions.CultureInvariant)]
    private static partial Regex ReleaseName();

    [GeneratedRegex(@"x264 - core \d[^\x00]*? - options: ([^\x00]*)", RegexOptions.CultureInvariant)]
    private static partial Regex Options();

    public static string Check(Context ctx, string path, string? mode)
    {
        path = ctx.PathTo(path);
        string name = Path.GetFileName(path);
        if (mode == "release" || ReleaseName().IsMatch(name))
            throw Failure.Refuse("Release copies the approved candidate without encoding");
        if (ReleaseFiles.IsCandidate(name))
        {
            if (!IsDelivery(Preset(ctx, mode))) throw Failure.Refuse("An iteration mode cannot write the candidate");
            string directory = Path.GetDirectoryName(path)!;
            if (File.Exists(Files.Inside(directory, "checks", "release", "approval.json"))
                || File.Exists(Files.Inside(directory, "release", "approval.json")))
                throw Failure.Refuse("Cannot replace an approved candidate");
        }
        return path;
    }

    /// Write one clip, selecting the preset from its intended use.
    public static void Encode(Context ctx, Func<int, byte[]> render, string path, int width, int first, int end,
                              string mix, string? mode = null, CancellationToken cancel = default)
    {
        path = Check(ctx, path, mode);
        Gia.Encode.Video(ctx, render, path, width, first, end, mix, Preset(ctx, mode), cancel);
    }

    /// Read x264's SEI from the first video packet, without trusting the MP4 metadata.
    public static Dictionary<string, string> Settings(string movie)
    {
        string input = Path.GetFullPath(movie);
        byte[] packet = Gia.Encode.Invoke("ffmpeg",
            ["-v", "error", "-nostdin", "-protocol_whitelist", "file", "-i", input,
             "-map", "0:v:0?", "-frames:v", "1", "-c:v", "copy", "-f", "h264", "-"], default);
        var match = Options().Match(Encoding.Latin1.GetString(packet));
        if (!match.Success) throw new Failure($"{movie} carries no x264 settings");
        Dictionary<string, string> values = new(StringComparer.Ordinal);
        foreach (string pair in match.Groups[1].Value.Split((char[]?)null, StringSplitOptions.RemoveEmptyEntries))
        {
            int separator = pair.IndexOf('=');
            if (separator >= 0) values[pair[..separator]] = pair[(separator + 1)..];
        }
        return values;
    }

    static readonly Dictionary<string, string> Common = new()
    {
        ["me"] = "hex", ["mbtree"] = "1", ["weightp"] = "1", ["rc"] = "crf", ["crf"] = "15.0"
    };

    /// Require one complete delivery profile in the bitstream, matching the selected preset when supplied.
    public static Dictionary<string, string> Delivery(string movie, string? preset = null)
    {
        if (preset != null && !IsDelivery(preset)) throw new Failure($"Invalid delivery preset {preset}");
        var actual = Settings(movie);
        var errors = new List<string>();
        foreach (var (name, encoder) in Parts.Encoders)
        {
            if (encoder.Delivery == null || preset != null && preset != name) continue;
            var wrong = Common.Concat(encoder.Delivery).Where(k => actual.GetValueOrDefault(k.Key) != k.Value)
                .Select(k => $"{k.Key}={actual.GetValueOrDefault(k.Key, "missing")}").ToArray();
            if (wrong.Length == 0) return actual;
            errors.Add($"{name} ({string.Join(", ", wrong)})");
        }
        throw new Failure($"{movie} fails delivery settings for {string.Join(" and ", errors)}");
    }
}
