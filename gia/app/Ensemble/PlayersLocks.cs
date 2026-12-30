using static System.Math;
using static Gia.Batch;

namespace Gia;

public static partial class Players
{
    public sealed partial class Actor
    {
        void Locks(Batch b, Func<Vec, Vec> world, Mat r, double sway)
        {
            var (q, n, uv, width) = hair;
            var roots = Enumerable.Repeat(Vec.One, q.Length).ToArray();
            if (Key == "M")
            {
                double[] color = [.98, .93, .88, .69];
                for (int i = 0; i < width*4; i++)
                {
                    int k = q.Length - width*4 + i;
                    roots[k] *= color[i / width];
                    if (i / width == 2)
                    {
                        double edge = .04 + .16 * (.5 + .5 * Sin((i % width) * 8.54));
                        roots[k] *= 1 + edge * new Vec(1.6, 1.32, 1.26);
                    }
                }
            }
            b.Grid(q.Select(world).ToArray(), width, roots, Role + "hair", 3, n.Select(r.TransformRow).ToArray(), uv);
            if (Key != "D")
                for (int i = 0; i < 8; i++) FringeLock(b, world, r, i);
            else if ("DSVI".Contains(Role, StringComparison.Ordinal)) LongHair(b, world, sway);
        }

        void FringeLock(Batch b, Func<Vec, Vec> world, Mat r, int lockIndex)
        {
            bool marv = Key == "M";
            var (q, n, uv, width) = hair;
            int h = marv ? 6 : 9, w = marv ? 5 : 4;
            var points = new Vec[h*w];
            var normals = new Vec[h*w];
            var maps = new UV[h*w];
            ReadOnlySpan<double> starts = [-.72, -.55, -.41, -.24, -.07, .18, .38, .58];
            for (int row = 0; row < h; row++)
            {
                double v = At(row, h);
                double bend = Sin(v * PI);
                for (int col = 0; col < w; col++)
                {
                    int k = row * w + col;
                    double u = At(col, w, -1, 1);
                    double i = (.31 + .657 * v) * 10;
                    double j = 18 + (lockIndex - 3.5) * 1.19 + u * .77 - 2.13 * (1 - v);
                    if (marv)
                    {
                        i = (q.Length / width - 2) * (.12 + .875 * v);
                        double angle = starts[lockIndex] + .74 * (1 - v) + .18 * bend + u * (.13 + .082 * bend);
                        j = Interpolate(angle, Fringe);
                    }
                    int lo = (int)i * width + (int)j, hi = lo + width;
                    double a = i - (int)i, d = j - (int)j;
                    Vec Sample(Vec[] g) => (1 - a) * (g[lo] * (1 - d) + g[lo+1] * d) + a * (g[hi] * (1 - d) + g[hi+1] * d);
                    points[k] = Sample(q);
                    normals[k] = Unit(Sample(n));
                    maps[k] = (1 - a) * (uv[lo] * (1 - d) + uv[lo+1] * d) + a * (uv[hi] * (1 - d) + uv[hi+1] * d);
                }
            }
            var strand = new Vec[h*w];
            for (int k = 0; k < strand.Length; k++)
            {
                double v = At(k / w, h), u = At(k % w, w, -1, 1);
                double bend = Sin(v * PI);
                double off = (.0065 * (1 - u*u) + .002 * Sin(lockIndex * 4)) * bend - .0025;
                if (marv)
                {
                    off = (.0072 + .0015 * Sin(lockIndex * 7)) * (1 - u*u) * Pow(bend, .65) - .00135;
                    Vec gradient = k % w == 0 ? points[k+1] - points[k] :
                        k % w == w - 1 ? points[k] - points[k-1] : (points[k+1] - points[k-1]) * .5;
                    normals[k] = Unit(normals[k] + .42 * u * Unit(gradient));
                }
                strand[k] = world(points[k] + normals[k] * off);
                normals[k] = r.TransformRow(normals[k]);
            }
            b.Grid(strand, w, .949 + .052 * (lockIndex % 4), Role + "hair", 3, normals, maps);
        }

        void LongHair(Batch b, Func<Vec, Vec> world, double sway)
        {
            var hairline = new Vec[10 * 31];
            for (int k = 0; k < hairline.Length; k++)
            {
                double v = At(k / 31, 10), a = At(k % 31, 31, .87, 2*PI - .87);
                double u = Sin(a), cz = Cos(a);
                double x = .011 + (.107 + .024 * v + .007 * Sin(8*v + 3*a) + .004 * Cos(15*a + v*5)) * u;
                double y = .864 - v * (.36 + .04 * cz + .011 * Cos(a*9));
                double z = .066 + .13 * cz - .03 * v + .004 * Cos(a*11 - v*5) + v*v * Max(0, cz) * .188;
                x -= .031 * u * Bell(v / .14);
                z -= .011 * cz * Bell((v - .24) / .20);
                z -= .064 * cz * Bell(v / .14);
                y += .015 * Bell(v / .17);
                hairline[k] = world((x, y, z)) + Vec.UnitX * (v*v*sway);
            }
            b.Grid(hairline, 31, .95, Role + "hair", 3, flip: true);
            foreach (int sign in new[] { -1, 1 })
            {
                var q = new Vec[12 * 5];
                var uv = new UV[q.Length];
                for (int k = 0; k < q.Length; k++)
                {
                    double v = At(k / 5, 12), u = At(k % 5, 5, -1, 1);
                    double x = .011 + sign * (.036 + .052 * Sin(Min(1, v * 3.8) * 1.55) + .004 * Sin(v * 10) + .019 * v + u * .021 * (1 - v*v*v*v));
                    double y = .912 - v * (.37 + .012 * sign) + .014 * u;
                    double z = .121 + .016 * Cos(v * 6 + sign) - .036 * v + .008 * (1 - u*u) - .015 * u + .061 * v*v;
                    q[k] = world((x, y, z)) + Vec.UnitX * (sway*v*v);
                    uv[k] = new(.25 + .063 * u, v);
                }
                b.Grid(q, 5, (1.25, 1.16, 1.11), Role + "hair", 3, uv: uv, flip: sign == 1);
                var ear = world((.012 + .086 * sign, .767, .076));
                b.Tube([ear, ear + new Vec(0, -.028, 0)], .0016, (1, .74, .3), m: 7, res: 6);
                b.Ball(ear + new Vec(0, -.029, 0), .005, (1, .83, .51), m: 7, res: 8);
            }
        }
    }
}
