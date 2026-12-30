using System.Text;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.Data;

namespace Gia;

public static partial class Subtitles
{
    static readonly Lazy<FilmFont> font = new(() => new(Path.Combine(Program.Home, "library", "fonts", "Inter-Bold.ttf"), Size));
    static readonly HashSet<string> Joining = new("and but or so because that when while if than then who which where to for in on at of with from".Split(' '), StringComparer.OrdinalIgnoreCase);

    [GeneratedRegex(@"[‒–—―]|(?<!\w)-|-(?!\w)")]
    private static partial Regex Dash();

    public static double TextWidth(string text) => font.Value.Width(text);

    /// Find a balanced break with a preference for punctuation and natural pauses.
    public static string[]? Lines(string[] words)
    {
        string line = string.Join(' ', words);
        if (TextWidth(line) <= Measure) return [line];
        double best = double.PositiveInfinity;
        string[]? rows = null;
        for (int i = 1; i < words.Length; i++)
        {
            string top = string.Join(' ', words, 0, i), bottom = string.Join(' ', words, i, words.Length - i);
            double a = TextWidth(top), b = TextWidth(bottom);
            if (Math.Max(a, b) > Measure) continue;
            double cost = Math.Abs(a - b) / Measure + (a > b ? .15 : 0);
            cost -= .2 * Strength(words[i - 1]) + (Joining.Contains(words[i]) ? .12 : 0);
            if (cost >= best) continue;
            best = cost;
            rows = [top, bottom];
        }
        return rows;
    }

    public static bool Fits(string text) => Lines(Words.Tokens(text)) != null;

    /// Divide a long sentence into readable captions while retaining every word in order.
    public static string[] Pieces(string text)
    {
        string[] words = Words.Tokens(text);
        double[] best = Enumerable.Repeat(double.PositiveInfinity, words.Length + 1).ToArray();
        best[0] = 0;
        int[] prior = new int[words.Length + 1];
        for (int end = 1; end <= words.Length; end++)
            for (int start = end - 1; start >= 0; start--)
            {
                if (!double.IsFinite(best[start])) continue;
                var part = words[start..end];
                if (Lines(part) == null) continue;
                double empty = 1 - TextWidth(string.Join(' ', part)) / (2 * Measure);
                double cost = best[start] + 1 + empty * empty * .5;
                if (end < words.Length)
                    cost -= .25 * Strength(words[end - 1]) + (Joining.Contains(words[end]) ? .2 : 0);
                if (cost >= best[end]) continue;
                best[end] = cost;
                prior[end] = start;
            }
        Require(double.IsFinite(best[^1]), $"'{text}'", "a word is too long for one subtitle line");
        List<string> cuts = [];
        for (int end = words.Length; end > 0; end = prior[end])
            cuts.Add(string.Join(' ', words, prior[end], end - prior[end]));
        cuts.Reverse();
        return cuts.ToArray();
    }

    public static IEnumerable<string> Sentences(string text)
    {
        List<string> sentence = [];
        foreach (var word in Words.Tokens(text))
        {
            sentence.Add(word);
            if (Strength(word) != 3) continue;
            yield return string.Join(' ', sentence);
            sentence.Clear();
        }
        if (sentence.Count > 0) yield return string.Join(' ', sentence);
    }

    static string Normal(string text) => string.Join(' ', Words.Tokens(text));

    /// Time each part of a line against its recording, honouring the filmmaker's explicit splits.
    public static (string Text, double At)[] Parts(JsonObject line, JsonNode? own, Func<JsonObject, float[]> recording)
    {
        string text = Normal(line.S("text")), where = "subtitles " + line.S("id");
        string[] cut;
        if (own != null)
        {
            Require(own is JsonArray { Count: > 0 } parts && parts.All(p => p.IsString() && !string.IsNullOrWhiteSpace(p.Str())),
                where, "list the texts one after another");
            cut = own.Strings().Select(Normal).ToArray();
            Require(string.Join(' ', cut) == text, where, $"together they must read: {text}");
            foreach (var p in cut) Require(Fits(p), where, $"'{p}' needs more than two lines, split it again");
        }
        else cut = Sentences(text).SelectMany(Pieces).ToArray();
        Require(cut.Length > 0, where, "supply the words of the spoken line");
        if (cut.Length == 1) return [(cut[0], 0)];
        var starts = Starts(recording(line), cut);
        List<(string Text, double At)> merged = [(cut[0], starts[0].At)];
        for (int i = 1; i < cut.Length; i++)
        {
            var (at, gap) = starts[i];
            string combined = merged[^1].Text + " " + cut[i];
            if (own == null && gap < Pause && Fits(combined)) merged[^1] = (combined, merged[^1].At);
            else merged.Add((cut[i], at));
        }
        return merged.ToArray();
    }

    /// Compose frame-accurate captions from the locked script, shot boundaries and recorded pauses.
    public static JsonArray Compose(JsonArray events, JsonArray shots, int frames, JsonObject chosen, Func<JsonObject, float[]> recording)
    {
        var lines = events.Select(Data.Obj).ToArray();
        var unknown = chosen.Keys().Except(lines.Select(e => e.S("id"))).Order(StringComparer.Ordinal).ToArray();
        Require(unknown.Length == 0, "subtitles", "no spoken line is called " + string.Join(", ", unknown));
        int[] cuts = shots.Skip(1).Select(s => s.Obj().I("start")).ToArray();
        List<JsonObject> cues = [];
        foreach (var e in lines)
        {
            string id = e.S("id"), text = e.S("text"), where = "subtitles " + id;
            var missing = text.EnumerateRunes().Where(r => !font.Value.Drawable(r)).Distinct().OrderBy(r => r.Value).ToArray();
            Require(missing.Length == 0, where, "the font cannot draw " + string.Join(" ", missing));
            Require(!Dash().IsMatch(text), where, "take out the dash, start a new subtitle at the pause or use other punctuation");
            var split = Parts(e, chosen[id], recording);
            var begin = split.Select(part => (int)(e.I("startSample") + part.At * 48000) / Step).ToArray();
            int after = lines.Where(o => o.I("startSample") >= e.I("endSample")).Select(o => o.I("start")).DefaultIfEmpty(frames).Min();
            int end = Finish(begin[^1], e.I("end"), split[^1].Text, cuts, Math.Min(after, frames));
            for (int i = 0; i < split.Length; i++)
            {
                int a = begin[i], b = i + 1 < begin.Length ? begin[i + 1] : end;
                Require(a < b, where, "two texts start on the same frame, join them");
                string shown = string.Join('\n', Lines(Words.Tokens(split[i].Text))!);
                cues.Add(new() { ["line"] = id, ["start"] = a, ["end"] = b, ["text"] = shown });
            }
        }
        return new(cues.OrderBy(c => c.I("start")).ThenBy(c => c.I("end")).ToArray());
    }
}
