using static System.Math;

namespace Gia;

public sealed record BatchPart(float[] Vertices, int[] Indices);

/// Indexed surfaces used by the first stage. Each vertex carries position, normal, UV and colour.
public sealed class Batch
{
    sealed class Group
    {
        public readonly List<float> Vertices = [];
        public readonly List<int> Indices = [];
    }
    readonly Dictionary<(string Texture, int Material), Group> parts = [];
    internal int Revision { get; private set; }

    public Dictionary<(string Texture, int Material), BatchPart> Pack() =>
        parts.ToDictionary(p => p.Key, p => new BatchPart(p.Value.Vertices.ToArray(), p.Value.Indices.ToArray()));

    public void Add(ReadOnlySpan<Vec> p, ReadOnlySpan<Vec> n, ReadOnlySpan<UV> uv, ReadOnlySpan<Face> f,
        Paint? c = null, string t = "", int m = 0)
    {
        if (!parts.TryGetValue((t, m), out var part)) parts[(t, m)] = part = new();
        Paint paint = c ?? Vec.One;
        if (n.Length != p.Length || uv.Length != p.Length || paint.Values is { } palette && palette.Length != 1 && palette.Length != p.Length)
            throw new ArgumentException("The stage needs one normal, UV and colour per point.");
        Revision++;
        int offset = part.Vertices.Count / 11;
        part.Vertices.EnsureCapacity(part.Vertices.Count + 11 * p.Length);
        void Append(Vec a)
        {
            part.Vertices.Add((float)a.X);
            part.Vertices.Add((float)a.Y);
            part.Vertices.Add((float)a.Z);
        }
        for (int i = 0; i < p.Length; i++)
        {
            Append(p[i]);
            Append(n[i]);
            part.Vertices.Add((float)uv[i].U);
            part.Vertices.Add((float)uv[i].V);
            Append(paint.Values is { } values ? values[values.Length == 1 ? 0 : i] : paint.Solid);
        }
        part.Indices.EnsureCapacity(part.Indices.Count + 3 * f.Length);
        foreach (var triangle in f)
            for (int i = 0; i < 3; i++)
            {
                int index = triangle[i];
                if ((uint)index >= (uint)p.Length) throw new ArgumentOutOfRangeException(nameof(f));
                part.Indices.Add(index + offset);
            }
    }

    internal static double At(int i, int count, double a = 0, double b = 1) =>
        i == count - 1 ? b : a + i * ((b - a) / (count - 1));

    internal static Vec Unit(Vec v) => v / (v.Length + 1e-10);
    static Vec Gradient(ReadOnlySpan<Vec> q, int i, int index, int count, int step) =>
        index == 0 ? q[i + step] - q[i] :
        index == count - 1 ? q[i] - q[i - step] :
        (q[i + step] - q[i - step]) * .5;

    internal static Vec[] Normals(Vec[] q, int width, bool flip)
    {
        var n = new Vec[q.Length];
        for (int i = 0; i < n.Length; i++)
        {
            var dx = Gradient(q, i, i % width, width, 1);
            var dy = Gradient(q, i, i / width, q.Length / width, width);
            n[i] = Unit(flip ? dy.Cross(dx) : dx.Cross(dy));
        }
        return n;
    }

    /// Stitch adjacent rows into paired triangles, with optional authored normals and mapping.
    public void Grid(Vec[] q, int width, Paint c, string t = "", int m = 0, Vec[]? n = null, UV[]? uv = null, bool flip = false)
    {
        if (width < 2 || q.Length / width < 2 || q.Length % width != 0) throw new ArgumentException("A surface needs two or more rows and columns.");
        int height = q.Length / width;
        n ??= Normals(q, width, flip);
        if (uv == null)
        {
            uv = new UV[q.Length];
            for (int i = 0; i < q.Length; i++) uv[i] = new(At(i % width, width), At(i / width, height));
        }
        var faces = new Face[(width - 1) * (height - 1) * 2];
        int k = 0;
        for (int row = 0; row < height - 1; row++)
            for (int col = 0; col < width - 1; col++)
            {
                int i = row * width + col;
                faces[k++] = new(i, i + width, i + 1);
                faces[k++] = new(i + 1, i + width, i + width + 1);
            }
        Add(q, n, uv, faces, c, t, m);
    }

    public void Tube(ReadOnlySpan<Vec> points, double r, Paint c, string t = "", int m = 0, int res = 10, Vec? axis = null) =>
        Tube(points, [r], c, t, m, res, axis);

    public void Tube(ReadOnlySpan<Vec> points, ReadOnlySpan<double> r, Paint c, string t = "", int m = 0, int res = 10, Vec? axis = null)
    {
        if (points.Length < 2 || r.Length != 1 && r.Length != points.Length) throw new ArgumentException("A tube needs at least two points and a radius at each one.");
        var tangents = new Vec[points.Length];
        for (int i = 0; i < points.Length; i++) tangents[i] = Unit(Gradient(points, i, i, points.Length, 1));
        var guide = axis ?? new[] { Vec.UnitX, Vec.UnitY, Vec.UnitZ }.MinBy(v => tangents.Max(tangent => Abs(tangent.Dot(v))));
        var q = new Vec[points.Length * (res + 1)];
        var n = new Vec[q.Length];
        int k = 0;
        for (int i = 0; i < points.Length; i++)
        {
            var x = Unit(tangents[i].Cross(guide));
            var y = tangents[i].Cross(x);
            for (int j = 0; j <= res; j++, k++)
            {
                double a = At(j, res + 1, 0, 2*PI);
                n[k] = x * Cos(a) + y * Sin(a);
                q[k] = points[i] + n[k] * r[r.Length == 1 ? 0 : i];
            }
        }
        Grid(q, res + 1, c, t, m, n);
    }

    public void Ball(Vec p, double r, Paint c, string t = "", int m = 0, int res = 10, Mat? turn = null) =>
        Ball(p, new Vec(r), c, t, m, res, turn);

    public void Ball(Vec p, Vec r, Paint c, string t = "", int m = 0, int res = 10, Mat? turn = null)
    {
        var basis = turn ?? Mat.Identity;
        var q = new Vec[(res + 1) * (res / 2 + 1)];
        var n = new Vec[q.Length];
        for (int i = 0; i < q.Length; i++)
        {
            double a = At(i % (res+1), res+1, 0, 2*PI);
            double v = At(i / (res+1), res/2+1, -PI/2, PI/2);
            Vec dir = new(Cos(a) * Cos(v), Sin(v), Sin(a) * Cos(v));
            q[i] = basis.TransformRow(dir * r) + p;
            n[i] = basis.TransformRow(Unit(dir / r));
        }
        Grid(q, res + 1, c, t, m, n);
    }

    public void Box(Vec p, Vec r, Paint c, string t = "", int m = 0, Mat? turn = null, double scale = 1)
    {
        var basis = turn ?? Mat.Identity;
        for (int i = 0; i < 3; i++)
            for (int d = -1; d <= 1; d += 2)
            {
                var q = new Vec[4];
                var uv = new UV[4];
                var normal = basis.Col((i + 2) % 3) * d;
                for (int j = 0; j < 4; j++)
                {
                    Vec local = new(2*(j%2)-1, 2*(j/2)-1, d);
                    Vec rolled = new(local[(3-i)%3], local[(4-i)%3], local[(5-i)%3]);
                    q[j] = basis.TransformRow(rolled * r) + p;
                    uv[j] = new(scale * (j % 2), scale * (j / 2));
                }
                Grid(q, 2, c, t, m, [normal, normal, normal, normal], uv);
            }
    }
}
