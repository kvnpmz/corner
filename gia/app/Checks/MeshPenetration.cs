using System.Globalization;

namespace Gia;

public static partial class MeshChecks
{
    const int CandidateLimit = 600;
    const double Reach = .02;
    readonly record struct Candidate(Vec Point, double Bound, bool Between);

    /// Nearest point on one triangle using Ericson's Voronoi region tests.
    public static Vec Closest(Vec point, Tri triangle)
    {
        var (a, b, c) = triangle;
        Vec ab = b - a, ac = c - a;
        double d1 = Dot(ab, point - a), d2 = Dot(ac, point - a);
        if (d1 <= 0 && d2 <= 0) return a;
        double d3 = Dot(ab, point - b), d4 = Dot(ac, point - b);
        if (d3 >= 0 && d4 <= d3) return b;
        double vc = d1 * d4 - d3 * d2;
        Vec result;
        if (vc <= 0 && d1 >= 0 && d3 <= 0) result = a + ab * (d1 / (d1 - d3));
        else
        {
            double d5 = Dot(ab, point - c), d6 = Dot(ac, point - c);
            if (d6 >= 0 && d5 <= d6) return c;
            double vb = d5 * d2 - d1 * d6;
            if (vb <= 0 && d2 >= 0 && d6 <= 0) result = a + ac * (d2 / (d2 - d6));
            else
            {
                double va = d3 * d6 - d5 * d4;
                if (va <= 0 && d4 >= d3 && d5 >= d6)
                    result = b + (c - b) * ((d4 - d3) / ((d4 - d3) + (d5 - d6)));
                else
                {
                    double total = va + vb + vc;
                    result = a + ab * (vb / total) + ac * (vc / total);
                }
            }
        }
        if (result.IsFinite) return result;
        double da = (point - a).Length, db = (point - b).Length, dc = (point - c).Length;
        return da <= db && da <= dc ? a : db <= dc ? b : c;
    }

    static Vec Normal(Vec n)
    {
        double length = n.Length;
        return length > 0 ? n / length : Vec.Zero;
    }

    static Vec[] Facing(Tri[] triangles, float[][]? blocks)
    {
        if (blocks == null) return Array.ConvertAll(triangles, t => Normal((t.B - t.A).Cross(t.C - t.A)));
        var normals = new Vec[triangles.Length];
        int vertex = 0;
        Vec sum = default;
        foreach (var block in blocks)
            for (int i = 0; i < block.Length; i += Packed.Stride)
            {
                sum += new Vec(block[i + 3], block[i + 4], block[i + 5]);
                if (++vertex % 3 != 0) continue;
                normals[vertex / 3 - 1] = Normal(sum);
                sum = default;
            }
        return normals;
    }

    /// Signed distance to the nearest surface, negative behind the triangle.
    static double Signed(Vec point, Tri[] triangles, Vec[] facing, int[] nearby)
    {
        double best = double.PositiveInfinity;
        bool behind = false;
        foreach (int i in nearby)
        {
            Vec delta = point - Closest(point, triangles[i]);
            double distance = delta.Length;
            if (distance >= best) continue;
            best = distance;
            behind = Dot(delta, facing[i]) < 0;
        }
        return behind ? -best : best;
    }

    static Candidate[] Samples(List<Crossing> hits, int side, Tri[] mine, Tri[] other, Vec[] facing)
    {
        var sorted = hits.Where(p => p.Side == side).OrderBy(p => p.Mine).ThenBy(p => p.Edge).ThenBy(p => p.T).ToArray();
        List<Candidate> ends = [], middle = [];
        for (int i = 0; i < sorted.Length;)
        {
            var first = sorted[i];
            var edge = mine[first.Mine];
            Vec start = edge[first.Edge], end = edge[(first.Edge + 1) % 3];
            bool once = true;
            double previous = first.T;
            while (++i < sorted.Length && sorted[i].Mine == first.Mine && sorted[i].Edge == first.Edge)
            {
                double t = sorted[i].T;
                if (t - sorted[i - 1].T <= 1e-9) continue;
                once = false;
                Vec width = end - start;
                middle.Add(new(start + width * ((t + previous) / 2), width.Length * (t - previous) / 2, true));
                previous = t;
            }
            if (!once) continue;
            Tri face = other[first.Other];
            Vec n = facing[first.Other];
            Vec tip = Dot(start - face.A, n) <= Dot(end - face.A, n) ? start : end;
            ends.Add(new(tip, (tip - Closest(tip, face)).Length, false));
        }
        ends.AddRange(middle);
        return ends.Count > CandidateLimit ? ends.OrderByDescending(c => c.Bound).Take(CandidateLimit).ToArray() : ends.ToArray();
    }

    internal static double Rounded(double value, int places) =>
        double.Parse(value.ToString("F" + places, CultureInfo.InvariantCulture), CultureInfo.InvariantCulture);

    static MeshHit? Measure(Tri[] a, Tri[] b, float[][]? first, float[][]? second, bool includeEdges)
    {
        List<Crossing> points = [];
        Scan(a, b, true, 0, points.Add);
        if (points.Count == 0 || !includeEdges && !points.Any(p => p.Interior)) return null;
        double depth = 0;
        Vec at = default;
        int? owner = null;
        for (int side = 0; side < 2; side++)
        {
            if (!points.Any(p => p.Side == side)) continue;
            var mine = side == 0 ? a : b;
            var other = side == 0 ? b : a;
            var facing = Facing(other, side == 0 ? second : first);
            var candidates = Samples(points, side, mine, other, facing);
            if (candidates.Length == 0) continue;
            double margin = candidates.Max(p => p.Bound) + 1e-9;
            Vec low = candidates[0].Point, high = low;
            foreach (var candidate in candidates)
            {
                low = Min(low, candidate.Point);
                high = Max(high, candidate.Point);
            }
            var box = new Bounds(low - margin, high + margin);
            var nearby = Enumerable.Range(0, other.Length).Where(i => box.Overlaps(Bounds.Of(other[i]))).ToArray();
            foreach (var candidate in candidates)
            {
                double signed = Signed(candidate.Point, other, facing, nearby);
                double value = candidate.Between ? Math.Max(-signed, 0) : Math.Abs(signed);
                if (!(value > depth)) continue;
                (depth, at, owner) = (value, candidate.Point, side);
            }
        }
        if (owner == null)
        {
            var best = points.MaxBy(hit => hit.Reach);
            Vec low = best.Point, high = low;
            foreach (var hit in points)
            {
                low = Min(low, hit.Point);
                high = Max(high, hit.Point);
            }
            Vec extent = high - low;
            double span = Math.Max(Reach, Math.Max(extent.X, Math.Max(extent.Y, extent.Z)));
            (depth, at) = (Math.Min(best.Reach, span), best.Point);
        }
        Vec xyz = new(Rounded(at.X, 4), Rounded(at.Y, 4), Rounded(at.Z, 4));
        return new(points.Count, depth, xyz, owner, owner == null ? "edge" : "vertex");
    }

    /// Measure crossing edges and their deepest point in metres. Mere containment gives no hit.
    public static MeshHit? Penetration(Tri[] left, Tri[] right, bool includeEdges = true) =>
        Measure(left, right, null, null, includeEdges);

    public static MeshHit? Penetration(float[][] left, float[][] right, bool includeEdges = true) =>
        Measure(Triangles(left), Triangles(right), left, right, includeEdges);

    public static MeshHit? Penetration(Mesh left, Mesh right, bool includeEdges = true) =>
        Penetration(Blocks(left), Blocks(right), includeEdges);

    static string LengthText(double value)
    {
        double mm = value * 1000;
        int places = Math.Abs(mm) < 1 ? 2 : 1;
        return (Rounded(mm, places) + 0d).ToString("F" + places, CultureInfo.InvariantCulture) + " mm";
    }

    /// Describe a contact in millimetres with its deepest position in metres.
    public static string CrossingText(MeshHit hit, string? first = null, string? second = null)
    {
        var where = FormattableString.Invariant($"({hit.At.X:F3}, {hit.At.Y:F3}, {hit.At.Z:F3})");
        string names = string.IsNullOrEmpty(first) || string.IsNullOrEmpty(second) ? "" : $"{first} and {second} ";
        string depth = hit.Inside == null ? $"cross with edges {LengthText(hit.Depth)} past the faces" :
            $"overlap {LengthText(hit.Depth)}";
        return $"{names}{depth}, {hit.Count} edge crossings, deepest at {where}";
    }

    static void Separate(bool empty, int frame, string label, Func<MeshHit?> measure)
    {
        if (empty) throw new Failure($"frame {frame} {label}: empty mesh");
        if (measure() is { } hit) throw new Failure($"frame {frame} {label}: {CrossingText(hit)}");
    }

    public static void Separate(Tri[] a, Tri[] b, int frame, string label, bool includeEdges = false) =>
        Separate(a.Length == 0 || b.Length == 0, frame, label, () => Penetration(a, b, includeEdges));

    public static void Separate(float[][] a, float[][] b, int frame, string label, bool includeEdges = false) =>
        Separate(a.All(x => x.Length == 0) || b.All(x => x.Length == 0), frame, label, () => Penetration(a, b, includeEdges));

    public static void Separate(Mesh a, Mesh b, int frame, string label, bool includeEdges = false) =>
        Separate(Blocks(a), Blocks(b), frame, label, includeEdges);
}
