namespace Gia;

public sealed partial class Rng
{
    /// Retain the low bits of log(1+x) in the tails of the normal and beta samplers.
    private static double LogOnePlus(double x)
    {
        const double ln2High = 6.93147180369123816490e-01;
        const double ln2Low = 1.90821492927058770002e-10;
        double f = x, correction = 0;
        int exponent = 0;
        if (Math.Abs(x) < 3.725290298461914e-9) return x - x * x * 0.5;
        if (x < -0.2928932188134524 || x >= 0.4142135623730951)
        {
            double shifted = 1 + x;
            ulong bits = BitConverter.DoubleToUInt64Bits(shifted);
            exponent = (int)(bits >> 52) - 1023;
            correction = (exponent > 0 ? 1 - (shifted - x) : x - (shifted - 1)) / shifted;
            ulong mantissa = bits & 0xFFFFFFFFFFFFFUL;
            bool halve = (mantissa >> 32) >= 0x6A09E;
            if (halve) exponent++;
            f = BitConverter.UInt64BitsToDouble(mantissa | (halve ? 0x3FE0000000000000UL : 0x3FF0000000000000UL)) - 1;
        }
        double s = f / (2 + f), z = s * s;
        double z2 = z * z, z4 = z2 * z2, z6 = z4 * z2;
        double second = Math.FusedMultiplyAdd(z, 2.857142874366239149e-01, 3.999999999940941908e-01);
        double fourth = Math.FusedMultiplyAdd(z, 1.818357216161805012e-01, 2.222219843214978396e-01);
        double sixth = Math.FusedMultiplyAdd(z, 1.479819860511658591e-01, 1.531383769920937332e-01);
        double r = Math.FusedMultiplyAdd(z, 6.666666666666735130e-01, z2 * second);
        r = Math.FusedMultiplyAdd(z4, fourth, r);
        r = Math.FusedMultiplyAdd(z6, sixth, r);
        double halfSquare = 0.5 * f * f;
        double rest = halfSquare - (s * (halfSquare + r) + (exponent * ln2Low + correction));
        return exponent * ln2High - (rest - f);
    }
}
