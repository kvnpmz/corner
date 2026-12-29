namespace Gia;

/// Interleaved samples with the source precision and any previous voice treatment preserved.
public readonly record struct SoundClip(double[] Samples, int Channels = 1, bool Single = false, bool Finished = false)
{
    public int Length => Samples.Length / Channels;
    public static SoundClip From(float[] x, int channels = 1, bool finished = false) =>
        new(Array.ConvertAll(x, s => (double)s), channels, true, finished);

    public SoundClip Slice(int start, int end)
    {
        Data.Require(start >= 0 && start <= end && end <= Length, "clip", "choose a sample range inside the recording");
        return this with { Samples = Samples[(start * Channels)..(end * Channels)] };
    }
}

public static partial class Sound
{
    const double Tau = 2 * Math.PI;
    public static readonly IReadOnlyDictionary<string, (string Stem, double? Duration, double Fade)> Effects =
        new Dictionary<string, (string, double?, double)>
        {
            ["room"] = ("atmosphere", null, .09),
            ["traffic"] = ("atmosphere", 3.6, .24),
            ["knock"] = ("foley", .18, .001),
            ["cloth"] = ("foley", .4, .009),
            ["paper"] = ("foley", .32, .006),
            ["click"] = ("foley", .084, .001),
            ["latch"] = ("foley", .22, .001),
            ["door"] = ("foley", .72, .002)
        };

    /// A clock in seconds, with the first sample at zero.
    public static double[] Clock(double seconds)
    {
        Data.Require(seconds is >= 0 and <= 60, "clock", "use a duration of up to 60 seconds");
        var t = new double[(int)Math.Round(Rate * seconds)];
        for (int i = 0; i < t.Length; i++) t[i] = (double)i / Rate;
        return t;
    }

    /// Normalize the root mean square of a mono or stereo clip to a level in dBFS.
    public static double[] Norm(ReadOnlySpan<double> x, double db)
    {
        double scale = Math.Pow(10, db / 20) / Math.Max(1e-7, Dsp.Rms(x));
        var result = new double[x.Length];
        for (int i = 0; i < x.Length; i++) result[i] = x[i] * scale;
        return result;
    }

    /// Remove rumble, raise presence and ease the peaks unless the recording was already treated.
    public static SoundClip Speech(SoundClip take)
    {
        if (take.Finished) return take with { Finished = false };
        var x = Filt(take.Samples, 80, "highpass", take.Channels);
        var presence = Filt(x, 1500, 4300, take.Channels);
        for (int i = 0; i < x.Length; i++) x[i] += .16 * presence[i];
        double gain = Math.Pow(10, -14d/20) / Math.Max(1e-7, Dsp.Rms(x));
        for (int i = 0; i < x.Length; i++) x[i] = Math.Tanh(x[i] * gain * 1.55);
        return new(x, take.Channels);
    }

    /// Generate unit-level filtered noise from a film's random stream.
    public static double[] Air(Rng rng, int n, double low, double high)
    {
        Data.Require(n is > 0 and <= 2_880_000, "air", "choose a duration of up to 60 seconds");
        var x = rng.StandardNormal(n);
        var (a, b) = Dsp.BandPass(low, high);
        a.Apply(x);
        b.Apply(x);
        double gain = 1 / Math.Max(1e-7, Dsp.Rms(x));
        for (int i = 0; i < n; i++) x[i] *= gain;
        return x;
    }

    /// Synthesize a named house effect for a given duration and seed.
    public static SoundClip Effect(string name, double seconds, Rng rng)
    {
        Data.Require(seconds is >= .01 and <= 60, name, "give 0.01 to 60 seconds");
        int n = (int)Math.Round(seconds * Rate);
        double[] Noise(double low, double high) => Air(rng, n, low, high);
        var x = new double[name is "room" or "traffic" ? 2*n : n];
        switch (name)
        {
            case "room":
            {
                var bed = Noise(90, 540);
                for (int c = 0; c < 2; c++)
                {
                    var diffuse = Noise(470, 2080);
                    for (int i = 0; i < n; i++) x[2*i+c] = bed[i] + .32*diffuse[i];
                }
                return new(x, 2);
            }
            case "traffic":
            {
                double hz = rng.Uniform(83, 135);
                var bottom = Noise(160, 1050);
                var upper = Noise(650, 2600);
                for (int i = 0; i < n; i++)
                {
                    double t = (double)i / Rate, u = (double)i / (n - 1);
                    double phase = Tau * hz * t * (1.07 - .085 * u);
                    double motor = Math.Sin(phase) + .38*Math.Sin(phase*2) + .14*Math.Sin(phase*3);
                    double road = bottom[i] + .2*upper[i];
                    double d = 5.8 * (u - .42);
                    double car = (road + .52*motor) / (1 + d*d);
                    double side = .32*Math.Tanh(6*(u-.42));
                    x[2*i] = car * (1-side);
                    x[2*i+1] = car * (1+side);
                }
                return new(x, 2);
            }
            case "knock":
            {
                double hz = rng.Uniform(135, 205);
                var attack = Noise(400, 4200);
                var hollow = Noise(90, 480);
                for (int i = 0; i < n; i++)
                {
                    double t = (double)i / Rate, phase = Tau * hz * t;
                    double body = Math.Sin(phase) + .46*Math.Sin(1.68*phase) + .18*Math.Sin(3.5*phase);
                    x[i] = attack[i] * Math.Exp(-155*t) + (body + .7*hollow[i]) * Math.Exp(-38*t);
                }
                break;
            }
            case "cloth":
            {
                var bottom = Noise(290, 1500);
                var upper = Noise(1750, 3700);
                for (int i = 0; i < n; i++)
                {
                    double u = (double)i / (n - 1);
                    x[i] = (bottom[i] + .19*upper[i]) * Math.Pow(Math.Sin(Math.PI * Math.Pow(u,.8)),1.7);
                }
                break;
            }
            case "paper":
            {
                var grain = Noise(710, 5900);
                for (int i = 0; i < n; i++)
                {
                    double t = (double)i / Rate;
                    double chatter = .34 + .66*Math.Pow(Math.Sin(Tau*(14*t + 36*t*t)), 4);
                    double edge = Math.Sin(Math.PI*i/(n-1));
                    x[i] = grain[i] * chatter * edge * edge;
                }
                break;
            }
            case "click":
            {
                var pulse = Noise(900, 4500);
                double hz = rng.Uniform(650, 715);
                for (int i = 0; i < n; i++)
                {
                    double t = (double)i / Rate;
                    x[i] = (pulse[i] + 1.7*Math.Sin(Tau*hz*t)) * Math.Exp(-111*t);
                }
                break;
            }
            case "latch":
                Clack(0, 768, .28, .71);
                Clack(Spf, 351, .53, 1);
                break;
            case "door":
                Thud(0, 108, 1622, 94, .069, 1);
                Thud(Spf, 78, 339, 68, .12, .71);
                Thud(Spf, 757, 4257, 603, .058, .32);
                break;
            default: throw new Failure($"{name}: choose {string.Join(", ", Effects.Keys)}");
        }
        return new(x);

        void Clack(int start, double hz, double size, double level)
        {
            var grain = Noise(.6*hz, 4.7*hz);
            var hit = Noise(550, 5300);
            for (int i = start; i < n; i++)
            {
                double u = (double)i / Rate - (double)start / Rate, y = u / size;
                double ring = Math.Sin(Tau*hz*u) * Math.Exp(-19*y) + .51*Math.Sin(Tau*1.61*hz*u) * Math.Exp(-28*y);
                x[i] += level * (ring + .68*grain[i]*Math.Exp(-22*y) + .53*hit[i]*Math.Exp(-95*y));
            }
        }

        void Thud(int start, double low, double high, double hz, double decay, double level)
        {
            var noise = Noise(low, high);
            for (int i = start; i < n; i++)
            {
                double u = (double)i / Rate - (double)start / Rate;
                double body = .78*Math.Sin(Tau*hz*u) * (1 + .4*Math.Sin(86*u)) + .66*noise[i];
                x[i] += level * body * Math.Exp(-u/decay);
            }
        }
    }
}
