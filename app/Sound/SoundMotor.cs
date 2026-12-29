namespace Gia;

public static partial class Sound
{
    /// Turn the starter just before the engine catches.
    public static double[] Starter(int count, Rng rng)
    {
        var result = Air(rng, count, 180, 1400);
        double sum = 0;
        for (int i = 0; i < count; i++)
        {
            double t = (double)i / Rate;
            sum += 443 + 53*Math.Sin(42*t) + 176*t;
            double phase = Tau * sum / Rate;
            result[i] = (Math.Sin(phase) + .46*Math.Sin(2*phase) + result[i]) * (.66 + .32*Math.Cos(42*t));
        }
        return result;
    }

    /// Catch, idle, then accelerate from the departure time in seconds.
    public static double[] Motor(int count, Rng rng, double? leave = null)
    {
        var low = Air(rng, count, 78, 345);
        var high = Air(rng, count, 355, 871);
        var result = new double[count];
        double sum = 0;
        var power = new double[16];
        for (int j = 1; j <= 15; j++) power[j] = Math.Pow(j, .88);
        for (int i = 0; i < count; i++)
        {
            double t = (double)i / Rate;
            double away = leave == null ? 0 : Math.Max(0, t - leave.Value);
            sum += 53 + 65*Math.Exp(-2.9*t) + 64*away + 1.75*Math.Sin(24*t);
            double phase = Tau * sum / Rate;
            double body = 0;
            for (int j = 1; j <= 15; j++) body += Math.Sin(j*phase + .11*j*j) / power[j];
            body += .39*low[i] + .15*high[i]*(.65 + .35*Math.Cos(phase));
            result[i] = body * (1 + .88*Math.Exp(-6*t));
        }
        return result;
    }

    /// Change the apparent distance and enclosure of a continuous sound.
    public static double[] Heard(double[] x, string view)
    {
        double[] y, mid;
        switch (view)
        {
            case "full": return x;
            case "distant": return Filt(x, 430, 2600);
            case "near":
                y = Filt(x, 150, 5800);
                mid = Filt(y, 600, 3300);
                for (int i = 0; i < x.Length; i++) y[i] -= .35 * mid[i];
                return y;
            case "muffled":
                y = Filt(x, 46, 1100);
                mid = Filt(x, 160, 3350);
                for (int i = 0; i < x.Length; i++) y[i] += .28*mid[i];
                return y;
            default: throw new Failure($"{view}: choose near, muffled, distant or full");
        }
    }
}
