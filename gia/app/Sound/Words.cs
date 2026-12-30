using System.Text;
using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Words
{
    /// Drop punctuation and case when naming a word on the film clock.
    public static string Plain(string word)
    {
        var text = new StringBuilder();
        foreach (var rune in word.ToLowerInvariant().EnumerateRunes())
            if (Rune.IsLetter(rune) || Rune.IsNumber(rune)) text.Append(rune);
        return text.ToString();
    }

    public static string[] Tokens(string text) => text.Split((char[]?)null, StringSplitOptions.RemoveEmptyEntries);

    public static string[] Names(string text)
    {
        var words = Tokens(text).Select(Plain).ToArray();
        var counts = words.CountBy(s => s).ToDictionary();
        var seen = new Dictionary<string, int>();
        return words.Select(word =>
        {
            int n = seen[word] = seen.GetValueOrDefault(word) + 1;
            return counts[word] > 1 ? $"{word}.{n}" : word;
        }).ToArray();
    }

    /// Convert take-relative seconds to the picture containing that sample.
    public static int Picture(JsonObject line, double seconds)
    {
        int first = line.I("startSample", line.I("start") * 1600);
        return Math.Min(line.I("end") - 1, (int)Math.Floor((first + Math.Round(seconds * 48000)) / 1600));
    }

    public static int Frame(JsonObject line, string word)
    {
        var name = "word." + line.S("id");
        Require(word.Length != 0, name, "add the word, as in word.offer.gift");
        var options = Names(line.S("text"));
        int index = System.Array.IndexOf(options, word);
        if (index < 0)
        {
            var matches = options.Where(s => s.StartsWith(word + ".", StringComparison.Ordinal)).ToArray();
            var hint = matches.Length > 0 ? "say which one, " + string.Join(" or ", matches) : "use a word of the line: " + string.Join(' ', options);
            throw new Failure($"{name}.{word}: {hint}");
        }
        var times = line.A("words");
        Require(times.Count == options.Length, name, "measure or estimate the word starts before the edit");
        return Picture(line, times[index].Num());
    }
}
