using System.Runtime.InteropServices;

namespace Gia;

public static partial class MeshChecks
{
    public const double JoinLimit = 1e-9;
    public const double SoleLimit = -.002 - 1e-6;

    readonly record struct VertexBits(ulong X, ulong Y, ulong Z)
    {
        public VertexBits(Vec v) : this(BitConverter.DoubleToUInt64Bits(v.X),
            BitConverter.DoubleToUInt64Bits(v.Y), BitConverter.DoubleToUInt64Bits(v.Z)) { }
    }

    /// Weld bit-identical positions and walk the loops of all edges that occur once.
    public static Vec[][] Boundary(ReadOnlySpan<Tri> triangles)
    {
        if (triangles.IsEmpty) throw new Failure("empty or non-manifold surface");
        List<Vec> positions = [];
        Dictionary<VertexBits, int> index = [];
        Dictionary<(int, int), int> counts = [];

        int Vertex(Vec p)
        {
            var key = new VertexBits(p);
            ref int number = ref CollectionsMarshal.GetValueRefOrAddDefault(index, key, out bool found);
            if (!found)
            {
                number = positions.Count;
                positions.Add(p);
            }
            return number;
        }
        void Edge(int a, int b)
        {
            var key = a < b ? (a, b) : (b, a);
            ref int count = ref CollectionsMarshal.GetValueRefOrAddDefault(counts, key, out _);
            if (++count > 2) throw new Failure("empty or non-manifold surface");
        }
        foreach (var t in triangles)
        {
            int a = Vertex(t.A), b = Vertex(t.B), c = Vertex(t.C);
            Edge(a, b);
            Edge(b, c);
            Edge(c, a);
        }
        Dictionary<int, HashSet<int>> next = [];
        void Join(int a, int b)
        {
            if (!next.TryGetValue(a, out var links)) next.Add(a, links = []);
            links.Add(b);
        }
        foreach (var ((a, b), count) in counts)
            if (count == 1)
            {
                Join(a, b);
                Join(b, a);
            }
        if (next.Values.Any(links => links.Count != 2)) throw new Failure("open or branched boundary");
        List<Vec[]> loops = [];
        while (next.Count != 0)
        {
            int point = next.First().Key;
            List<Vec> loop = [];
            while (next.Remove(point, out var links))
            {
                loop.Add(positions[point]);
                point = links.FirstOrDefault(next.ContainsKey, -1);
            }
            loops.Add(loop.ToArray());
        }
        return loops.OrderBy(group => group.Length).ToArray();
    }

    /// Symmetric maximum distance from either boundary to the nearest point on the other one.
    public static double Paired(Vec[] one, Vec[] two)
    {
        if (one.Length == 0 || two.Length == 0) throw new Failure("empty boundary");
        double[] nearest = new double[two.Length];
        Array.Fill(nearest, double.PositiveInfinity);
        double worst = 0;
        foreach (var point in one)
        {
            double best = double.PositiveInfinity;
            for (int i = 0; i < two.Length; i++)
            {
                double distance = (point - two[i]).LengthSquared;
                nearest[i] = Math.Min(nearest[i], distance);
                best = Math.Min(best, distance);
            }
            worst = Math.Max(worst, best);
        }
        return Math.Sqrt(Math.Max(worst, nearest.Max()));
    }

    /// Check the 42-point neckline, plus the cuffs and hem of a suit.
    public static (int[][] Sizes, double Gap) JoinReport(Tri[] head, Tri[] band, Tri[]? coat = null)
    {
        List<Vec[][]> loops = [Boundary(head), Boundary(band)];
        List<int[]> expected = [[Figure.N], [Figure.N, Figure.N]];
        if (coat != null)
        {
            loops.Add(Boundary(coat));
            expected.Add([20, 20, Figure.N, 60]);
        }
        var sizes = loops.Select(g => g.Select(ring => ring.Length).ToArray()).ToArray();
        if (!sizes.Zip(expected).All(pair => pair.First.SequenceEqual(pair.Second)))
            throw new Failure($"boundary sizes {Text(sizes)}, expected {Text(expected)}");
        var h = loops[0][0];
        var edges = loops[1].OrderBy(ring => Paired(h, ring)).ToArray();
        double gap = Paired(h, edges[0]);
        if (coat != null) gap = Math.Max(gap, Paired(edges[1], loops[2][2]));
        return (sizes, gap);

        static string Text(IEnumerable<int[]> groups) =>
            "[" + string.Join(", ", groups.Select(g => "[" + string.Join(", ", g) + "]")) + "]";
    }

    static (int Count, int Zero, int Duplicates) Faces(Mesh mesh)
    {
        int count = 0, zero = 0;
        Dictionary<VertexBits, int> vertices = [];
        HashSet<(int, int, int)> distinct = [];
        int Index(Vec p)
        {
            ref int item = ref CollectionsMarshal.GetValueRefOrAddDefault(vertices, new VertexBits(p), out bool found);
            if (!found) item = vertices.Count - 1;
            return item;
        }
        Vec a = default, b = default;
        int offset = 0;
        foreach (var blocks in mesh.Batches.Values)
        {
            if (blocks.Count == 0) throw new Failure("need at least one array to concatenate");
            foreach (var block in blocks)
            {
                if (block.Length % Packed.Stride != 0) throw new Failure("expected a triangle mesh");
                foreach (float value in block)
                    if (!float.IsFinite(value)) throw new Failure("non-finite costume data");
                for (int i = 0; i < block.Length; i += Packed.Stride)
                {
                    var c = new Vec(block[i], block[i + 1], block[i + 2]);
                    if (offset == 0) { a = c; offset++; continue; }
                    if (offset == 1) { b = c; offset++; continue; }
                    if ((b - a).Cross(c - a).Length < 1e-12) zero++;
                    int x = Index(a), y = Index(b), z = Index(c);
                    if (x > y) (x, y) = (y, x);
                    if (y > z) (y, z) = (z, y);
                    if (x > y) (x, y) = (y, x);
                    distinct.Add((x, y, z));
                    count++;
                    offset = 0;
                }
            }
        }
        if (offset != 0) throw new Failure("expected a triangle mesh");
        return (count, zero, count - distinct.Count);
    }

    /// Measure the actor's original costume batches before grouping them by texture.
    public static Costume Examine(Pose pose, Mesh mesh, FigureDesign design, double floor = 0, Func<Vec[], double[]>? ground = null)
    {
        var (count, zero, duplicates) = Faces(mesh);
        Tri[] Parts(string key, string name, int needed)
        {
            if (string.IsNullOrEmpty(key)) throw new Failure($"no {name} map");
            if (!mesh.Batches.TryGetValue(key, out var batches) || batches.Count < needed)
                throw new Failure($"missing {name} batches");
            return Triangles(batches.Take(needed));
        }

        bool suited = pose.Coat.Length != 0;
        var head = Parts(design.HeadMap, "head", 1);
        var band = Parts(design.BandMap, "band", 1);
        var coat = suited ? Parts(design.CoatMap, "coat", 1) : null;
        var (loops, join) = JoinReport(head, band, coat);
        int shoeBatches = suited ? (pose.SeatKey != null ? 1 : 2) : 4;
        var shoes = Parts(design.ShoesMap, "shoes", shoeBatches);
        var points = MemoryMarshal.Cast<Tri, Vec>(shoes.AsSpan());
        var levels = ground?.Invoke(points.ToArray());
        if (levels != null && levels.Length != 1 && levels.Length != points.Length)
            throw new Failure("expected one ground level or one per shoe vertex");
        double sole = double.PositiveInfinity;
        for (int i = 0; i < points.Length; i++)
        {
            double level = levels == null ? floor : levels[levels.Length == 1 ? 0 : i];
            sole = Math.Min(sole, points[i].Y - level);
        }
        if (!double.IsFinite(sole)) throw new Failure("non-finite ground clearance");
        return new(count, loops, zero, duplicates, join, sole);
    }
}
