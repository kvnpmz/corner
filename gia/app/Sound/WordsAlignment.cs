using System.Globalization;
using System.Text.Json.Nodes;

namespace Gia;

public static partial class Words
{
    const double Syllable = .08;

    /// Estimate a time for each word from the pauses and relative syllable counts in its phrase.
    public static double[] Estimate(float[] x, string text)
    {
        var words = Tokens(text);
        if (words.Length == 0) return [];
        List<int> cuts = [0];
        for (int i = 0; i < words.Length - 1; i++)
            if (Subtitles.Strength(words[i]) != 0) cuts.Add(i + 1);
        cuts.Add(words.Length);
        var speech = Subtitles.Pauses(x);
        var parts = Enumerable.Range(0, cuts.Count - 1).Select(i => string.Join(' ', words[cuts[i]..cuts[i + 1]])).ToArray();
        var starts = Subtitles.Starts(speech, parts);
        var times = new double[words.Length];
        double Spoken(double at) => speech.Spoken[Math.Min((int)(at * 100), speech.Spoken.Length - 1)];
        for (int i = 0; i < parts.Length; i++)
        {
            double begin = starts[i].At, end = i + 1 < parts.Length ? starts[i + 1].At : x.Length / 48000d;
            double low = Spoken(begin), high = Spoken(end);
            int[] weights = words[cuts[i]..cuts[i + 1]].Select(Subtitles.Weight).ToArray();
            int total = weights.Sum(), share = 0;
            times[cuts[i]] = begin;
            for (int j = 1; j < weights.Length; j++)
            {
                share += weights[j - 1];
                times[cuts[i] + j] = Subtitles.Moment(speech.Spoken, low + (high - low) * (share / (double)total));
            }
        }
        return times;
    }

    internal static IEnumerable<(int Written, int Heard, int Count)> Matches(string[] written, string[] heard)
    {
        Dictionary<string, List<int>> positions = new(StringComparer.Ordinal);
        for (int i = 0; i < heard.Length; i++)
        {
            if (!positions.TryGetValue(heard[i], out var list)) positions[heard[i]] = list = [];
            list.Add(i);
        }
        Stack<(int A, int B, int C, int D)> pending = new();
        pending.Push((0, written.Length, 0, heard.Length));
        while (pending.TryPop(out var range))
        {
            var (a, b, c, d) = range;
            int left = a, right = c, count = 0;
            Dictionary<int, int> previous = [];
            for (int i = a; i < b; i++)
            {
                Dictionary<int, int> next = [];
                if (positions.TryGetValue(written[i], out var choices))
                    foreach (int j in choices)
                    {
                        if (j < c) continue;
                        if (j >= d) break;
                        int length = next[j] = previous.GetValueOrDefault(j - 1) + 1;
                        if (length <= count) continue;
                        left = i - length + 1;
                        right = j - length + 1;
                        count = length;
                    }
                previous = next;
            }
            if (count == 0) continue;
            yield return (left, right, count);
            if (left > a && right > c) pending.Push((a, left, c, right));
            if (left + count < b && right + count < d) pending.Push((left + count, b, right + count, d));
        }
    }

    /// Match the longest shared runs first, then interpolate any missed words in syllable time.
    public static double[]? Align(string text, IReadOnlyList<HeardWord> heard)
    {
        var written = Tokens(text).Select(Plain).ToArray();
        var times = Enumerable.Repeat(double.NaN, written.Length).ToArray();
        foreach (var (a, b, n) in Matches(written, heard.Select(word => Plain(word.Text)).ToArray()))
            for (int i = 0; i < n; i++) times[a + i] = Math.Max(0, heard[b + i].Start);
        int known = times.Count(double.IsFinite);
        if (known == 0 || known * 2 < times.Length) return null;
        int[] share = new int[written.Length];
        for (int i = 1; i < written.Length; i++) share[i] = share[i - 1] + Subtitles.Weight(written[i - 1]);
        if (!double.IsFinite(times[0])) times[0] = 0;
        int start = 0;
        for (int end = 1; end < times.Length; end++)
        {
            if (!double.IsFinite(times[end])) continue;
            double slope = (times[end] - times[start]) / (share[end] - share[start]);
            for (int i = start + 1; i < end; i++) times[i] = times[start] + (share[i] - share[start]) * slope;
            start = end;
        }
        for (int i = start + 1; i < times.Length; i++) times[i] = times[start];
        for (int i = 0; i < times.Length; i++) times[i] = Math.Round(times[i] * 1000) / 1000;
        return times;
    }

    /// Shift early onsets to resumed speech and make room for the words around each pause.
    public static double[] Settle(float[] x, string text, double[] times)
    {
        double[] size = Tokens(text).Select(word => Syllable * Subtitles.Weight(word)).ToArray();
        Data.Require(times.Length == size.Length, "word starts", "supply a start for each word");
        if (times.Length == 0) return [];
        double[] adjusted = (double[])times.Clone();
        adjusted[0] = 0;
        foreach (var (_, a, b) in Subtitles.Pauses(x).Gaps)
        {
            int before = -1;
            for (int i = 0; i < adjusted.Length; i++)
            {
                if (a - .02 <= adjusted[i] && adjusted[i] < b) adjusted[i] = b;
                if (adjusted[i] > 0 && adjusted[i] < a) before = i;
            }
            if (b - a >= .15 && before >= 0)
                adjusted[before] = Math.Min(adjusted[before], a - size[before]);
        }
        for (int i = 1; i < adjusted.Length; i++) adjusted[i] = Math.Max(adjusted[i], adjusted[i - 1] + size[i - 1]);
        double last = x.Length / 48000d;
        for (int i = adjusted.Length - 1; i >= 1; i--) last = adjusted[i] = Math.Min(adjusted[i], last - .04);
        for (int i = 0; i < adjusted.Length; i++)
            adjusted[i] = double.Parse(Math.Max(0, adjusted[i]).ToString("F3", CultureInfo.InvariantCulture), CultureInfo.InvariantCulture);
        return adjusted;
    }

    public static double[] Starts(JsonObject line, Func<JsonObject, float[]> recording) =>
        line["words"] is JsonArray { Count: > 0 } saved ? saved.Doubles() : Estimate(recording(line), line.S("text"));
}
