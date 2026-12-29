using System.Text.RegularExpressions;

namespace Gia;

public static partial class SpeechCheck
{
    static readonly string[] Small = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".Split();
    static readonly string[] Tens = "zero ten twenty thirty forty fifty sixty seventy eighty ninety".Split();
    static readonly (long Scale, string Name)[] Scales = [(1_000_000_000_000,"trillion"), (1_000_000_000,"billion"),
        (1_000_000,"million"), (1000,"thousand"), (100,"hundred")];
    static readonly Dictionary<string,string> Endings = new()
    {
        ["one"]="first", ["two"]="second", ["three"]="third", ["five"]="fifth",
        ["eight"]="eighth", ["nine"]="ninth", ["twelve"]="twelfth"
    };

    [GeneratedRegex(@"(\$)?([0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?::([0-9]{2})|(st|nd|rd|th)\b|(\s+(?:thousand|million|billion)\b)?)?", RegexOptions.CultureInvariant)]
    private static partial Regex Figure();

    /// Say a non-negative whole number in words.
    public static string Say(long n)
    {
        if (n < 0) throw Failure.Usage("Use a non-negative number");
        if (n < Small.Length) return Small[n];
        if (n < 100) return Tens[n / 10] + (n % 10 == 0 ? "" : " " + Small[n % 10]);
        foreach (var (scale, name) in Scales)
            if (n >= scale) return Say(n/scale) + " " + name + (n%scale == 0 ? "" : " " + Say(n%scale));
        throw new ArgumentOutOfRangeException(nameof(n));
    }

    static IEnumerable<string> Time(long hour, int minute)
    {
        if (minute == 0)
        {
            yield return Say(hour);
            yield return Say(hour) + " o'clock";
        }
        else
        {
            yield return Say(hour) + (minute < 10 ? " oh " : " ") + Say(minute);
            if (minute < 10) yield return Say(hour) + " o " + Say(minute);
        }
    }

    static IEnumerable<string> Readings(Match figure)
    {
        string raw = figure.Groups[2].Value;
        string digits = raw.Replace(",", "");
        if (!long.TryParse(digits, out long n)) return [raw];
        if (figure.Groups[3].Success) return Time(n, int.Parse(figure.Groups[3].Value));
        string spoken = Say(n);
        bool dollars = figure.Groups[1].Success;
        var variants = new List<string>();
        if (figure.Groups[4].Success)
        {
            int start = spoken.LastIndexOf(' ') + 1;
            string last = spoken[start..];
            string ending = Endings.GetValueOrDefault(last) ?? (last.EndsWith('y') ? last[..^1] + "ieth" : last + "th");
            spoken = spoken[..start] + ending;
        }
        else if (!dollars && !raw.Contains(',') && raw.Length is 3 or 4 && n % 100 != 0)
            variants.AddRange(Time(n/100, (int)(n%100)));
        variants.Add(spoken);
        if (n >= 100 && spoken.StartsWith("one ", StringComparison.Ordinal)) variants.Add("a" + spoken[3..]);
        foreach (string v in variants.ToArray())
            if (v.Contains("hundred ")) variants.Add(v.Replace("hundred ", "hundred and "));
        string size = figure.Groups[5].Value;
        return variants.SelectMany(v => dollars ? new[] { v+size, v+size+" dollars" } : [v+size]).Distinct();
    }

    static HashSet<string> Spoken(string text)
    {
        text = text.ToLowerInvariant().Replace("%"," percent");
        int at = 0;
        HashSet<string> forms = [""];
        foreach (Match match in Figure().Matches(text))
        {
            string left = Words.Plain(text[at..match.Index]);
            var readings = Readings(match).Select(Words.Plain).ToArray();
            forms = forms.SelectMany(head => readings.Select(r => head + left + r)).Take(4000).ToHashSet();
            at = match.Index + match.Length;
        }
        string tail = Words.Plain(text[at..]);
        return forms.Select(v => v + tail).ToHashSet();
    }

    /// Compare the written words without changing the caption or forgiving a different number.
    public static bool Match(string heard, string written) =>
        Words.Plain(heard) == Words.Plain(written) || Spoken(heard).Overlaps(Spoken(written));

    /// Accept either hearing of the same line, retaining both answers for review.
    public static bool Accepted(string written, string heard, string? padded) =>
        Match(heard, written) || padded != null && Match(padded, written);
}
