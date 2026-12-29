using static Gia.FigurePattern;
using static Gia.Model;
using static System.Math;

namespace Gia;

sealed class HairStyle
{
    readonly string tex;
    readonly Rigid scalp = new();
    readonly Tubes tubes;
    readonly Vec[][] locks;
    readonly double breeze;

    static (int Lift, int Push) Sweep(int row) => row switch
    {
        2 => (5, 6), 3 => (9, 11), 4 => (6, 8), _ => (0, 0)
    };

    internal static (Vec[] Points, double[] Radius) Combed(double phi, double[] radii, double drift = 0, double inset = 5)
    {
        var points = new Vec[5];
        for (int i = 0; i < points.Length; i++)
        {
            var (w, h, d, off) = GusRings[i];
            var (lift, push) = Sweep(i);
            double a = Rad(phi + drift * i), c = Cos(a), front = Max(0, c);
            double x = w * Sin(a) + off, y = h + 9 * c - 6 * Sin(3 * a) + lift * front, z = d * c - 7 + push * front;
            if (i == 0) (x, y, z) = (x * .91, y + 12, z * .91);
            double reach = double.Hypot(x, z);
            double k = i < 4 ? Max(0, 1 - inset / Max(reach, 1)) : 1;
            points[i] = new(x * k, y - (i == 4 ? 2 : 0), z * k);
        }
        return (points, radii);
    }

    internal HairStyle(FigureDesign design, Npz cap)
    {
        tex = design.HairMap;
        bool study = design.Hair == "study", women = design.Hair == "women";
        var line = study ? StudyLine : GusLine;
        (double Width, double Height, double Depth, double Offset)[] rings = women
            ? [(87,50,102,0), (87,72,103,0), (76,97,94,-4), (55,120,73,-9), (32,131,41,-8), (0,136,0,-5)]
            : study ? StudyRings : GusRings;
        double[] shade = study ? [.43,.74,.94,1.22,1.24,1.04,1,1] : [.62,.84,.96,1.06,1.1,1.04,1,1];
        Vec tint = study ? (1.09, 1.09, 1.16) : Vec.One;
        int n = 2 * line.Length - 1;
        var root = new Vec[n];
        var angles = new double[n];
        var p = new Vec[(rings.Length + 2) * n];
        var c = new Vec[p.Length];
        var rng = new Rng(719);
        for (int i = 0; i < n; i++)
        {
            int j = i - line.Length + 1;
            Vec point = line[Abs(j)] * new Vec(j < 0 ? -1 : 1, 1, 1);
            double a = Atan2(point.X, point.Z);
            if (i > 0)
            {
                if (a - angles[i - 1] > PI) a -= 2 * PI;
                if (a - angles[i - 1] < -PI) a += 2 * PI;
            }
            angles[i] = a;
            root[i] = point + Y * (2 * Sin(a * 4 + .3) - 3 * Cos(7 * a) + 2 * Cos(a));
            p[i] = root[i] * new Vec(.93, 1, .918);
            p[n + i] = root[i];
        }
        for (int row = 0; row < rings.Length; row++)
        {
            int start = (row + 2) * n;
            var (w, h, d, off) = rings[row];
            for (int i = 0; i < n; i++)
            {
                double a = angles[i];
                Vec point = new(w * Sin(a) + off, h + 9 * Cos(a) - 6 * Sin(3 * a), d * Cos(a) - 7);
                if (row == 0) point = Mix(root[i], point, .42) * new Vec(1.06, 1, 1.044);
                if (row < 4) point += new Vec(rng.Uniform(-2.3, 2.3), rng.Uniform(-2.3, 2.3), rng.Uniform(-2.3, 2.3));
                else point = point with { Y = h };
                p[start + i] = point;
            }
            p[start + n - 1] = p[start];
        }
        ReadOnlySpan<int> back = [0, 6, 14, 13, 8, 2, 0, 0];
        for (int j = 0; j < p.Length; j++)
        {
            int row = j / n;
            double a = angles[j % n], sn = Sin(a), cs = Cos(a);
            if (design.Hair == "gus")
            {
                var (lift, push) = Sweep(row - 2);
                p[j] += new Vec(0, lift, push) * Max(cs, 0);
            }
            if (design.FitBack) p[j] += new Vec(sn, 0, cs) * (back[row] * Sat(-cs * 2));
            c[j] = tint * (shade[row] * (study ? 1 : 1 - .17 * Pow(sn, 4)));
        }
        var ids = cap["ids"].Integers();
        scalp.Add(Array.ConvertAll(ids, i => p[i] * .001), cap["faces"].Faces(), cap["uv"].UVs(),
            Array.ConvertAll(ids, i => c[i]), tex, .16, 3);
        var source = study ? StudyLocks : women ? GusLocks[5..] : GusLocks;
        locks = new Vec[source.Length][];
        var specs = new (double[] Radius, int Sides, Vec[] Colour)[source.Length];
        breeze = study ? 1 : .4;
        for (int j = 0; j < source.Length; j++)
        {
            var (pts, rs) = source[j];
            var path = locks[j] = new Vec[pts.Length];
            var radius = new double[path.Length];
            var colour = new Vec[path.Length];
            for (int i = 0; i < pts.Length; i++)
            {
                Vec q = pts[i] * .001;
                bool lowered = study && j < 4;
                if (lowered) q = q with { Y = .073 + (q.Y - .073) * .81 + .008 };
                path[i] = q;
                radius[i] = rs[i] * (lowered ? .89 : 1) * .001;
                double t = (double)i / (pts.Length - 1);
                colour[i] = study ? Mix(1.33, .76, t) * new Vec(1, 1.04, 1.12) : new Vec(Mix(1.1, .92, t));
            }
            specs[j] = (radius, j < 5 ? 6 : 5, colour);
        }
        tubes = new(specs);
    }

    public void Draw(Mesh m, double t)
    {
        scalp.Draw(m);
        Vec[][] lines = Array.ConvertAll(locks, row => (Vec[])row.Clone());
        for (int i = 0; i < lines.Length; i++)
            lines[i][^1] += .003 * Sin(t * 4.8 + i) * new Vec(.7, 1, .4) * breeze;
        tubes.Draw(m, lines, tex, .16, 3, (.48, .83));
    }
}
