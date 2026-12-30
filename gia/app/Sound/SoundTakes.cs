namespace Gia;

public enum SpeechTrim { Core, Standard }

public static partial class Sound
{
    const int Tick = 480;
    const int Fade = 96;
    readonly record struct TrimKey(string Path, string Digest, SpeechTrim Profile, string Edits);
    static readonly LinkedList<(TrimKey Key, float[] Data)> recent = new();
    static readonly Dictionary<TrimKey, LinkedListNode<(TrimKey Key, float[] Data)>> trimmed = [];

    /// Read a voice recording with the leading and trailing silence removed.
    public static float[] Wav(string path) => Wav(path, SpeechTrim.Standard);

    public static float[] Wav(string path, SpeechTrim profile, IReadOnlyList<(int First, int End)>? edits = null)
    {
        path = Path.GetFullPath(path);
        string hash = Files.Sha(path);
        var cut = edits?.ToArray() ?? [];
        var key = new TrimKey(path, hash, profile, string.Join(",", cut.Select(pair => $"{pair.First}/{pair.End}")));
        lock (recent)
        {
            if (trimmed.TryGetValue(key, out var item))
            {
                recent.Remove(item);
                recent.AddLast(item);
                return (float[])item.Value.Data.Clone();
            }
        }
        var raw = DecodeTake(path,hash);
        Data.Require(Files.Sha(path) == hash, path, "recording changed during decoding");
        var x = Trim(raw, profile, cut, path);
        lock (recent)
        {
            if (!trimmed.ContainsKey(key))
            {
                if (recent.Count == 96)
                {
                    trimmed.Remove(recent.First!.Value.Key);
                    recent.RemoveFirst();
                }
                trimmed.Add(key, recent.AddLast((key, x)));
            }
        }
        return (float[])x.Clone();
    }

    public static bool Finished(string path) =>
        Path.GetFileName(path).StartsWith("pocket-marv-atlanta-clear-v1-", StringComparison.Ordinal)
        || Path.GetFileName(path).StartsWith("pocket-marv-deadpan-tone-v1-", StringComparison.Ordinal);

    /// Locate speech in ten millisecond blocks, retaining faint consonants and delayed stops.
    public static (int Start, int End) TrimBounds(ReadOnlySpan<float> raw, SpeechTrim profile = SpeechTrim.Standard,
        string path = "take")
    {
        Data.Require(raw.Length >= Tick, path, "invalid recording shorter than 10 ms");
        foreach (float value in raw)
            if (!float.IsFinite(value)) throw new Failure($"{path}: invalid recording");
        var energy = new float[raw.Length / Tick];
        float peak = 0;
        for (int i = 0; i < energy.Length; i++)
        {
            energy[i] = MathF.Sqrt(Dsp.SumSquares(raw.Slice(i * Tick, Tick)) / Tick);
            peak = Math.Max(peak, energy[i]);
        }
        Data.Require(peak > 0 && float.IsFinite(peak), path, "silent or invalid recording");
        int first = Array.FindIndex(energy, e => e > peak * .036f);
        int last = Array.FindLastIndex(energy, e => e > peak * .036f);
        Data.Require(first >= 0, path, "silent recording");
        int start = Math.Max(0, first - 2), end = last + 5;
        if (profile == SpeechTrim.Standard)
        {
            float threshold = peak * .005f;
            for (int i = Math.Max(0, start - 10); i < start && i + 1 < energy.Length; i++)
            {
                if (!(energy[i] > threshold && energy[i+1] > threshold)) continue;
                start = Math.Max(0, i - 1);
                break;
            }
            for (int i = Math.Min(energy.Length - 2, end + 18); i >= end - 1; i--)
            {
                if (!(energy[i] > threshold && energy[i+1] > threshold)) continue;
                end = i + 3;
                break;
            }
        }
        return (start * Tick, Math.Min(raw.Length, end * Tick));
    }

    /// Apply optional pause cuts in ten millisecond units relative to the trimmed recording.
    public static float[] Trim(ReadOnlySpan<float> raw, SpeechTrim profile = SpeechTrim.Standard,
        IReadOnlyList<(int First, int End)>? edits = null, string path = "take")
    {
        var (start, stop) = TrimBounds(raw, profile, path);
        var x = raw[start..stop].ToArray();
        if (edits != null)
            for (int i = edits.Count - 1; i >= 0; i--)
                x = Remove(x, checked(edits[i].First * Tick), checked(edits[i].End * Tick));
        return x;
    }

    /// Remove quiet frames of a take, leaving its untrimmed outer silence and both syllables intact.
    public static float[] Shorten(ReadOnlySpan<float> raw, int first, int end)
    {
        var (start, stop) = TrimBounds(raw);
        var middle = Remove(raw[start..stop], checked(first * Spf), checked(end * Spf));
        return [..raw[..start], ..middle, ..raw[stop..]];
    }

    static float[] Remove(ReadOnlySpan<float> x, int first, int end)
    {
        const string message = "choose only quiet samples inside the pause, leave both syllables intact";
        Data.Require(first >= Fade && first < end && end <= x.Length - Fade, "shorten", message);
        float peak = 0, removed = 0;
        foreach (float value in x) peak = Math.Max(peak, Math.Abs(value));
        foreach (float value in x[first..end]) removed = Math.Max(removed, Math.Abs(value));
        Data.Require(removed < .013f * peak, "shorten", message);
        float[] result = [..x[..first], ..x[end..]];
        for (int j = 0; j < Fade; j++)
        {
            var envelope = 1 - j * (1d / (Fade - 1));
            result[first - Fade + j] = (float)(result[first - Fade + j] * envelope);
            result[first + Fade - j - 1] = (float)(result[first + Fade - j - 1] * envelope);
        }
        return result;
    }
}
