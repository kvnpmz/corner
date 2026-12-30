using System.Globalization;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.Data;

namespace Gia;

public static partial class Subtitles
{
    static string Timecode(double milliseconds)
    {
        int ms = (int)Math.Round(milliseconds);
        return FormattableString.Invariant($"00:{ms / 60000:00}:{ms / 1000 % 60:00},{ms % 1000:000}");
    }

    public static string Stamp(int frame) => Timecode(frame * 1000d / 30);

    public static string Write(JsonArray cues) => string.Join('\n', cues.Select(Data.Obj).Select((c, i) =>
        $"{i + 1}\n{Stamp(c.I("start"))} --> {Stamp(c.I("end"))}\n{c.S("text")}\n"));

    /// Rebuild the sample-time sidecar used before Part 26 introduced burned-in captions.
    public static string SampleSidecar(JsonArray events) => string.Join('\n', events.Select(Data.Obj).Select((e, i) =>
        $"{i + 1}\n{Timecode(e.I("startSample") / 48d)} --> {Timecode(e.I("endSample") / 48d)}\n{e.S("text")}\n"));

    [GeneratedRegex(@"^00:(\d\d):(\d\d),(\d\d\d)$", RegexOptions.CultureInvariant)]
    private static partial Regex Clock();

    const string Prep = "run gia build N prep";

    /// Read back the precise frame boundaries of a GIA subtitle file.
    public static JsonArray Read(string text)
    {
        JsonArray cues = [];
        foreach (string block in text.Trim().Split("\n\n", StringSplitOptions.RemoveEmptyEntries))
        {
            string[] rows = block.Split('\n');
            int number = cues.Count + 1;
            string where = $"subtitle {number}";
            Require(rows.Length >= 3 && rows[0] == number.ToString(CultureInfo.InvariantCulture) && rows.All(r => r.Length > 0), where, Prep);
            var times = rows[1].Split(" --> ");
            Require(times.Length == 2, where, Prep);
            int Frame(string stamp)
            {
                var match = Clock().Match(stamp);
                Require(match.Success, where, Prep);
                int At(int index) => int.Parse(match.Groups[index].Value, CultureInfo.InvariantCulture);
                return (int)Math.Round((60000 * At(1) + 1000 * At(2) + At(3)) * .03);
            }
            int start = Frame(times[0]), end = Frame(times[1]);
            Require(start < end && $"{Stamp(start)} --> {Stamp(end)}" == rows[1], where, Prep);
            cues.Add(new JsonObject { ["start"] = start, ["end"] = end, ["text"] = string.Join('\n', rows[2..]) });
        }
        return cues;
    }

    /// Verify approved words, complete lines and actual playback times in the subtitle sidecar.
    public static JsonObject Check(string path, JsonArray events, int frames)
    {
        var cues = Read(File.ReadAllText(path));
        var lines = events.Select(Data.Obj).ToArray();
        var left = lines.ToDictionary(e => e.S("id"), e => Words.Tokens(e.S("text")).ToList());
        Dictionary<string, int> shown = [];
        foreach (var cue in cues.Select(Data.Obj))
        {
            string text = cue.S("text");
            var words = Words.Tokens(text);
            int start = cue.I("start");
            var line = lines.FirstOrDefault(e => e.I("start") <= start && start < e.I("end")
                && left[e.S("id")].Take(words.Length).SequenceEqual(words));
            Require(line != null, $"'{text}'", "this subtitle matches no approved line at its time, " + Prep);
            string id = line.S("id");
            Require(shown.ContainsKey(id) || start == line.I("start"), id, "the subtitle starts late, " + Prep);
            left[id].RemoveRange(0, words.Length);
            shown[id] = cue.I("end");
        }
        foreach (var e in lines)
        {
            string id = e.S("id");
            Require(left[id].Count == 0 && shown.TryGetValue(id, out int end) && e.I("end") - 1 <= end && end <= frames,
                id, "incomplete subtitle, " + Prep);
        }
        double error = 0;
        if (cues.Count > 0)
        {
            string result = ProcessTool.Run("ffprobe", ["-v", "error", "-show_packets", "-show_entries",
                "packet=pts_time,duration_time", "-of", "json", Path.GetFullPath(path)]).Require("ffprobe");
            var packets = JsonNode.Parse(result).Obj().A("packets");
            Require(cues.Count == packets.Count, path, "a player would show a different number of subtitles");
            for (int i = 0; i < packets.Count; i++)
            {
                var packet = packets[i].Obj();
                double start = double.Parse(packet.S("pts_time"), CultureInfo.InvariantCulture);
                double duration = double.Parse(packet.S("duration_time"), CultureInfo.InvariantCulture);
                error = Math.Max(error, Math.Abs(start * 30 - cues[i].Obj().I("start")));
                error = Math.Max(error, Math.Abs((start + duration) * 30 - cues[i].Obj().I("end")));
            }
            Require(error < .05, path, "a player would show these subtitles on other frames");
        }
        return new() { ["sha256"] = Files.Sha(path), ["cues"] = cues.Count, ["maxErrorFrames"] = Math.Round(error, 4) };
    }
}
