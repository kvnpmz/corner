namespace Gia;

public static partial class Sound
{
    public static double[] Filt(ReadOnlySpan<double> source, double low, double high, int channels = 1) =>
        Dsp.Filter(source, low, high, channels);

    public static double[] Filt(ReadOnlySpan<double> source, double cutoff, string type, int channels = 1) =>
        Dsp.Filter(source, cutoff, type, channels);

    /// Turn a line of speech into a row of jaw, hiss, round and wide controls for every picture.
    public static double[][] Shapes(float[] trimmed)
    {
        Data.Require(trimmed.Length > 0, "articulation", "supply a recording");
        int count = (trimmed.Length + Spf - 1) / Spf;
        var energy = new float[count];
        Span<float> final = stackalloc float[Spf];
        for (int i = 0; i < count; i++)
        {
            var part = trimmed.AsSpan(i * Spf, Math.Min(Spf, trimmed.Length - i * Spf));
            if (part.Length < Spf)
            {
                final.Clear();
                part.CopyTo(final);
                energy[i] = MathF.Sqrt(Dsp.SumSquares(final) / Spf);
            }
            else energy[i] = MathF.Sqrt(Dsp.SumSquares(part) / Spf);
        }
        float level = Dsp.Percentile(energy, 90);
        Data.Require(level > 0 && float.IsFinite(level), "articulation", "recording has no measurable speech");
        var scratch = new double[trimmed.Length];
        var high = FilteredEnergy(Dsp.HighPass(3100), null);
        var lower = Dsp.BandPass(230, 920);
        var middle = Dsp.BandPass(1360, 2800);
        var low = FilteredEnergy(lower.First, lower.Second);
        var mid = FilteredEnergy(middle.First, middle.Second);
        var jaw = new double[count];
        var hiss = new double[count];
        var round = new double[count];
        var wide = new double[count];
        for (int i = 0; i < count; i++)
        {
            float e = energy[i];
            float normed = Math.Clamp(MathF.Pow(e / level, .85f), 0, 1);
            hiss[i] = Math.Clamp(high[i] / (e + .06f) * 3, 0, 1);
            wide[i] = Math.Clamp(mid[i] / (e + .024f) * 2 - .36, 0, 1) * (1 - hiss[i] * .72);
            round[i] = Math.Clamp((low[i] - mid[i]) / (e + .02f) * 1.8 - .68, 0, 1);
            jaw[i] = normed * (1 - .56 * hiss[i]);
        }
        jaw = Dsp.Gaussian(jaw, .51);
        round = Dsp.Gaussian(round, .96);
        wide = Dsp.Gaussian(wide, .95);
        var rows = new double[count][];
        for (int i = 0; i < rows.Length; i++) rows[i] = [jaw[i], hiss[i], round[i], wide[i]];
        return rows;

        double[] FilteredEnergy(Biquad first, Biquad? second)
        {
            for (int i = 0; i < trimmed.Length; i++) scratch[i] = trimmed[i];
            first.Apply(scratch);
            second?.Apply(scratch);
            var levels = new double[count];
            for (int i = 0; i < count; i++)
            {
                double sum = 0;
                int stop = Math.Min((i + 1) * Spf, scratch.Length);
                for (int sample = i * Spf; sample < stop; sample++) sum += scratch[sample] * scratch[sample];
                levels[i] = Math.Sqrt(sum / Spf);
            }
            return levels;
        }
    }
}
