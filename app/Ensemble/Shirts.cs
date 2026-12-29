using static Gia.Model;
using static System.Math;

namespace Gia;

public static partial class Shirts
{
    public const int Since = 32;
    public const int Black = -901, White = -902;
    public const string Fabric = "\nvec3 printedShirt() { return seriesShirt(artist==0); }\n";

    static float[] Print(float[] source, Pose p, double width, double offset, int material)
    {
        var front = (float[])source.Clone();
        var r = p.C.T;
        for (int i = 0; i < front.Length; i += Packed.Stride)
        {
            Vec xyz = new(front[i], front[i + 1], front[i + 2]);
            Vec local = r.TransformRow(xyz - p.S);
            front[i + 6] = (float)(local.X / width + .5);
            front[i + 7] = (float)(local.Y / (width / 2) + offset);
            front[i + 8] = front[i + 11] < 17.2f ? (float)(local.Z - .074) : -.08f;
            front[i + 9] = (float)local.Y;
            front[i + 11] = material;
        }
        return front;
    }

    /// Register a two-to-one print on a jacket front, leaving all shared vertices intact.
    public static Dictionary<string, float[]> Printed(string key, Pose p, IReadOnlyDictionary<string, float[]> packed,
        double width = .296, double offset = 1.41)
    {
        if (!double.IsFinite(width) || width <= 0 || !double.IsFinite(offset))
            throw new Failure("Choose a positive shirt width and finite offset.");
        var layers = new Dictionary<string, float[]>(packed);
        if (!layers.TryGetValue(key + "front", out var front)) throw new Failure($"{key}: no jacket front to print");
        layers["jersey" + key] = Print(front, p, width, offset, -23);
        layers.Remove(key + "front");
        return layers;
    }

    public static void Dress(Mesh m, string key, Pose p)
    {
        string name = key + "front";
        int material = key == "M" ? Black : White;
        m.Batches[name] = m.Batches[name].ConvertAll(v => Print(v, p, .296, 1.41, material));
        if (key == "M") Earpiece(m, p);
    }

    public static void Earpiece(Mesh m, Pose p)
    {
        Tux.Earpiece(m, p);
        var head = p.R["head"];
        Vec ear = p.H + head * new Vec(-.09, -.027, -.008);
        Vec clip = p.S + p.C * new Vec(-.124, -.006, -.032);
        var coil = new Vec[66];
        for (int i = 0; i < coil.Length; i++)
        {
            double t = i * (1.0 / 65);
            coil[i] = Mix(ear, clip, t) + head * new Vec(-.006 * Sin(t * 65), 0, .006 * Cos(t * 65));
        }
        m.Tube(coil, .0026, "bca98b", "metal", 5, spec: 44);
        m.Wired = true;
    }
}

public static class Tux
{
    public static readonly Vec Ear = (-.0903, -.015, .001);

    public static void Earpiece(Mesh m, Pose p)
    {
        if (m.Wired) return;
        using var place = m.At(p.H, p.R["head"]);
        m.Ball((-.082,-.02,-.003), (.01,.021,.015), "1b1b2b", "metal", 8, spec: 42);
        m.Ball((-.091,-.019,-.002), (.004,.012,.008), "b8b3a5", "metal", 6, spec: 44);
        m.Ball((-.094,-.016,.002), (.003,.003,.003), "6beeff", "flat", 6, spec: 52);
        m.Tube([(-.082,-.024,-.006), (-.086,-.043,-.021), (-.077,-.054,-.057), (-.049,-.098,-.084), (-.045,-.145,-.097)],
            .0033, "302c35", "metal", 5, spec: 42);
    }
}

public static partial class Formal
{
    public static void Bow(Mesh m, Pose p)
    {
        using var place = m.At(p.S + p.C * new Vec(-.004,.012,.16), p.C * Rz(-8));
        for (int s = -1; s <= 1; s += 2)
        {
            using var turn = m.At((s * .039, 0, -.006), Ry(15 * s));
            m.Ball(O, (.037,.031,.013), "15131d", "cloth", 8, .37, 8);
            for (int k = -1; k <= 1; k += 2)
                m.Tube([(-.028 * s,.003 * k,.01), (.018 * s,k * .016,.011)], .003, "353342", "cloth", 5, .2, 8);
        }
        m.Ball((0,0,.006), (.019,.02,.016), "201c23", "cloth", 8, .4, 8);
    }
}
