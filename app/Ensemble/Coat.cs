using static Gia.Figure;
using static Gia.FigurePattern;
using static Gia.Model;
using static Gia.Bones;
using static System.Math;

namespace Gia;

sealed partial class Coat
{
    readonly record struct Point(Vec Position, Vec Print)
    {
        public static Point operator +(Point a, Point b) => new(a.Position + b.Position, a.Print + b.Print);
        public static Point operator -(Point a, Point b) => new(a.Position - b.Position, a.Print - b.Print);
        public static Point operator *(Point a, double b) => new(a.Position * b, a.Print * b);
        public static Point operator /(Point a, double b) => new(a.Position / b, a.Print / b);
        public static Point Blend(Point a, Point b, double amount) => a * (1 - amount) + b * amount;
    }

    readonly record struct Edge(int A, int B);
    readonly record struct Sleeve(int Sign, int[] Opening, int[][] Rings);
    readonly record struct Hem(int[] Ring, double Weight, double[] Lift);
    readonly string texture;
    readonly int tag;
    readonly int[] ids, chartIds;
    readonly Face[] triangles;
    readonly List<int[]> shoulders = [];
    readonly List<Sleeve> sleeves = [];
    readonly List<Hem> hem = [];
    readonly Vec[] seam = new Vec[30], rest = new Vec[30];
    readonly Point[] geometry;
    readonly Vec[] weave;
    readonly Quad[] faces;
    readonly int[] degree, count, inv;
    readonly bool[] open;
    readonly Edge[] edges;
    Vec[]? chart;

    static double Lamp(int row, int j, int side, double turn)
    {
        ReadOnlySpan<double> dark = [.25,.186,.072,.016,0], lit = [.174,.142,.062,.018,0], warm = [.04,.10,.14,.095,.018];
        int u = j * side;
        double away = dark[row] * Gauss((u - 5.8 + row * .53) / 3.5);
        double front = lit[row] * Gauss((u - 2.6 + row * .28) / 4.7);
        double amber = warm[row] * Gauss((u + 8.7) / 2.92);
        return 1 - Mix(away, front, turn) + amber;
    }

    public Coat(Npz pattern, FigureDesign design, double turn, bool rail, double seated)
    {
        tag = design.Coat;
        texture = design.CoatMap;
        ids = pattern["ids"].Integers();
        triangles = pattern["faces"].Faces();
        chartIds = pattern["weave"].Integers();
        List<Point> points = [];
        List<Vec> cloth = [];
        List<Quad> quads = [];
        int Add(Vec pos, double u, double v, double a, double b, double tint, double blend)
        {
            points.Add(new(pos, new(u, v, tag + .4 * blend)));
            cloth.Add(new(a, b, tint));
            return points.Count - 1;
        }
        void Link(int[] upper, int[] lower, bool flip = false)
        {
            for (int i = 0; i < upper.Length; i++)
            {
                int j = (i + 1) % upper.Length;
                quads.Add(flip ? new(upper[i], upper[j], lower[j], lower[i]) : new(lower[i], lower[j], upper[j], upper[i]));
            }
        }

        ReadOnlySpan<double> peak = [0,7,6,2,0], lift = [0,9,19,19,7], pull = [0,1,7,6,3], cut = [0,0,0,3,6];
        ReadOnlySpan<double> bulge = [0,3,5,7,4], dip = [0,0,1,6,7], lip = [0,0,2,7,11], raised = [0,0,0,2,6];
        ReadOnlySpan<double> along = [1.40,1.22,1.05,.89,.752], start = [5,5,5.35,5.55,5.4], width = [4,4,3.1,2.45,1.85];
        ReadOnlySpan<double> tone = [.78,1.015,1.059,1.02,.986], band = [.07,.054,.019,.124,.449], rim = [0,0,0,.032,.084];
        int[] last = [];
        var collar = Neckband(4);
        for (int row = 0; row < 5; row++)
        {
            var ring = new int[N];
            for (int i = 0; i < N; i++)
            {
                int j = Min(i, N - i), side = i < N / 2 ? 1 : -1;
                var p = collar[i];
                if (row != 0)
                {
                    var (x, y, z) = Landmarks[row - 1][j];
                    x *= side;
                    x -= 6 * (1 - row / 4.0);
                    y += 1.6 * Sin(4 * i * 2 * PI / N + .5 * row) + .9 * Sin(9 * i * 2 * PI / N);
                    z += peak[row] * Gauss((j - 4.3) / 1.45);
                    z += 2.2 * Cos(5 * i * 2 * PI / N + .8 * row);
                    y += lift[row] * (.25 + .75 * Ease((j - 2.0) / 6));
                    x -= side * Ease((j - 4) / 5.0) * pull[row];
                    x -= cut[row] * side * Gauss((j - 10.0) / 2.6);
                    z += bulge[row] * Gauss((j - 8.0) / 2);
                    z -= dip[row] * Gauss(j - 6.1);
                    z += lip[row] * Gauss((j - 7.32) / 1.41);
                    y += raised[row] * Gauss((j - 7.5) / 1.37);
                    p = new(x, y, z);
                }
                double u = .5 + side * Front[row][Min(j, 11)], v = Height[row][Min(j, 11)];
                double a = .5 - side * (j - 7) * .1, b = along[row] - .012 * (j - 7);
                double blend = Ease((j - start[row]) / width[row]);
                double tint = tone[row] * (1 - .07 * Pow(Abs(Sn[i]), 3));
                tint -= band[row] * Gauss((j - 6) / .87);
                tint += rim[row] * Gauss((j - 7.58) / 1.16);
                tint -= .155 * Ease((row - 2) / 2.0) * Gauss((j - 14.0) / 1.8);
                tint -= .104 * Gauss(j / 4.0) * (1 - row * .25);
                tint *= Lamp(row, j, side, turn);
                ring[i] = Add(p, u, v, a, b, tint, blend);
            }
            if (row != 0)
            {
                shoulders.Add(ring);
                Link(last, ring);
            }
            last = ring;
            if (row != 0) continue;
            foreach (var (w, h, shift, value) in new[] { (3,6.0,.003,.95), (10,8.5,.019,1.14) })
            {
                var fold = new int[N];
                for (int i = 0; i < N; i++)
                {
                    int j = Min(i, N - i), side = i < N / 2 ? 1 : -1;
                    double lapel = Ease((j - 1.85) / 3) * (1 - .45 * Ease((j - 10.0) / 8));
                    var (pos, print) = points[ring[i]];
                    var (a, b, tint) = cloth[ring[i]];
                    Vec q = pos + new Vec(Sn[i] * w, lapel * h, Cs[i] * w) * lapel;
                    q += (w > 4 ? .15 : .08) * (1 - lapel) * (Landmarks[0][j] * new Vec(side, 1, 1) - pos);
                    fold[i] = Add(q, print.X + shift * side * lapel, print.Y - shift * .25, a, b - .003 * w, tint * value,
                        Ease((j - start[0]) / width[0]));
                }
                Link(last, fold);
                last = fold;
            }
        }

        Dictionary<int, int> inner = [];
        for (int s = -1; s <= 1; s += 2)
        {
            inner[s] = Add(O, .5 + s * .483, .42, .5 + s * .2, .752, .45, 1);
            var opening = new int[10];
            for (int i = 0; i < 9; i++) opening[i] = last[(N + s * (6 + i)) % N];
            opening[9] = inner[s];
            var loop = opening;
            var rings = new int[Sections.Length][];
            for (int row = 0; row < rings.Length; row++)
            {
                var ring = rings[row] = new int[10];
                double v = row == 0 ? .691 : Sections[row].V;
                for (int i = 0; i < 10; i++) ring[i] = Add(O, .5, 0, .5 - s * (i - 1) * .1, v, 0, 1);
                Link(loop, ring, s < 0);
                loop = ring;
            }
            sleeves.Add(new(s, opening, rings));
        }

        int[] waist = [.. last[..7], inner[1], .. last[14..29], inner[-1], .. last[36..]];
        ReadOnlySpan<int> angles = [0,8,16,24,33,43,55,71,92,111,124,137,148,159,170,180];
        ReadOnlySpan<(int Y,int W,int D,int Z,double V,double Tint)> rows =
            [(-137,180,140,-12,.301,.79), (-186,194,138,-33,.16,.61), (-245,196,135,-61,.04,.55), (-460,180,132,-190,.01,.43)];
        foreach (var (y, w, d, z, level, tint) in rows)
        {
            var ring = new int[waist.Length];
            var rises = new double[waist.Length];
            double weight = Ease((-y - 91) / 369.0);
            for (int i = 0; i < waist.Length; i++)
            {
                int j = Min(i, waist.Length - i), side = i < waist.Length / 2 ? 1 : -1;
                double angle = Rad(angles[j]), sn = Sin(angle), cs = Cos(angle);
                Vec p = new(w * side * sn, y + Sin(5 * angle) * 2, z + d * cs);
                double v = level, shade = tint;
                if (!rail)
                {
                    double front = Ease((cs + .48) / 1.21);
                    seam[i] = new(.199 * side * sn, .007 + front * (.026 + .113 * seated) + .004 * Cos(5 * angle), .059 + .145 * cs);
                    rest[i] = new(180 * side * sn, -460 + Sin(5 * angle) * 2, 132 * cs);
                    p = p with { Z = p.Z - z };
                    rises[i] = 14 * seated * weight * (1 - weight) * Sin(9 * angle);
                    shade += .49 * weight;
                    if (y == -460) v = -.64;
                }
                double u = .5 + side * Min(.488, .56 * Sin(Min(angle, PI / 2)));
                shade *= 1 - .32 * Pow(sn, 4);
                ring[i] = Add(p, u, v, .5 - side * (j - 7) * .1, v, shade, Ease((j - 5.5) / 2));
            }
            Link(waist, ring);
            if (!rail) hem.Add(new(ring, weight, rises));
            waist = ring;
        }
        geometry = points.ToArray();
        weave = cloth.ToArray();
        faces = quads.ToArray();
        (edges, inv, count, degree, open) = Adjacency(faces, geometry.Length);
    }

    static (Edge[] Edges, int[] Inv, int[] Count, int[] Degree, bool[] Open) Adjacency(Quad[] faces, int n)
    {
        var pairs = new Edge[faces.Length * 4];
        var degrees = new int[n];
        int k = 0;
        foreach (var face in faces)
            for (int j = 0; j < 4; j++)
            {
                int a = face[j], b = face[(j + 1) % 4];
                degrees[a]++;
                pairs[k++] = new(Min(a, b), Max(a, b));
            }
        var edges = pairs.Distinct().OrderBy(e => e.A).ThenBy(e => e.B).ToArray();
        var indices = new Dictionary<Edge, int>(edges.Length);
        for (int i = 0; i < edges.Length; i++) indices[edges[i]] = i;
        var inv = new int[pairs.Length];
        var count = new int[edges.Length];
        for (int i = 0; i < pairs.Length; i++) count[inv[i] = indices[pairs[i]]]++;
        var open = new bool[n];
        for (int i = 0; i < count.Length; i++)
            if (count[i] == 1) open[edges[i].A] = open[edges[i].B] = true;
        return (edges, inv, count, degrees, open);
    }

    /// Subdivide the cloth with fixed edges on the open boundary, using the original sorted edge order.
    Point[] Shape(Point[] p)
    {
        var values = new Point[p.Length + edges.Length + faces.Length];
        var mid = new Point[edges.Length];
        var amount = new double[p.Length];
        for (int i = 0; i < p.Length; i++) amount[i] = Ease((p[i].Position.Y + 169) / 114);
        for (int j = 0; j < edges.Length; j++) mid[j] = (p[edges[j].A] + p[edges[j].B]) * .5;
        int k = 0;
        for (int i = 0; i < faces.Length; i++)
        {
            var f = faces[i];
            var center = (p[f.A] + p[f.B] + p[f.C] + p[f.D]) / 4;
            values[p.Length + edges.Length + i] = center;
            for (int j = 0; j < 4; j++)
            {
                int e = inv[k++];
                values[p.Length + e] += center;
                values[f[j]] += center + mid[e] * 2;
            }
        }
        for (int i = 0; i < p.Length; i++)
        {
            var rounded = open[i] ? p[i] : p[i] + (values[i] / degree[i] - p[i] * 3) / degree[i];
            values[i] = Point.Blend(p[i], rounded, amount[i]);
        }
        for (int i = 0; i < edges.Length; i++)
        {
            var (a, b) = edges[i];
            var edge = count[i] == 1 ? mid[i] : Point.Blend(mid[i], values[p.Length + i] / count[i], .5);
            values[p.Length + i] = Point.Blend(mid[i], edge, (amount[a] + amount[b]) * .5);
        }
        var result = new Point[ids.Length];
        for (int i = 0; i < ids.Length; i++) result[i] = values[ids[i]];
        return result;
    }

    Vec[] Chart(Vec[] cloth)
    {
        int half = faces.Length * 12, k = 0;
        var corners = new Vec[half * 2];
        Span<Vec> q = stackalloc Vec[4];
        foreach (var face in faces)
        {
            double u = cloth[face.A].X;
            Vec center = default;
            for (int j = 0; j < 4; j++)
            {
                var c = cloth[face[j]];
                center += q[j] = c with { X = c.X - Round(c.X - u) };
            }
            center *= .25;
            for (int j = 0; j < 4; j++)
            {
                corners[k] = corners[half + k] = q[j];
                corners[k + 1] = (q[j] + q[(j + 1) % 4]) * .5;
                corners[k + 2] = corners[half + k + 1] = center;
                corners[half + k + 2] = (q[(j + 3) % 4] + q[j]) * .5;
                k += 3;
            }
        }
        return Array.ConvertAll(chartIds, i => corners[i]);
    }
}
