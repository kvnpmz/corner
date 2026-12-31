using static Gia.Dye;
using static Gia.Bones;
using static Gia.Model;
using static System.Math;

namespace Gia;

/// Repaint the shared portrait and head chart for Gus, Claire and Nell.
public static class Gus
{
    static readonly Vec Brow = new(.145, .118, .100);
    static Lazy<PaintMap> PortraitBase = new(Repaint);
    static Lazy<PaintMap> LocksBase = new(Blond);
    static Lazy<HeadLayers> Head = new(HeadBase);
    sealed record HeadLayers(Vec[] Base, Vec[] Flat, double[] Soft, double[] Mark);

    internal static void Refresh()
    {
        PortraitBase = new(Repaint);
        LocksBase = new(Blond);
        Head = new(HeadBase);
    }

    static double Sq(double x) => x * x;
    static double Step(double a, double b, double x)
    {
        double t = Sat((x - a) / (b - a));
        return t * t * (3 - 2 * t);
    }

    static PaintMap Repaint()
    {
        const int n = 627, count = n * n;
        var source = Colours(Maps.Read("oil").Crop(0,0,n,n));
        double[] lum = new double[count], lips = new double[count], beard = new double[count], brow = new double[count];
        double[] gone = new double[count], skin = new double[count];
        for (int i = 0; i < count; i++)
        {
            int y = i / n, dx = i % n - 327, r = Abs(dx);
            double light = lum[i] = source[i].Dot(Luma);
            bool lip = Sq(dx / 78.0) + Sq((y - 419) / 24.0) < 1;
            bool stubble = y > 348 || y > 236 && r > 177 - (y - 236) * .86;
            bool darkHair = light < .36 && y < 182 || light < .34 && y < 345 && r > 150;
            bool brows = y is > 182 and < 213 && r is > 20 and < 168 && light < .37;
            bool eyes = Abs(y - 232) < 26 && Abs(r - 88) < 52;
            bool remove = stubble && !lip || darkHair || brows;
            lips[i] = lip ? 1 : 0;
            beard[i] = stubble && !lip ? 1 : 0;
            brow[i] = brows ? 1 : 0;
            gone[i] = remove ? 1 : 0;
            skin[i] = !remove && !lip && !eyes && light > .44 && y is > 96 and < 348 && r < 150 ? 1 : 0;
        }
        var flat = Fill(source, skin, n, 34);
        var softLight = Gaussian(lum, n, 4);
        var soft = Gaussian(gone, n, 4);
        var dark = Gaussian(beard, n, 2);
        var edges = Gaussian(lips, n, 3);
        var shade = Gaussian(lips, n, 6);
        var mark = Gaussian(brow, n, 2.5);
        var tint = Brow / new Vec(1.045,1.176,1.16);
        for (int i = 0; i < count; i++)
        {
            int x = i % n, y = i / n, dx = x - 327;
            int tx = x % 260, ty = y % 108;
            int sample = (116 + Min(ty, 107 - ty)) * n + 262 + Min(tx, 259 - tx);
            double marks = Clamp(lum[sample] / softLight[sample], .9, 1.1);
            double form = 1 - .09 * Exp(-Sq((y - 372) / 14.0) - Sq(dx / 62.0));
            form *= 1 - .17 * Exp(-Sq((y - 456) / 11.0) - Sq(dx / 50.0));
            form *= 1 + .07 * Exp(-Sq((y - 498) / 26.0) - Sq(dx / 44.0));
            double half = 172 * Sqrt(Clamp(1 - Sq((y - 300) / 290.0), .05, 1));
            form *= 1 - .24 * Step(.5, 1.02, Abs(dx) / half) * Step(250, 400, y);
            form *= 1 - .10 * Step(505, 560, y);
            form *= 1 + .05 * Exp(-Sq((y - 335) / 60.0) - Sq((Abs(dx) - 105) / 45.0));
            double crease = Gauss((Abs(dx) - (52 + (y - 350) * .42)) / 7) * Step(345, 365, y) * (1 - Step(415, 440, y));
            form *= 1 - .09 * crease;
            Vec fresh = flat[i] * (1 + .9 * (marks - 1)) * form;
            Vec colour = Mix(source[i], fresh, Max(Sat(soft[i] * 1.7), dark[i]));
            colour *= 1 - .12 * (1 - Sat(edges[i] * 2 - 1)) * shade[i];
            double weight = .9 * Sat(mark[i] * 1.5);
            source[i] = colour * (1 - weight) + weight * tint * (.6 + .4 * marks);
        }
        return Art.Size(Image(source, n), 122);
    }

    public static PaintMap Portrait(Painter paint, double amplitude = 1.088) =>
        PortraitBase.Value * (1 + amplitude * (paint.Wash(122, l: .047) + -1));

    public static Vec[] Chart(int n)
    {
        var head = new Npz(Path.Combine(Bones.Cast, FigureDesign.MarvHead));
        var rest = Array.ConvertAll(head["base"].Vectors(), point => point * 1000);
        var faces = head["faces"].Faces();
        var uv = head["uv"].UVs();
        var pos = new Vec[n * n];
        Array.Fill(pos, new Vec(double.NaN));
        for (int j = 0; j < faces.Length; j++)
        {
            var f = faces[j];
            UV o = uv[3 * j] * n, p = uv[3 * j + 1] * n, q = uv[3 * j + 2] * n;
            int left = Max(0,(int)Floor(Min(o.U,Min(p.U,q.U)))), right = Min(n - 1,(int)Ceiling(Max(o.U,Max(p.U,q.U))));
            int top = Max(0,(int)Floor(Min(o.V,Min(p.V,q.V)))), bottom = Min(n - 1,(int)Ceiling(Max(o.V,Max(p.V,q.V))));
            UV e1 = p - o, e2 = q - o;
            double det = e1.U * e2.V - e1.V * e2.U;
            if (Abs(det) < 1e-9) continue;
            Vec start = rest[f.A], d1 = rest[f.B] - start, d2 = rest[f.C] - start;
            for (int y = top; y <= bottom; y++)
                for (int x = left; x <= right; x++)
                {
                    double dx = x + .5 - o.U, dy = y + .5 - o.V;
                    double a = (dx * e2.V - dy * e2.U) / det;
                    double b = (e1.U * dy - e1.V * dx) / det;
                    if (a >= -.02 && b >= -.02 && a + b <= 1.02) pos[y * n + x] = start + a * d1 + b * d2;
                }
        }
        return pos;
    }

    static HeadLayers HeadBase()
    {
        const int n = 500, count = n * n;
        var source = Colours(Art.Size(Maps.Read("base"), n));
        var pos = Chart(n);
        var on = Array.ConvertAll(pos, v => double.IsFinite(v.X) ? 1.0 : 0);
        var near = Fill(pos, on, n, 2);
        var wide = Gaussian(on, n, 2);
        var lum = new double[count];
        List<double> forehead = [];
        for (int i = 0; i < count; i++)
        {
            if (on[i] == 0) pos[i] = near[i];
            var (x, y, z) = pos[i];
            lum[i] = source[i].Dot(Luma);
            if (on[i] > 0 && z > 40 && y is > 28 and < 58 && Abs(x) < 45) forehead.Add(lum[i]);
        }
        forehead.Sort();
        double cutoff = .72 * Percentile(forehead.ToArray(), 50);
        double[] gone = new double[count], keep = new double[count], brow = new double[count];
        for (int i = 0; i < count; i++)
        {
            var (x, y, z) = pos[i];
            bool dark = wide[i] > .02 && lum[i] < cutoff;
            bool lips = Abs(x) < 28 && y is > -85 and < -57 && z > 76;
            bool jaw = y < -26 && z > -60 && !lips;
            bool temple = Abs(x) > 46 && z < 58 && y is >= -26 and < 84;
            bool brows = y is > 2 and < 29 && Abs(x) < 64 && z > 44;
            gone[i] = dark && (jaw || temple || brows) ? 1 : 0;
            keep[i] = dark ? 0 : on[i];
            brow[i] = dark && brows ? 1 : 0;
        }
        var flat = Fill(source, keep, n, 9);
        var soft = Gaussian(gone, n, 2.4);
        var mark = Gaussian(brow, n, 1);
        for (int i = 0; i < count; i++)
        {
            soft[i] = wide[i] > .02 ? Sat(soft[i] * 1.9) : 0;
            mark[i] = wide[i] > .02 ? Sat(mark[i] * 1.5) : 0;
        }
        return new(source, flat, soft, mark);
    }

    public static PaintMap HeadMap(Rng rng)
    {
        const int n = 500;
        var (source, flat, soft, mark) = Head.Value;
        var grain = Gaussian(rng.StandardNormal(n * n), n, 2.6, 4.1);
        Vec[] result = new Vec[n * n];
        for (int i = 0; i < result.Length; i++)
        {
            Vec skin = Mix(source[i], flat[i] * (1 + .18 * grain[i]), soft[i]);
            result[i] = skin * (1 - .88 * mark[i]) + .88 * mark[i] * Brow / new Vec(1.015,1.006,.98);
        }
        return Gaussian(Image(result, n), 1.35);
    }

    static PaintMap Blond()
    {
        int n = 66;
        var swatch = Colours(Art.Size(Maps.Read("oil").Crop(632,0,617,619), n));
        var lum = Array.ConvertAll(swatch, v => v.Dot(Luma));
        double[] sorted = lum.Order().ToArray();
        double lo = Percentile(sorted, 2), hi = Percentile(sorted, 98);
        var t = Array.ConvertAll(lum, l => Sat((l - lo) / (hi - lo)));
        var strokes = Gaussian(t, n, 1.85, .47, Edge.Wrap);
        var shadow = Col("855a20");
        var light = Col("e5c86d");
        for (int i = 0; i < swatch.Length; i++) swatch[i] = Mix(shadow, light, Pow(strokes[i], .83));
        return Image(swatch, n);
    }

    public static PaintMap Locks(Painter paint) => LocksBase.Value * (1 + .51 * (paint.Wash(66, l: .13) + -1));
}
