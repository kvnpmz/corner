using System.Buffers.Binary;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Text.Json.Serialization;

namespace Gia;

/// Ask once for each distinct recording and return answers in request order.
public sealed class Recognition(IListener listener, string? cacheFolder = null)
{
    const int Most = 2000;
    readonly Lock gate = new();
    readonly string? path = cacheFolder == null ? null : Files.Inside(cacheFolder, "heard.json");

    sealed record Cache([property: JsonPropertyName("answers")] Dictionary<string, Transcript> Answers,
                        [property: JsonPropertyName("checksum")] string Checksum);

    public string Backend => listener.Backend;
    public string Identity => listener.Identity;
    public int LastMisses { get; private set; }

    /// Match the 16-bit WAV samples that the listener gets, with silence at each end when requested.
    public static float[] Quantize(float[] mono, int scale = 32767, int pad = 0)
    {
        if (pad < 0 || scale is not (32767 or 32000)) throw new Failure("Use a non-negative pad and either 32767 or 32000");
        var result = new float[checked(mono.Length + 2 * pad)];
        for (int i = 0; i < mono.Length; i++)
        {
            float x = mono[i];
            if (!float.IsFinite(x)) throw new Failure("Nano needs finite audio samples");
            if (scale == 32000) x = Math.Clamp(x, -1, 1);
            result[i + pad] = unchecked((short)(int)(x * scale)) / 32768f;
        }
        return result;
    }

    /// Return each key's first position and the index of the answer for every request.
    public static (int[] First, int[] Order) Distinct<T>(IReadOnlyList<T> keys) where T : notnull
    {
        Dictionary<T, int> indices = [];
        var first = new List<int>();
        int[] order = new int[keys.Count];
        for (int i = 0; i < keys.Count; i++)
        {
            if (!indices.TryGetValue(keys[i], out int index))
            {
                indices[keys[i]] = index = first.Count;
                first.Add(i);
            }
            order[i] = index;
        }
        return (first.ToArray(), order);
    }

    /// Include the exact floating-point samples and the entire caption before any WAV quantization.
    public static string AlignmentKey(float[] samples, string text)
    {
        using var hash = IncrementalHash.CreateHash(HashAlgorithmName.SHA256);
        Span<byte> length = stackalloc byte[4];
        BinaryPrimitives.WriteInt32LittleEndian(length, samples.Length);
        hash.AppendData(length);
        hash.AppendData(MemoryMarshal.AsBytes(samples.AsSpan()));
        hash.AppendData(Encoding.UTF8.GetBytes(text));
        return Convert.ToHexStringLower(hash.GetHashAndReset());
    }

    static string Digest(Dictionary<string, Transcript> answers) => Files.Digest(JsonSerializer.Serialize(answers, Files.Json));

    Dictionary<string, Transcript> Saved()
    {
        if (path == null || !File.Exists(path)) return [];
        try
        {
            var cache = JsonSerializer.Deserialize<Cache>(File.ReadAllBytes(path), Files.Json);
            if (cache?.Answers != null && cache.Checksum == Digest(cache.Answers)) return cache.Answers;
        }
        catch (Exception e) when (e is JsonException or IOException or UnauthorizedAccessException) { }
        return [];
    }

    /// Rehearing a batch replaces only those answers and retains other recent recordings.
    public Transcript[] Batch(IReadOnlyList<float[]> clips, bool fresh = false)
    {
        lock (gate)
        {
            LastMisses = 0;
            fresh |= Kept.Fresh;
            if (clips.Count == 0) return [];
            var judge = $"{listener.GetType().FullName}:{Backend}:{Identity}";
            var keys = clips.Select(clip => AlignmentKey(clip, judge)).ToArray();
            var (first, order) = Distinct(keys);
            var stored = Saved();
            var answers = new Transcript[first.Length];
            var missing = new List<int>();
            for (int i = 0; i < first.Length; i++)
                if (!fresh && stored.TryGetValue(keys[first[i]],out var found)) answers[i] = found;
                else missing.Add(i);
            Resources.Recognition("transcript",clips.Count,missing.Count,() =>
            {
                foreach (int i in missing)
                {
                    Resources.CheckDeadline();
                    answers[i] = listener.Hear(clips[first[i]]);
                    LastMisses++;
                }
                return true;
            });
            if (path != null && LastMisses != 0)
            {
                foreach (int index in first) stored.Remove(keys[index]);
                var keep = stored.TakeLast(Most).ToDictionary();
                for (int i = 0; i < first.Length; i++) keep[keys[first[i]]] = answers[i];
                Files.Write(path, JsonSerializer.Serialize(new Cache(keep, Digest(keep)), Files.Json) + "\n");
            }
            return order.Select(i => answers[i]).ToArray();
        }
    }
}
