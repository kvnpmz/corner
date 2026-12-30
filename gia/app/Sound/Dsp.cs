using System.Numerics;

namespace Gia;

/// One normalised second-order filter section, as used by the shared sound effects.
public readonly record struct Biquad(double B0, double B1, double B2, double A1, double A2)
{
    /// Apply the section to one or more independent channels of interleaved samples.
    public void Apply(Span<double> samples, int channels = 1)
    {
        Data.Require(channels > 0 && samples.Length % channels == 0, "filter", "use complete sample frames");
        for (int c = 0; c < channels; c++)
        {
            double first = 0, second = 0;
            for (int i = c; i < samples.Length; i += channels)
            {
                double value = samples[i];
                double y = B0 * value + first;
                first = B1 * value - A1 * y + second;
                second = B2 * value - A2 * y;
                samples[i] = y;
            }
        }
    }
}

public static partial class Dsp
{
    static double Warp(double frequency, int rate)
    {
        Data.Require(frequency > 0 && frequency < rate * .5, "filter", $"use a cutoff between zero and {rate * .5} Hz");
        return Math.Tan(Math.PI * frequency / rate);
    }

    static Biquad Cut(double cutoff, bool high, int rate)
    {
        double w = Warp(cutoff, rate);
        double w2 = w * w, damping = Math.Sqrt(2) * w;
        double divisor = 1 + damping + w2;
        double gain = (high ? 1 : w2) / divisor;
        return new(gain, (high ? -2 : 2) * gain, gain, 2 * (w2 - 1) / divisor, (1 - damping + w2) / divisor);
    }

    public static Biquad HighPass(double cutoff, int rate = Sound.Rate) => Cut(cutoff, true, rate);
    public static Biquad LowPass(double cutoff, int rate = Sound.Rate) => Cut(cutoff, false, rate);

    /// Design a two-pole Butterworth bandpass prototype and map its two sections to the sample clock.
    public static (Biquad First, Biquad Second) BandPass(double low, double high, int rate = Sound.Rate)
    {
        Data.Require(low < high, "filter", "use increasing limits for the pass band");
        double lower = Warp(low, rate), upper = Warp(high, rate);
        double width = upper - lower;
        var centre = Math.Sqrt(upper * lower);
        var pole = new Complex(-Math.Cos(Math.PI / 4), Math.Sin(Math.PI / 4)) * (width * .5);
        var delta = Complex.Sqrt(pole * pole - centre * centre);
        var plus = pole + delta;
        var minus = pole - delta;
        var a = (1 + plus) / (1 - plus);
        var b = (1 + minus) / (1 - minus);
        var gain = width * width / (Square(1 - plus) * Square(1 - minus));
        if (Square(a) > Square(b)) (a, b) = (b, a);
        double sign = b.Real >= 0 ? 2 : -2;
        return (new(gain, gain * sign, gain, -2 * a.Real, Square(a)),
                new(1, -sign, 1, -2 * b.Real, Square(b)));

        static double Square(Complex x) => x.Real * x.Real + x.Imaginary * x.Imaginary;
    }

    public static double[] Filter(ReadOnlySpan<double> source, double low, double high, int channels = 1)
    {
        var (first, second) = BandPass(low, high);
        var result = source.ToArray();
        first.Apply(result, channels);
        second.Apply(result, channels);
        return result;
    }

    public static double[] Filter(ReadOnlySpan<double> source, double cutoff, string type, int channels = 1)
    {
        var section = type switch
        {
            "highpass" => HighPass(cutoff),
            "lowpass" => LowPass(cutoff),
            _ => throw new Failure($"filter: use highpass, lowpass or two frequencies for bandpass, received {type}")
        };
        var result = source.ToArray();
        section.Apply(result, channels);
        return result;
    }

    /// Smooth each channel with a unit-sum Gaussian, reflecting the ends about the outer half-samples.
    public static double[] Gaussian(ReadOnlySpan<double> x, double sigma, int channels = 1, double truncate = 4)
    {
        Data.Require(double.IsFinite(sigma) && sigma >= 0 && double.IsFinite(truncate) && truncate > 0,
            "smoothing", "choose nonnegative, finite width and positive reach");
        Data.Require(channels > 0 && x.Length % channels == 0, "smoothing", "use complete sample frames");
        int n = x.Length / channels;
        int radius = checked((int)(sigma * truncate + .5));
        if (radius == 0 || n < 2) return x.ToArray();
        double[] weights = new double[radius + 1];
        double total = 1;
        weights[0] = 1;
        for (int offset = 1; offset <= radius; offset++)
        {
            weights[offset] = Math.Exp(-.5 / (sigma * sigma) * ((double)offset * offset));
            total += 2 * weights[offset];
        }
        for (int i = 0; i < weights.Length; i++) weights[i] /= total;
        var result = new double[x.Length];
        int first = Math.Min(radius, n) * channels, stop = x.Length - first;
        int width = Vector<double>.Count;
        for (int i = 0; i < x.Length;)
        {
            if (i >= first && i <= stop - width && Vector.IsHardwareAccelerated)
            {
                var sum = new Vector<double>(x.Slice(i, width)) * weights[0];
                for (int j = radius; j > 0; j--)
                {
                    int d = j*channels;
                    var a = new Vector<double>(x.Slice(i-d, width));
                    var b = new Vector<double>(x.Slice(i+d, width));
                    sum += (a + b) * weights[j];
                }
                sum.CopyTo(result, i);
                i += width;
            }
            else
            {
                int sample = i / channels, c = i % channels;
                double sum = weights[0] * x[i];
                for (int j = radius; j > 0; j--)
                {
                    int a = Reflect(sample - j, n) * channels + c;
                    int b = Reflect(sample + j, n) * channels + c;
                    sum += weights[j] * (x[a] + x[b]);
                }
                result[i++] = sum;
            }
        }
        return result;

        static int Reflect(int index, int count)
        {
            int k = index % (2 * count);
            if (k < 0) k += 2 * count;
            return k < count ? k : 2 * count - 1 - k;
        }
    }

    /// Use the float32, eight-lane pairwise reduction used for the speech envelope.
    internal static float SumSquares(ReadOnlySpan<float> values)
    {
        int n = values.Length;
        if (n > 128)
        {
            int half = (n / 2) & ~7;
            return SumSquares(values[..half]) + SumSquares(values[half..]);
        }
        float sum = 0;
        int i = 0;
        if (n >= 8)
        {
            float a = 0, b = 0, c = 0, d = 0, e = 0, f = 0, g = 0, h = 0;
            for (; i + 7 < n; i += 8)
            {
                a += values[i] * values[i];
                b += values[i+1] * values[i+1];
                c += values[i+2] * values[i+2];
                d += values[i+3] * values[i+3];
                e += values[i+4] * values[i+4];
                f += values[i+5] * values[i+5];
                g += values[i+6] * values[i+6];
                h += values[i+7] * values[i+7];
            }
            sum = ((a + b) + (c + d)) + ((e + f) + (g + h));
        }
        for (; i < n; i++) sum += values[i] * values[i];
        return sum;
    }

    public static float Percentile(ReadOnlySpan<float> x, double percent)
    {
        Data.Require(x.Length > 0 && percent is >= 0 and <= 100, "percentile", "use samples and a percentile from 0 to 100");
        var copy = x.ToArray();
        Array.Sort(copy);
        double at = (x.Length - 1) * (percent / 100);
        int i = (int)at;
        if (i == copy.Length - 1) return copy[i];
        float delta = copy[i+1] - copy[i];
        double t = at - i;
        return t < .5 ? copy[i] + delta * (float)t : copy[i+1] - delta * (float)(1 - t);
    }
}
