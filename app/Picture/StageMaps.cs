using static System.Math;

namespace Gia;

/// The first stage uploads ordinary RGBA, in image order.
public static partial class StageMaps
{
    static readonly Lazy<IReadOnlyDictionary<string, RawMap>> builtins = new(Generate);

    public static IReadOnlyDictionary<string, RawMap> Shared => builtins.Value;

    static IReadOnlyDictionary<string, RawMap> Generate()
    {
        Dictionary<string, RawMap> maps = new(StringComparer.Ordinal)
        {
            [""] = new(2, 2, Enumerable.Repeat((byte)255, 16).ToArray(), 4)
        };
        var rng = new Rng(571);
        foreach (string key in new[] { "M", "G", "D" }) maps[key+"hair"] = Hair(key, rng);
        foreach (string name in new[] { "twill", "seat", "tee", "hide", "road" }) maps[name] = Cloth(name, rng);
        foreach (string key in new[] { "M", "G" }) maps[key+"print"] = Print(key);
        return maps;
    }

    internal static byte[] Rgba(RawMap map)
    {
        if (map.Width < 1 || map.Height < 1 || map.Channels is < 1 or > 4 ||
            map.Data.LongLength != (long)map.Width * map.Height * map.Channels)
            throw new InvalidDataException("Invalid early stage texture dimensions.");
        if (map.Channels == 4) return map.Data;
        var result = new byte[checked(map.Width * map.Height * 4)];
        for (int i = 0, j = 0; i < map.Data.Length; i += map.Channels, j += 4)
        {
            result[j] = map.Data[i];
            result[j+1] = map.Channels > 2 ? map.Data[i+1] : map.Data[i];
            result[j+2] = map.Channels > 2 ? map.Data[i+2] : map.Data[i];
            result[j+3] = map.Channels == 2 ? map.Data[i+1] : (byte)255;
        }
        return result;
    }

    const int N = 512;

    static RawMap Hair(string key, Rng rng)
    {
        (int F, double A)[] waves = [(8,.135), (36,.107), (119,.10), (212,.078)];
        var samples = waves.Select(v => rng.StandardNormal(3 * v.F)).ToArray();
        var fine = rng.Normal(0, .043, N*N);
        var noise = rng.StandardNormal(N*N);
        if (key == "M")
        {
            rng.StandardNormal(noise);
            return SableBlur(Sable());
        }
        var color = key == "G" ? new Vec(160,119,73) : new Vec(49,28,27);
        var picture = new byte[N*N*3];
        for (int i = 0; i < N*N; i++)
        {
            double u = (double)(i % N) / N, v = (double)(i / N) / N;
            double x = u + .019 * Sin(v*3.7 + u*5) + .001 * Sin(v*26 + u*46);
            double hair = 0;
            for (int j = 0; j < waves.Length; j++)
            {
                var (frequency, weight) = waves[j];
                double coordinate = x * frequency;
                int lo = (int)Floor(coordinate);
                var values = samples[j];
                int index = lo + frequency;
                hair += weight * (values[index] + (values[index+1] - values[index]) * (coordinate - lo));
            }
            double h = 1 + hair + .135 * Cos(12*v + 4*u) + fine[i];
            h *= 1 - .27 * Exp(-Pow((v - .961) / .079, 2)) - .067 * Cos(v*21 + u*4);
            h += .035 * Sin(2*PI*201 * (u + .002 * Sin(15*v + u*7)));
            double xx = u + .025 * Sin(3.5*v + 4*u) + .015 * Sin(19*u + 6*v);
            h += .053 * Sin(2*PI * (xx*92 + .15 * Cos(v*13 + 84*u))) + .07 * noise[i];
            if (key != "D") h *= 1 - .15 * v*v + .08 * Sin(18*v + xx*26);
            for (int c = 0; c < 3; c++) picture[3*i+c] = (byte)Clamp(h * color[c], 0, 255);
        }
        return new(N, N, picture);
    }

    static RawMap Cloth(string name, Rng rng)
    {
        var noise = rng.StandardNormal(N*N);
        var smooth = name is "hide" or "road" ? Dye.Gaussian(noise, N, name == "hide" ? 1.2 : 3) : [];
        var picture = new byte[noise.Length];
        for (int i = 0; i < picture.Length; i++)
        {
            double u = (double)(i % N) / N, v = (double)(i / N) / N;
            double t = .9 + .05 * noise[i] + .035 * Cos(1150 * (u+v)) + .02 * Cos(1450 * (u-v));
            if (name == "tee") t += .065 * Cos(49*v + Cos(u*14)*4) + .024 * Sin(80*v + u*26) + .026 * Cos(v*105 + u*5);
            if (name == "seat")
            {
                double x = (u * 9) % 1;
                t += .035 * Cos(1507*v) + .03 * Sin(701*u) - .2 * Exp(-Pow((x-.5)/.032, 2)) + .05 * Cos(2*PI*x);
            }
            if (name == "hide") t = .84 + .045 * smooth[i] + .056 * Sin(v*6);
            if (name == "road") t = .74 + .16 * noise[i] + .09 * smooth[i]*9;
            picture[i] = (byte)(Clamp(t, 0, 1) * 255);
        }
        return new(N, N, picture, 1);
    }

    static RawMap Print(string key)
    {
        const int width = 768, height = 384;
        var font = Lettering.Font(118, true);
        int spacing = font.Bounds("A", "la").Bottom + 14;
        double y = 191 - spacing * .5;
        var mask = new byte[width * height];
        foreach (string line in new[] { "NO PLANS", "TODAY" })
        {
            var bounds = font.Bounds(line, "mm");
            font.Draw(mask, width, 384 + bounds.OffsetX, (int)y + bounds.Baseline, line);
            y += spacing;
        }
        var ink = Page.Ink(key == "M" ? "fff4dc" : "2c2230");
        var rgba = new byte[mask.Length * 4];
        for (int i = 0; i < mask.Length; i++)
        {
            if (mask[i] == 0) continue;
            ink.CopyTo(rgba, 4*i);
            rgba[4*i+3] = mask[i];
        }
        return new(width, height, rgba, 4);
    }
}
