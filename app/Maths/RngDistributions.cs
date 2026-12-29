namespace Gia;

public sealed partial class Rng
{
    private const double NormalEdge = 3.654152885361009;
    private const double InverseEdge = 0.2736612373297583;
    private const double ExponentialEdge = 7.69711747013105;

    /// Draw a standard normal deviate with the same Ziggurat tables as NumPy.
    public double StandardNormal()
    {
        while (true)
        {
            ulong word = Raw();
            int i = (byte)word;
            ulong magnitude = (word >> 9) & 0xFFFFFFFFFFFFFUL;
            double x = magnitude * WI[i];
            if ((word & 256) != 0) x = -x;
            if (magnitude < KI[i]) return x;
            if (i == 0)
            {
                while (true)
                {
                    double tail = -InverseEdge * LogOnePlus(-Random());
                    double y = -LogOnePlus(-Random());
                    if (y + y > tail * tail)
                        return (magnitude & 256) != 0 ? -(NormalEdge + tail) : NormalEdge + tail;
                }
            }
            if ((FI[i - 1] - FI[i]) * Random() + FI[i] < Math.Exp(-0.5 * x * x)) return x;
        }
    }

    /// Use the single-precision stream for the painted material maps.
    public float StandardNormalFloat()
    {
        while (true)
        {
            uint word = HalfWord();
            int i = (byte)word;
            uint magnitude = word >> 9;
            float x = magnitude * WIF[i];
            if ((word & 256) != 0) x = -x;
            if (magnitude < KIF[i]) return x;
            if (i == 0)
            {
                while (true)
                {
                    float tail = -(float)InverseEdge * (float)LogOnePlus(-RandomFloat());
                    float y = -(float)LogOnePlus(-RandomFloat());
                    if (y + y > tail * tail)
                        return (magnitude & 256) != 0 ? -((float)NormalEdge + tail) : (float)NormalEdge + tail;
                }
            }
            if ((FIF[i - 1] - FIF[i]) * RandomFloat() + FIF[i] < Math.Exp(-0.5 * x * x)) return x;
        }
    }

    public double Normal(double loc = 0, double scale = 1)
    {
        if (double.IsNegative(scale)) throw new ArgumentOutOfRangeException(nameof(scale));
        return loc + scale * StandardNormal();
    }

    private double StandardExponential()
    {
        while (true)
        {
            ulong word = Raw() >> 3;
            int i = (byte)word;
            ulong magnitude = word >> 8;
            double x = magnitude * WE[i];
            if (magnitude < KE[i]) return x;
            if (i == 0) return ExponentialEdge - LogOnePlus(-Random());
            if ((FE[i - 1] - FE[i]) * Random() + FE[i] < Math.Exp(-x)) return x;
        }
    }

    private double StandardGamma(double shape)
    {
        if (shape == 1) return StandardExponential();
        if (shape < 1)
        {
            while (true)
            {
                double u = Random();
                double v = StandardExponential();
                if (u <= 1 - shape)
                {
                    double x = Math.Pow(u, 1 / shape);
                    if (x <= v) return x;
                }
                else
                {
                    double y = -Math.Log((1 - u) / shape);
                    double x = Math.Pow(1 - shape + shape * y, 1 / shape);
                    if (x <= v + y) return x;
                }
            }
        }
        double b = shape - 1.0 / 3.0;
        double c = 1 / Math.Sqrt(9 * b);
        while (true)
        {
            double x = StandardNormal();
            double v = 1 + c * x;
            if (v <= 0) continue;
            v = v * v * v;
            double u = Random();
            if (u < 1 - 0.0331 * (x * x) * (x * x) ||
                Math.Log(u) < 0.5 * x * x + b * (1 - v + Math.Log(v)))
                return b * v;
        }
    }

    /// Draw a beta-distributed value, used for the grain in footstep recordings.
    public double Beta(double a, double b)
    {
        if (!(a > 0)) throw new ArgumentOutOfRangeException(nameof(a));
        if (!(b > 0)) throw new ArgumentOutOfRangeException(nameof(b));
        if (a <= 1 && b <= 1)
        {
            if (a < 3e-103 && b < 3e-103) return Random() < a / (a + b) ? 1 : 0;
            while (true)
            {
                double u = Random();
                double v = Random();
                double x = Math.Pow(u, 1 / a);
                double y = Math.Pow(v, 1 / b);
                if (x + y > 1) continue;
                if (x > 0 && y > 0) return x / (x + y);
                double logX = Math.Log(u) / a;
                double logY = Math.Log(v) / b;
                double maximum = Math.Max(logX, logY);
                logX -= maximum;
                logY -= maximum;
                return Math.Exp(logX - LogOnePlus(Math.Exp(Math.Min(logX, logY))));
            }
        }
        double ga = StandardGamma(a);
        double gb = StandardGamma(b);
        return ga / (ga + gb);
    }
}
