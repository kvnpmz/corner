namespace Gia;

public static partial class Dsp
{
    /// Set the high-frequency gain above a first-order analogue shelf, with unity gain below it.
    public static double[] Shelf(ReadOnlySpan<double> x, double corner, double gain, int channels = 1)
    {
        Data.Require(corner > 0 && double.IsFinite(corner) && double.IsFinite(gain), "shelf", "provide corner frequency and gain");
        double k = Math.PI * corner / Sound.Rate;
        var result = x.ToArray();
        new Biquad((gain + k) / (1 + k), (k - gain) / (1 + k), 0, (k - 1) / (1 + k), 0).Apply(result, channels);
        return result;
    }

    /// Take the maximum in a centred sliding window, reflecting the samples at each edge.
    public static double[] Maximum(ReadOnlySpan<double> x, int width, int channels = 1)
    {
        Data.Require(width is >= 1 and <= 2_880_000 && channels > 0 && x.Length % channels == 0,
            "maximum", "provide a positive window and complete sample frames");
        int n = x.Length / channels;
        if (n <= 1 || width == 1) return x.ToArray();
        var result = new double[x.Length];
        var indices = new int[width];
        var queue = new double[width];
        int left = width / 2, right = width - left - 1;
        for (int c = 0; c < channels; c++)
        {
            int head = 0, count = 0;
            for (int i = -left; i < n + right; i++)
            {
                int at = i % (2*n);
                if (at < 0) at += 2*n;
                if (at >= n) at = 2*n - at - 1;
                double v = x[at*channels+c];
                if (count > 0 && indices[head] <= i - width)
                {
                    if (++head == width) head = 0;
                    count--;
                }
                while (count > 0 && queue[(head + count - 1) % width] <= v) count--;
                int end = (head + count) % width;
                indices[end] = i;
                queue[end] = v;
                count++;
                if (i >= right) result[(i-right)*channels+c] = queue[head];
            }
        }
        return result;
    }

    /// Resample by an integer ratio using a Kaiser-windowed, zero-phase polyphase filter.
    public static double[] Resample(ReadOnlySpan<double> x, int up, int down, int channels = 1)
    {
        Data.Require(up > 0 && down > 0 && channels is 1 or 2 && x.Length % channels == 0,
            "resample", "provide a positive ratio and complete sample frames");
        int a = up, b = down;
        while (b != 0) (a, b) = (b, a % b);
        up /= a;
        down /= a;
        if (up == down || x.IsEmpty) return x.ToArray();
        int n = x.Length / channels;
        long length = ((long)n * up + down - 1) / down;
        int ratio = Math.Max(up, down);
        Data.Require(length <= 2_880_000 && ratio <= 48_000, "resample", "use a film-sized clip and an audio-rate ratio");
        int half = 10 * ratio;
        var h = new double[2*half+1];
        double sum = 0;
        for (int k = -half; k <= half; k++)
        {
            double angle = (double)k / ratio;
            double u = (double)k / half;
            double w = 6.25 * Math.Max(0, 1 - u*u);
            double window = 1, term = 1;
            for (int i = 1; i <= 24; i++)
            {
                term *= w / (i*i);
                window += term;
                if (term < 1e-17) break;
            }
            double v = angle == 0 ? 1 : Math.Sin(Math.PI*angle)/(Math.PI*angle);
            sum += h[k + half] = v * window;
        }
        for (int i = 0; i < h.Length; i++) h[i] *= up / sum;
        var result = new double[length*channels];
        for (int i = 0; i < length; i++)
        {
            long at = (long)i * down;
            int first = (int)Math.Max(0, (at - half + up - 1) / up);
            int last = (int)Math.Min(n - 1, (at + half) / up);
            int offset = (int)(at + half - (long)first * up);
            for (int c = 0; c < channels; c++)
            {
                double total = 0;
                int k = offset;
                for (int j = first; j <= last; j++, k -= up) total += x[j*channels+c] * h[k];
                result[i*channels+c] = total;
            }
        }
        return result;
    }

    public static double Rms(ReadOnlySpan<double> x)
    {
        double sum = 0;
        foreach (double v in x) sum += v*v;
        return Math.Sqrt(sum / x.Length);
    }

    public static double Std(ReadOnlySpan<double> x)
    {
        double avg = 0;
        foreach (double v in x) avg += v;
        avg /= x.Length;
        double energy = 0;
        foreach (double v in x) energy += (v - avg)*(v - avg);
        return Math.Sqrt(energy / x.Length);
    }

    public static double Std(ReadOnlySpan<float> x)
    {
        double avg = 0;
        foreach (float v in x) avg += v;
        avg /= x.Length;
        double energy = 0;
        foreach (float v in x) energy += (v - avg)*(v - avg);
        return Math.Sqrt(energy / x.Length);
    }

    /// Interpolate successive control points, keeping the endpoint values outside the interval.
    public static double[] Interp(ReadOnlySpan<double> x, double[] keys, double[] values)
    {
        Data.Require(keys.Length == values.Length && keys.Length > 0, "interpolation", "match the times and values");
        for (int k = 1; k < keys.Length; k++)
            Data.Require(keys[k] > keys[k-1], "interpolation", "choose increasing times");
        var result = new double[x.Length];
        int j = 0;
        for (int i = 0; i < x.Length; i++)
        {
            double v = x[i];
            if (v <= keys[0]) result[i] = values[0];
            else if (v >= keys[^1]) result[i] = values[^1];
            else
            {
                if (v < keys[j]) j = 0;
                while (v >= keys[j+1]) j++;
                result[i] = values[j] + (v - keys[j]) * ((values[j+1] - values[j]) / (keys[j+1] - keys[j]));
            }
        }
        return result;
    }
}
