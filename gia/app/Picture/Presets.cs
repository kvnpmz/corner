using System.Text;
using System.Text.RegularExpressions;

namespace Gia;

/// Select the iteration encoder only for work that cannot become a delivery.
public static partial class Presets
{
    public static string Preset(string? mode) => Parts.Encoders.Single(p => p.Value(mode)).Key;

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
        if (name == "candidate.mp4")
        {
            if (Preset(mode) == "superfast") throw Failure.Refuse("An iteration mode cannot write the candidate");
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
        Gia.Encode.Video(ctx, render, path, width, first, end, mix, Preset(mode), cancel);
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

    static readonly Dictionary<string, string> Expected = new()
    {
        ["ref"] = "2", ["me"] = "hex", ["subme"] = "6", ["mixed_ref"] = "1", ["trellis"] = "1",
        ["rc_lookahead"] = "30", ["mbtree"] = "1", ["weightp"] = "1", ["rc"] = "crf", ["crf"] = "15.0"
    };

    /// Verify the distinguishing options of the delivery preset and CRF 15.
    public static Dictionary<string, string> Delivery(string movie)
    {
        var actual = Settings(movie);
        var wrong = Expected.Where(k => actual.GetValueOrDefault(k.Key) != k.Value)
            .Select(k => $"{k.Key}={actual.GetValueOrDefault(k.Key, "missing")}").ToArray();
        if (wrong.Length != 0) throw new Failure($"{movie} is not the delivery encode: {string.Join(", ", wrong)}");
        return actual;
    }
}
