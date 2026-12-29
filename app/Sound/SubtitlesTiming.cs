using System.Text.RegularExpressions;

namespace Gia;

public static partial class Subtitles
{
    public const int Width = 720, Height = 1280, Step = 1600;
    public const int Size = 44, Leading = 54, Stroke = 5, Margin = 24, Measure = 500;
    public const int Low = 1000, High = 330, SafeTop = 132, SafeBottom = 1040;
    const int Linger = 8, Reading = 18, Shortest = 24, Longest = 45, AfterCut = 12, Blink = 3;
    public const double Pause = .25;

    [GeneratedRegex("""[.!?…]["”’)]*$""")]
    private static partial Regex Sentence();
    [GeneratedRegex("""[,;:—–]["”’)]*$""")]
    private static partial Regex Clause();
    [GeneratedRegex(@"[\p{L}\p{N}]+(?:['’][\p{L}\p{N}]+)*")]
    private static partial Regex Syllables();
    [GeneratedRegex("[aeiouyáéíóúàèìòùäëïöü]+")]
    private static partial Regex Vowels();

    /// How naturally a reader pauses after a word.
    public static int Strength(string word) => Sentence().IsMatch(word) ? 3 : Clause().IsMatch(word) ? 2 : 0;

    /// Estimate syllables, counting figures and capital letters one by one.
    public static int Weight(string text)
    {
        int count = 0;
        foreach (Match found in Syllables().Matches(text))
        {
            string word = found.Value;
            if (word.All(char.IsDigit) || word.Length > 1 && word.Any(char.IsUpper) && !word.Any(char.IsLower))
                count += 2 * word.Length;
            else
            {
                string lower = word.ToLowerInvariant();
                count += Math.Max(1, Vowels().Count(lower.EndsWith('e') ? lower[..^1] : lower));
            }
        }
        return Math.Max(1, count);
    }

    public readonly record struct Gap(double Voiced, double Start, double End);
    public sealed record Speech(Gap[] Gaps, double[] Spoken);

    /// Locate gaps in the recording, preserving a brief sound just before a new word.
    public static Speech Pauses(ReadOnlySpan<float> x)
    {
        const int tick = 480;
        Data.Require(x.Length > 0, "subtitles", "supply the recording");
        int n = (x.Length + tick - 1) / tick;
        var energy = new double[n];
        for (int i = 0; i < n; i++)
        {
            double sum = 0;
            foreach (double sample in x.Slice(i * tick, Math.Min(tick, x.Length - i * tick))) sum += sample * sample;
            energy[i] = sum / tick;
        }
        double threshold = energy.Max() * (.066 * .066);
        var voiced = Array.ConvertAll(energy, e => e > threshold);

        List<(int Start, int End)> Edges()
        {
            List<(int, int)> edges = [];
            for (int i = 0; i < n;)
            {
                if (!voiced[i]) { i++; continue; }
                int first = i++;
                while (i < n && voiced[i]) i++;
                edges.Add((first, i));
            }
            return edges;
        }

        var runs = Edges();
        for (int i = 1; i + 1 < runs.Count; i++)
        {
            var (a, b) = runs[i];
            int before = a - runs[i - 1].End, after = runs[i + 1].Start - b;
            if (b - a < 4 && before >= 4 && after >= Math.Max(4, before * .5))
                Array.Fill(voiced, false, a, b - a);
        }
        runs = Edges();
        var spoken = new double[n];
        int total = 0;
        for (int i = 0; i < n; i++)
        {
            if (voiced[i]) total++;
            spoken[i] = total / 100d;
        }
        List<Gap> gaps = [];
        for (int i = 1; i < runs.Count; i++)
        {
            int a = runs[i - 1].End, b = runs[i].Start;
            if (b - a >= 4) gaps.Add(new(spoken[a - 1], a / 100d, b / 100d));
        }
        return new(gaps.ToArray(), spoken);
    }

    internal static double Moment(double[] spoken, double expected)
    {
        int lo = 0, hi = spoken.Length;
        while (lo < hi)
        {
            int mid = lo + (hi - lo) / 2;
            if (spoken[mid] < expected) lo = mid + 1;
            else hi = mid;
        }
        return lo / 100d;
    }

    sealed record PathChoice(double Cost, double Position, (double At, double Gap)[] Chosen);

    public static (double At, double Gap)[] Starts(float[] samples, IReadOnlyList<string> parts) =>
        Starts(Pauses(samples), parts);

    /// Choose phrase starts by balancing the remaining syllables against the remaining speech and pauses.
    public static (double At, double Gap)[] Starts(Speech speech, IReadOnlyList<string> parts)
    {
        if (parts.Count == 0) return [];
        int[] weights = parts.Select(Weight).ToArray();
        int weight = weights.Sum();
        double total = speech.Spoken[^1];
        List<PathChoice> paths = [new(0, 0, [(0, 0)])];
        for (int i = 1; i < parts.Count; i++)
        {
            Dictionary<(double, double), PathChoice> found = [];
            foreach (var path in paths)
            {
                double expected = path.Position + weights[i - 1] / (double)weight * (total - path.Position);
                double last = path.Chosen[^1].At;
                void Add(double price, double position, (double At, double Gap) point)
                {
                    if (point.At > last && (!found.TryGetValue(point, out var prior) || price < prior.Cost))
                        found[point] = new(price, position, [.. path.Chosen, point]);
                }
                Add(path.Cost + .45, expected, (Moment(speech.Spoken, expected), 0));
                foreach (var (v, a, b) in speech.Gaps)
                    if (a > last && v < total)
                        Add(path.Cost + Math.Abs(v - expected) - .8 * Math.Min(b - a, .5), v, (b, b - a));
            }
            paths = found.Values.ToList();
            weight -= weights[i - 1];
        }
        Data.Require(paths.Count > 0, string.Join(' ', parts), "the recording is too short for this many subtitles");
        return paths.MinBy(p => p.Cost)!.Chosen;
    }

    /// Leave a readable caption on a cut or well beyond it, respecting the next line and the film end.
    public static int Finish(int start, int spoken, string text, IReadOnlyList<int> cuts, int limit)
    {
        int need = start + Math.Max(Shortest, (30 * text.EnumerateRunes().Count() + Reading - 1) / Reading);
        int end = Math.Min(Math.Max(spoken + Linger, need), spoken + Longest);
        foreach (int cut in cuts)
        {
            if (spoken <= cut && cut < end + Blink && cut >= Math.Min(need, limit))
            {
                end = cut;
                break;
            }
            if (spoken - AfterCut < cut && cut < end) end = Math.Max(end, cut + AfterCut);
        }
        return end + Blink > limit ? limit : end;
    }
}
