using System.Globalization;

namespace Gia;

public static partial class Sound
{
    /// Mix a mono or stereo clip onto an interleaved stereo layer at a sample boundary.
    public static void Add(float[] layer, SoundClip clip, int start, double db, double pan = 0, double fade = .01)
    {
        Data.Require(clip.Channels is 1 or 2 && clip.Samples.Length % clip.Channels == 0 && layer.Length % 2 == 0,
            "sound", "supply complete mono or stereo samples");
        int count = Math.Min(clip.Length, layer.Length / 2 - start);
        Data.Require(start >= 0 && count > 0 && pan is >= -1 and <= 1 && fade > 0 && double.IsFinite(fade) && double.IsFinite(db),
            "sound", "invalid placement, level, pan or fade");
        var input = clip.Samples.AsSpan(0, count * clip.Channels);
        double scale = Math.Pow(10, db / 20);
        if (clip.Single)
        {
            var floats = new float[input.Length];
            for (int i = 0; i < input.Length; i++) floats[i] = (float)input[i];
            scale = (float)scale / MathF.Max(1e-7f, MathF.Sqrt(Dsp.SumSquares(floats) / floats.Length));
        }
        else scale /= Math.Max(1e-7, Dsp.Rms(input));
        Data.Require(double.IsFinite(scale), "sound", "use a finite level and samples");
        for (int i = 0; i < count; i++)
        {
            int j = i * clip.Channels, k = (start + i)*2;
            double edge = Math.Min(1, Math.Min(i, count - 1 - i) / (Rate * fade));
            double left = input[j] * scale, right = input[j + clip.Channels - 1] * scale;
            if (clip.Single) { left = (float)left; right = (float)right; }
            layer[k] = (float)(layer[k] + left * edge * (1 - pan));
            layer[k+1] = (float)(layer[k+1] + right * edge * (1 + pan));
        }
    }

    /// Write the ordered layers and exact float sum, then limit the final master at 24 bits.
    public static void Master(string folder, IReadOnlyDictionary<string, float[]> stems, double gain)
    {
        Data.Require(stems.Keys.SequenceEqual(Mixer.Stems), "design", "retain the four ordered stems");
        Data.Require(double.IsFinite(gain), "gain", "use a finite level");
        Directory.CreateDirectory(folder);
        var sum = new float[stems["dialogue"].Length];
        foreach (var (name, samples) in stems)
        {
            Data.Require(samples.Length == sum.Length && samples.Length % 2 == 0, name, "supply equal stereo layers");
            for (int i = 0; i < samples.Length; i++) sum[i] += samples[i];
            Wave.WriteFloat(Files.Inside(folder, name + ".wav"), samples);
        }
        string premix = Files.Inside(folder, "premix.wav"), master = Files.Inside(folder, "mix.wav");
        Wave.WriteFloat(premix, sum);
        string change = gain.ToString("R", CultureInfo.InvariantCulture);
        ProcessTool.Run("ffmpeg", [
            "-nostdin", "-y", "-v", "error", "-xerror", "-threads", "1", "-filter_threads", "1", "-i", premix,
            "-af", $"volume={change}dB,alimiter=limit=0.79:attack=4:release=80:level=false:latency=true",
            "-ar", "48000", "-c:a", "pcm_s24le", master
        ], seconds: 120).Require("master");
    }
}
