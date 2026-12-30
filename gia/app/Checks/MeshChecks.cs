using System.Runtime.InteropServices;

namespace Gia;

/// A triangle in world space, in the original corner order.
public readonly record struct Tri(Vec A, Vec B, Vec C)
{
    public Vec this[int index] => index switch
    {
        0 => A, 1 => B, 2 => C, _ => throw new ArgumentOutOfRangeException(nameof(index))
    };

    internal bool IsFinite => A.IsFinite && B.IsFinite && C.IsFinite;
}

/// Measure crossings of posed surfaces. Coplanar triangles and edge endpoints are allowed.
public static partial class MeshChecks
{
    public static Tri[] Triangles(Mesh mesh) => Triangles(mesh.Batches.Values.SelectMany(blocks => blocks));
    public static Tri[] Triangles(IReadOnlyDictionary<string, float[]> packed) => Triangles(packed.Values);

    public static Tri[] Triangles(IEnumerable<float[]> blocks)
    {
        var data = blocks as float[][] ?? blocks.ToArray();
        int count = data.Sum(block => block.Length);
        if (count % (3 * Packed.Stride) != 0) throw new ArgumentException("Incomplete triangle.");
        var faces = new Tri[count / (3 * Packed.Stride)];
        var points = MemoryMarshal.Cast<Tri, Vec>(faces.AsSpan());
        int offset = 0;
        foreach (var block in data)
        {
            if (block.Length % Packed.Stride != 0) throw new ArgumentException("Incomplete vertex.");
            for (int i = 0; i < block.Length; i += Packed.Stride)
            {
                var p = new Vec(block[i], block[i + 1], block[i + 2]);
                if (!p.IsFinite) throw new ArgumentException("Non-finite mesh.");
                points[offset++] = p;
            }
        }
        return faces;
    }

    public static Tri[] Triangles(ReadOnlySpan<float> vertices, int stride = Packed.Stride)
    {
        if (stride < 3 || vertices.Length % checked(3 * stride) != 0)
            throw new ArgumentException("Expected a triangle mesh.", nameof(vertices));
        var faces = new Tri[vertices.Length / (3 * stride)];
        var points = MemoryMarshal.Cast<Tri, Vec>(faces.AsSpan());
        for (int i = 0, j = 0; i < vertices.Length; i += stride)
        {
            var p = new Vec(vertices[i], vertices[i + 1], vertices[i + 2]);
            if (!p.IsFinite) throw new ArgumentException("Non-finite mesh.", nameof(vertices));
            points[j++] = p;
        }
        return faces;
    }

    public static Tri[] Triangles(ReadOnlySpan<Vec> points)
    {
        if (points.Length % 3 != 0) throw new ArgumentException("Expected a triangle mesh.", nameof(points));
        foreach (var p in points)
            if (!p.IsFinite) throw new ArgumentException("Non-finite mesh.", nameof(points));
        return MemoryMarshal.Cast<Vec, Tri>(points).ToArray();
    }

    /// Keep whole triangles with any point above the floor or shadow plane.
    public static Tri[] Raised(IEnumerable<Tri> mesh, double height) =>
        mesh.Where(t => t.A.Y > height || t.B.Y > height || t.C.Y > height).ToArray();

    readonly record struct Bounds(Vec Low, Vec High)
    {
        public static Bounds Of(Tri t)
        {
            if (!t.IsFinite) throw new ArgumentException("Non-finite mesh.");
            return new(Min(Min(t.A, t.B), t.C), Max(Max(t.A, t.B), t.C));
        }

        public bool Overlaps(Bounds other) =>
            Low.X <= other.High.X && High.X >= other.Low.X && Low.Z <= other.High.Z && High.Z >= other.Low.Z &&
            Low.Y <= other.High.Y && High.Y >= other.Low.Y;

        public Bounds Include(Bounds other) => new(Min(Low, other.Low), Max(High, other.High));
    }

    static Vec Min(Vec a, Vec b) => new(Math.Min(a.X, b.X), Math.Min(a.Y, b.Y), Math.Min(a.Z, b.Z));
    static Vec Max(Vec a, Vec b) => new(Math.Max(a.X, b.X), Math.Max(a.Y, b.Y), Math.Max(a.Z, b.Z));

    /// Match NumPy einsum's three-term reduction order at shared edges.
    static double Dot(Vec a, Vec b) => (a.X * b.X + a.Z * b.Z) + a.Y * b.Y;

    readonly record struct Crossing(int Side, int Mine, int Other, int Edge, double T, Vec Point, double Reach, bool Interior);

    /// Cull disjoint triangle boxes in vertical groups of at most 128.
    static int Scan(Tri[] a, Tri[] b, bool includeEdges, double endMargin, Action<Crossing>? hit)
    {
        if (a.Length == 0 || b.Length == 0) return 0;
        var left = Array.ConvertAll(a, Bounds.Of);
        var right = Array.ConvertAll(b, Bounds.Of);
        Bounds extent = right[0];
        for (int i = 1; i < right.Length; i++) extent = extent.Include(right[i]);
        var order = Enumerable.Range(0, a.Length).Where(i => left[i].Overlaps(extent)).OrderBy(i => left[i].Low.Y).ToArray();
        if (order.Length == 0) return 0;
        int groups = order.Length / 128 + 1;
        int count = 0;
        var possible = new int[right.Length];
        List<(int First, int Second)> pairs = [];
        for (int group = 0, start = 0; group < groups; group++)
        {
            int end = start + order.Length / groups + (group < order.Length % groups ? 1 : 0);
            Bounds band = left[order[start]];
            for (int i = start + 1; i < end; i++) band = band.Include(left[order[i]]);
            int used = 0;
            for (int j = 0; j < right.Length; j++)
                if (band.Overlaps(right[j])) possible[used++] = j;
            pairs.Clear();
            for (; start < end; start++)
            {
                int index = order[start];
                for (int k = 0; k < used; k++)
                    if (left[index].Overlaps(right[possible[k]])) pairs.Add((index, possible[k]));
            }
            for (int side = 0; side < 2; side++)
                for (int edge = 0; edge < 3; edge++)
                    foreach (var (i, j) in pairs)
                    {
                        ref readonly Tri from = ref (side == 0 ? ref a[i] : ref b[j]);
                        ref readonly Tri face = ref (side == 0 ? ref b[j] : ref a[i]);
                        Vec x = from[edge], y = from[edge == 2 ? 0 : edge + 1];
                        Vec p = face.A, u = face.B - p, v = face.C - p;
                        Vec n = u.Cross(v);
                        double d0 = Dot(x - p, n), d1 = Dot(y - p, n);
                        if (!(d0 * d1 < 0) || Math.Abs(d0 - d1) <= 1e-18) continue;
                        double t = d0 / (d0 - d1);
                        if (t <= endMargin || t >= 1 - endMargin) continue;
                        Vec point = x + (y - x) * t;
                        double s = Dot((point - p).Cross(v), n), h = Dot(u.Cross(point - p), n);
                        double det = Dot(n, n);
                        bool interior = s > 0 && h > 0 && s + h < det;
                        if (!interior && !(includeEdges && s >= 0 && h >= 0 && s + h <= det)) continue;
                        count++;
                        hit?.Invoke(new(side, side == 0 ? i : j, side == 0 ? j : i, edge, t, point,
                            Math.Min(Math.Abs(d0), Math.Abs(d1)) / Math.Sqrt(det), interior));
                    }
        }
        return count;
    }

    /// Return every edge crossing in both directions. The end margin is a fraction of the edge.
    public static Vec[] Crossings(Tri[] a, Tri[] b, bool includeEdges = false, double endMargin = 0)
    {
        List<Vec> points = [];
        Scan(a, b, includeEdges, endMargin, hit => points.Add(hit.Point));
        return points.ToArray();
    }

    public static int Hits(Tri[] a, Tri[] b, bool includeEdges = false) => Scan(a, b, includeEdges, 0, null);
}
