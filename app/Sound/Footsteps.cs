namespace Gia;

public static partial class Footsteps
{
    /// Find the fractional frame where each raised foot arrives at the ground.
    public static (double Frame, string Actor, string Side)[] Contacts(IReadOnlyDictionary<string, double[]> walks, int start = 0)
    {
        List<(double Frame, string Actor, string Side)> cues = [];
        foreach (var (actor, walk) in walks)
        {
            if (!walk.All(double.IsFinite)) throw new Failure($"invalid walk values for {actor}");
            for (int i = 0; i + 1 < walk.Length; i++)
            {
                double a = walk[i], b = walk[i + 1];
                if (a > 0 && b <= 0 || a < 0 && b >= 0)
                    cues.Add((start + i + a / (a - b), actor, a > 0 ? "L" : "R"));
            }
        }
        return cues.OrderBy(c => c.Frame).ThenBy(c => c.Actor, StringComparer.Ordinal).ThenBy(c => c.Side, StringComparer.Ordinal).ToArray();
    }

    /// Make one dry mono step at 48 kHz. Supply the body frequency in Hz for a new actor.
    public static double[] Shoe(Rng rng, string actor, double? frequency = null)
    {
        double scaledRate = Sound.Rate * rng.Uniform(.86, 1.16);
        int count = (int)Math.Round(scaledRate * rng.Uniform(.18, .255));
        double last = (count - 1) / scaledRate;

        double[] Band(double lo, double hi)
        {
            var (first, second) = Dsp.BandPass(lo, hi);
            double[] signal = rng.StandardNormal(count);
            first.Apply(signal);
            second.Apply(signal);
            double mean = signal.Average(), sum = 0;
            foreach (double sample in signal)
            {
                double distance = sample - mean;
                sum += distance * distance;
            }
            double deviation = Math.Sqrt(sum / count);
            for (int i = 0; i < count; i++) signal[i] /= deviation;
            return signal;
        }

        double body = (frequency ?? actor switch
        {
            "M" => 190, "G" => 233, "F" => 304, "C" => 292,
            _ => throw new Failure($"footsteps: supply a body frequency in Hz for {actor}")
        }) * rng.Uniform(.86, 1.14);
        double rise = rng.Uniform(.003, .008), fall = rng.Uniform(.031, .052);
        var bottom = Band(body * .50, body * 1.52);
        var upper = Band(325, rng.Uniform(690, 1100));
        var grain = Band(rng.Uniform(610, 1040), rng.Uniform(1750, 3900));
        var grit = rng.Beta(1.7, 2.5, rng.Integers(17, 44));
        double step = last / (grit.Length - 1);
        double centre = rng.Uniform(.025, .093), width = rng.Uniform(.019, .053);
        double amount = rng.Uniform(.045, .20) * (actor is "F" or "C" ? 1.45 : .85);
        double strength = rng.Uniform(.15, .45);
        var sole = new double[count];
        for (int i = 0; i < count; i++)
        {
            double t = i / scaledRate;
            double pressure = Math.Pow(1 - Math.Exp(-t / rise), 1.6) * Math.Exp(-t / fall);
            int k = Math.Min((int)(t / step), grit.Length - 2);
            double roughness = grit[k] + (grit[k + 1] - grit[k]) * ((t - k * step) / step);
            double phase = (t - centre) / width;
            double drag = Math.Exp(-.5 * phase * phase);
            double value = pressure * (bottom[i] + upper[i] * strength) + amount * grain[i] * roughness * drag;
            value *= Math.Clamp(Math.Min(t / .005, (last - t) / .03), 0, 1);
            sole[i] = Math.Tanh(value * .82);
        }
        return sole;
    }
}
