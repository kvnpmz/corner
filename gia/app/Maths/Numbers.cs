using System.Runtime.InteropServices;
using System.Security.Cryptography;

namespace Gia;

public static class Numbers
{
    /// Exercise the seven distributions in sequence, including draws after integer half words.
    public static string Check()
    {
        var rng = new Rng(56);
        var data = new double[7 * 128];
        double[] options = [.4, .6, .7];
        for (var i = 0; i < data.Length; i += 7)
        {
            data[i] = rng.Uniform(-.4, 3);
            data[i+1] = rng.Normal(1, .5);
            data[i+2] = rng.StandardNormal();
            data[i+3] = rng.Random();
            data[i+4] = rng.Integers(-73, 17);
            data[i+5] = rng.Choice(options);
            data[i+6] = rng.Beta(.7, 1.22);
        }
        var digest = Convert.ToHexStringLower(SHA256.HashData(MemoryMarshal.AsBytes(data.AsSpan())));
        if (digest != "8776860dab936586f5fc95379dc6f8f5bba862c6290d369ae16dc06eac97fc4d")
            throw new Failure($"NumPy stream mismatch at seed 56 ({digest})");
        var rotated = Model.Ry(90) * Model.Z;
        if ((rotated - Model.X).Length > 1e-12 || Motion.Ease(2.5, 2, 4) != .15625)
            throw new Failure("The rig axes or easing curve changed");
        return $"{data.Length} values match NumPy bit for bit • rotation and easing checked";
    }
}
