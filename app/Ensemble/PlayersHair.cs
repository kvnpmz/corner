using static System.Math;
using static Gia.Batch;

namespace Gia;

public static partial class Players
{
    public sealed record HairGrid(Vec[] Points, Vec[] Normals, UV[] UV, int Width);

    static readonly double[] Fringe = Arc();

    static double[] Arc()
    {
        double[] half =
        [
            .. Enumerable.Range(0, 11).Select(i => At(i, 11, 0, .69)), .76, .812, .92, 1.01, 1.135, 1.22, 1.3,
            1.48, 1.63, 1.75, 1.92, 2.07, 2.18, 2.34, 2.5, 2.63, 2.76, 2.89, 3.02, PI
        ];
        return [.. half.Skip(1).Reverse().Select(x => -x), .. half];
    }

    internal static double Interpolate(double x, ReadOnlySpan<double> axis, ReadOnlySpan<double> values = default)
    {
        int k = 0;
        while (k < axis.Length && axis[k] < x) k++;
        if (k == 0 || k == axis.Length || axis[k] == x)
        {
            int i = Min(k, axis.Length - 1);
            return values.IsEmpty ? i : values[i];
        }
        double f = (x - axis[k-1]) / (axis[k] - axis[k-1]);
        return values.IsEmpty ? k-1 + f : values[k-1] + f * (values[k] - values[k-1]);
    }

    readonly record struct Plane(int A, int B, int C, Vec Normal, double Offset);

    static Plane[] Hull(Vec[] p)
    {
        var indices = Enumerable.Range(0, p.Length).ToArray();
        int a = indices.MinBy(i => p[i].X);
        int b = indices.MaxBy(i => (p[i] - p[a]).LengthSquared);
        var axis = p[b] - p[a];
        int c = indices.MaxBy(i => axis.Cross(p[i] - p[a]).LengthSquared);
        var normal = axis.Cross(p[c] - p[a]);
        int d = indices.MaxBy(i => Abs(normal.Dot(p[i] - p[a])));
        var center = (p[a] + p[b] + p[c] + p[d]) * .25;
        List<Plane> hull = [];
        void Add(int i, int j, int k)
        {
            var n = (p[j] - p[i]).Cross(p[k] - p[i]);
            if (n.LengthSquared < 1e-40) return;
            n /= n.Length;
            if (n.Dot(center - p[i]) > 0) n = -n;
            hull.Add(new(i, j, k, n, -n.Dot(p[i])));
        }
        Add(a, b, c);
        Add(a, b, d);
        Add(a, c, d);
        Add(b, c, d);
        HashSet<(int, int)> horizon = [];
        void Edge(int i, int j)
        {
            if (i > j) (i, j) = (j, i);
            if (!horizon.Add((i, j))) horizon.Remove((i, j));
        }
        foreach (int i in indices)
        {
            horizon.Clear();
            for (int j = hull.Count-1; j >= 0; j--)
            {
                var side = hull[j];
                if (side.Normal.Dot(p[i]) + side.Offset <= 1e-13) continue;
                Edge(side.A, side.B);
                Edge(side.A, side.C);
                Edge(side.B, side.C);
                hull[j] = hull[^1];
                hull.RemoveAt(hull.Count-1);
            }
            foreach (var (u, v) in horizon) Add(u, v, i);
        }
        return hull.ToArray();
    }

    static Vec Narrow(Vec p)
    {
        float x = (float)p.X, y = (float)p.Y, z = (float)p.Z;
        static float Fade(float v)
        {
            v = Clamp(v, 0, 1);
            return v * v * (3 - 2 * v);
        }
        float high = Fade((y - .847f) / .031f);
        x -= (x - .005f) * (.054f * high + .066f * Fade((y - .803f) / .064f));
        float u = (x - .005f) / .083f;
        z -= .006f * MathF.Exp(-u * u) * high * Fade((z - .042f) / .068f);
        y -= .006f * high + .008f * Fade((y - .875f) / .05f);
        return new(x, y, z);
    }

    static double Hem(double u, bool brush, bool d)
    {
        if (brush)
            return Interpolate(u,
                [0, .36, .58, .69, .76, .812, .92, 1.01, 1.135, 1.22, 1.3, 1.48, 1.75, 1.92, 2.18, 2.5, PI],
                [.872, .873, .874, .875, .87, .849, .846, .834, .804, .803, .812, .821, .815, .791, .762, .741, .73]);
        if (d)
            return Interpolate(u, [0, .4, .68, .87, 1, 1.25, 1.7, 2.15, PI],
                [.875, .884, .864, .84, .79, .758, .73, .731, .733]);
        return Interpolate(u, [0, .28, .55, .76, .95, 1.02, 1.17, 1.26, 1.39, 1.7, 2, 2.45, PI],
            [.871, .875, .87, .859, .85, .815, .786, .795, .821, .825, .79, .749, .73]);
    }

    /// Fit the hair by intersecting a fan of rays with the convex hull of the skull.
    public static HairGrid Hair(string key, Vec[] points, bool oldCast = false)
    {
        bool brush = key == "M" && !oldCast, d = key == "D";
        Vec center = brush ? (.009, .817, .037) : (.01, .822, d ? .075 : .033);
        var top = brush
            ? points.Where(p => p.Y > .72f && Abs((float)p.X - .009f) < .085f && p.Z < .144f).Select(Narrow)
            : points.Where(p => p.Y > .709f && p.Z < (d ? .178f : .143f) && Abs((float)p.X - .009f) < (d ? .099f : .085f));
        var hull = Hull(top.ToArray());
        var planes = hull.Select(p => (p.Normal, Reach: -(p.Offset + p.Normal.Dot(center)))).ToArray();
        double Distance(Vec ray)
        {
            double best = double.PositiveInfinity;
            foreach (var (n, reach) in planes) best = Min(best, reach / Max(.00001, ray.Dot(n)));
            return best;
        }
        int width = brush ? Fringe.Length : 37;
        int height = brush ? 10 : 11;
        var q = new Vec[width * (height+1)];
        var uv = new UV[q.Length];
        for (int j = 0; j < width; j++)
        {
            double a = brush ? Fringe[j] : At(j, width, -PI, PI);
            double hem = Hem(Abs(a), brush, d);
            Vec Ray(double t) => new(Sin(t) * Sin(a), Cos(t), Sin(t) * Cos(a));
            double theta = Acos(Clamp((hem - center.Y) / .226 + .5, 0, 1) * 2 - 1);
            if (brush)
            {
                theta = PI / 2;
                for (int it = 0; it < 6; it++) theta = Acos(Clamp((hem - center.Y) / Distance(Ray(theta)), -.97, .98));
            }
            for (int i = 0; i <= height; i++)
            {
                int k = i * width + j;
                double v = At(Min(i, height-1), height, brush ? 0 : .005);
                var ray = Ray(v * theta);
                if (i == height)
                    q[k] = q[k - width] - ray * (brush ? .011 : .018) + Vec.UnitY * (brush ? .0025 : 0);
                else
                {
                    var p = center + ray * Distance(ray);
                    q[k] = brush ? Brush(p, ray, a, v) : Style(p, ray, a, v, key == "G", d);
                }
                if (brush)
                {
                    double radius = v * theta * .189;
                    uv[k] = new(.50 + Sin(a) * radius, .52 + Cos(a) * radius);
                }
                else
                {
                    if (i == height) v = 1.02;
                    double u = .5 + a / (2 * PI) + (key == "G" ? .13 : d ? .04 : -.116) * v * Bell(a / 1.37) + .04 * v * Sin(a + .65);
                    uv[k] = new(u, v * .94);
                }
            }
        }
        var normals = Normals(q, width, true);
        if (brush) Array.Fill(normals, Vec.UnitY, 0, width);
        return new(q, normals, uv, width);
    }

    static Vec Brush(Vec p, Vec ray, double a, double v)
    {
        double top = Smooth((p.Y - .828) / .054);
        double crest = Bell((v - .73) / .32) * Bell((a - .26) / 1.13);
        double wave = .0015 * Sin(17 * a - 5 * v) + .0009 * Sin(28 * a + 8 * v);
        double pad = .0035 + .0038 * top + .0057 * crest + wave * v * (.5 + .5 * top);
        p += ray * pad;
        p += new Vec(.008 * top * (1 - v*v), (1 - v*v*v) * (.004 + .014 * crest) + .000615 * Sin(a * 18 + v * 5) * v,
            .004 * crest * (1 - v*v*v));
        double h = Smooth((v - .84) / .16);
        p -= ray * ((.001 + .006 * crest) * h);
        double fall = h * (.0021 * Sin(9 * a + .7) - .0013 * Bell((a - .38) / .17) + .00086 * Sin(31 * a + 4)
            + .0006 * Sin(57 * a) - .003 * Bell((a + .51) / .14));
        fall -= .003 * top * Bell((a + .61 - .7 * (1 - v)) / .102) * v;
        return p + new Vec(0, fall, -.004 * crest * v);
    }

    static Vec Style(Vec p, Vec ray, double a, double v, bool g, bool d)
    {
        double u = Abs(a), v2 = v*v, v3 = v2*v, v4 = v3*v;
        double wave = Sin(13 * a + 2 * v) + .56 * Sin(24 * a - 3 * v);
        double pad = .008 + .004 * (1 - v) + (d ? .006 : 0) + .0013 * wave * v;
        pad += .004 * Bell((u - 1.64) / .34) * v;
        if (g)
        {
            pad += .009 * Bell((v - .68) / .21) * Bell((a + .42) / .68);
            pad -= .0003 * v * Bell((u - 1.52) / .5);
        }
        var (x, y, z) = p + ray * pad;
        y += (1 - v2) * (g ? .009 : .014) + .012 * Bell((v - .57) / .24) * Bell((a - .28) / 1.1);
        x += (1 - v2) * (g ? -.006 : .013);
        z -= (1 - v) * (1 - v) * .016;
        if (d)
        {
            y -= .018 * Pow(1 - v, 1.3);
            x += .003 * Sin(a) * v;
            y -= .004 * Bell((u - .34) / .28) * v2;
            y -= .007 * Smooth((y - .883) / .067);
            y += .003 * Bell((a + .34) / .42) * v2;
            y -= .006 * Bell((a - .54) / .29) * v3;
            z -= .006 * Bell(a / .78) * v4;
            y += .0045 * Bell((a + .18) / .14) * v4;
        }
        else
        {
            y -= (g ? .007 : .004) * (1 - v);
            y += .007 * Bell((v - .75) / .17) * Bell((a + .31) / .97);
            if (g)
            {
                y -= .006 * Bell((a - .44) / .52) * Bell((v - .88) / .2);
                x -= .001 * Bell((v - .48) / .42);
            }
            x += (g ? -.004 : .004) * Bell((v - .56) / .21) * Bell((a + .16) / 1.04);
            y += (g ? -.005 : -.004) * Bell((v - .2) / .32);
            y -= .004 * Bell((a - (g ? .58 : -.59)) / .166) * Bell((v - .69) / .36);
            z += .0023 * Sin(20 * a + v * 4) * Bell(a / .98) * v;
            y += .002 * Cos(21 * a + 3 * v) * Bell(a / .92) * v;
            y -= .007 * Bell((u - 1.13) / .1) * v4;
            y -= (g ? .012 : .014) * Smooth((y - .872) / .06);
            x = .009 + (x - .009) * (1 - .058 * Smooth((y - .798) / .073));
            z -= .006 * Bell(a / .84) * Bell((v - .62) / .36);
            y += .0045 * Bell(a / .68) * v4 + .002 * Sin(18 * a + v * 3) * v3;
            y += .008 * Bell((u - 1.12) / .28) * v3;
        }
        return new(x, y, z);
    }
}
