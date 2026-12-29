using System.Text.Json.Nodes;
using static Gia.Model;
using Polygons = System.Collections.Generic.List<Gia.Shell.Surface[]>;
using Plane = (Gia.Vec Normal, double Limit);

namespace Gia;

public static partial class Shell
{
    public const string SourceFile = "white_mesh_no_spoiler_2500_vertices.glb";
    const string ExpectedSource = "fa6c7b80a394fcf3efe7e739de455045ece461e05e205bb1946c55d1df29e050";
    public readonly record struct Surface(Vec P, Vec N);

    /// Load the original triangulation and scale its long axis to 4.65 metres.
    public static (Polygons Polygons, JsonObject Info) Source()
    {
        var filename = Path.Combine(Program.Home, "library", "vehicles", "pink_coupe", SourceFile);
        if (Files.Sha(filename) != ExpectedSource) throw new InvalidDataException("Wrong coupe source model.");
        var model = Glb.Read(filename);
        var prim = model.Document.A("meshes")[0].Obj().A("primitives")[0].Obj();
        var faces = model.Faces(prim.I("indices"));
        var points = model.Points(prim.O("attributes")["POSITION"].Int());
        var normals = model.Points(prim.O("attributes")["NORMAL"].Int());
        if (points.Length != 2500 || faces.Length != 5276) throw new InvalidDataException("Wrong coupe topology.");
        Vec low = Min(points), high = Max(points);
        Vec origin = ((low + high) / 2) with { Y = low.Y };
        double scale = 4.65 / (high.X - low.X);
        for (int i = 0; i < points.Length; i++)
        {
            Vec p = points[i] - origin, n = normals[i];
            points[i] = new(-p.Z * scale, p.Y * scale, p.X * scale);
            normals[i] = new(-n.Z, n.Y, n.X);
        }
        var info = Data.Object(new
        {
            source = "car/decimation_tests/no_spoiler/" + SourceFile, sha256 = ExpectedSource,
            vertices = points.Length, triangles = faces.Length, origin, scale,
            axes = new[] { "-z", "y", "x" }, bounds = new[] { Min(points), Max(points) }
        });
        Surface At(int index) => new(points[index], normals[index]);
        var polygons = new Polygons(faces.Length);
        foreach (var f in faces) polygons.Add([At(f[0]), At(f[1]), At(f[2])]);
        return (polygons, info);

        static Vec Min(Vec[] p) => new(p.Min(v => v.X), p.Min(v => v.Y), p.Min(v => v.Z));
        static Vec Max(Vec[] p) => new(p.Max(v => v.X), p.Max(v => v.Y), p.Max(v => v.Z));
    }

    /// Partition polygons against convex planes, interpolating normals at every cut.
    public static (Polygons Outside, Polygons Inside) Cut(Polygons polys, Plane[] planes)
    {
        Polygons outside = [], inside = [];
        Span<bool> axes = new bool[planes.Length];
        foreach (var source in polys)
        {
            bool rejected = false;
            for (int j = 0; j < planes.Length; j++)
            {
                var (dir, limit) = planes[j];
                double min = double.PositiveInfinity, max = double.NegativeInfinity;
                foreach (var p in source)
                {
                    double d = p.P.MatrixDot(dir) - limit;
                    min = Math.Min(min, d);
                    max = Math.Max(max, d);
                }
                if (min >= -1e-9)
                {
                    outside.Add(source);
                    rejected = true;
                    break;
                }
                axes[j] = max > 1e-9;
            }
            if (rejected) continue;
            var polygon = source;
            for (int j = 0; j < planes.Length; j++)
            {
                if (!axes[j]) continue;
                var (dir, limit) = planes[j];
                var distance = new double[polygon.Length];
                double min = double.PositiveInfinity, max = double.NegativeInfinity;
                for (int i = 0; i < polygon.Length; i++)
                {
                    double d = distance[i] = polygon[i].P.ColumnDot(dir) - limit;
                    min = Math.Min(min, d);
                    max = Math.Max(max, d);
                }
                if (max <= 1e-9) continue;
                if (min >= -1e-9)
                {
                    outside.Add(polygon);
                    rejected = true;
                    break;
                }
                List<Surface> yes = [], no = [];
                int previous = polygon.Length - 1;
                for (int i = 0; i < polygon.Length; i++)
                {
                    double a = distance[previous], b = distance[i];
                    if ((a > 0) != (b > 0))
                    {
                        double t = a / (a - b);
                        var left = polygon[previous];
                        var right = polygon[i];
                        Surface point = new(left.P + t * (right.P - left.P), left.N + t * (right.N - left.N));
                        yes.Add(point);
                        no.Add(point);
                    }
                    (b > 0 ? no : yes).Add(polygon[i]);
                    previous = i;
                }
                outside.Add(no.ToArray());
                polygon = yes.ToArray();
            }
            if (!rejected) inside.Add(polygon);
        }
        return (outside, inside);
    }

    /// Return boundary segments of a convex cut, including split edges.
    static IEnumerable<(Vec A, Vec B)> Edges(Polygons polys, Plane[] planes)
    {
        foreach (var polygon in polys)
        {
            Vec a = polygon[^1].P;
            foreach (var point in polygon)
            {
                Vec b = point.P;
                foreach (var (dir, limit) in planes)
                    if (Math.Abs(a.MatrixDot(dir) - limit) < 1e-7 && Math.Abs(b.MatrixDot(dir) - limit) < 1e-7)
                    {
                        if ((b - a).Length > 1e-6) yield return (a, b);
                        break;
                    }
                a = b;
            }
        }
    }

    static UV Projection(Vec p) => new(p.X * .82 + p.Z * .47, p.Y * 1.08 + p.Z * .21);

    static void Emit(Mesh m, Polygons polys, string name)
    {
        if (polys.Count == 0) return;
        int limit = polys.Sum(p => Math.Max(0, p.Length - 2));
        using var points = new MeshBuffer<Vec>(3 * limit);
        using var normals = new MeshBuffer<Vec>(3 * limit);
        using var uv = new MeshBuffer<UV>(3 * limit);
        using var faces = new MeshBuffer<Face>(limit);
        int count = 0;
        foreach (var polygon in polys)
            for (int i = 2; i < polygon.Length; i++)
            {
                Vec a = polygon[0].P;
                Vec cross = (polygon[i - 1].P - a).Cross(polygon[i].P - a);
                if (cross.Length <= 1e-10) continue;
                Vec face = cross.Unit;
                int k = 3 * count;
                faces.Span[count++] = new(k, k + 1, k + 2);
                for (int j = 0; j < 3; j++)
                {
                    var p = polygon[j == 0 ? 0 : i - 2 + j];
                    points.Span[k + j] = p.P;
                    normals.Span[k + j] = (.92 * p.N + .08 * face).Unit;
                    uv.Span[k + j] = Projection(p.P);
                }
            }
        if (count == 0) return;
        var mat = Material(name);
        m.Add(points.Span[..(3 * count)], faces.Span[..count], uv.Span[..(3 * count)], mat.Colour,
              mat.Texture, spec: mat.Tag, n: normals.Span[..(3 * count)]);
    }

    static Polygons Stamp(Mesh m, Polygons polys, string name, Plane[] planes)
    {
        var (rest, patch) = Cut(polys, planes);
        Emit(m, patch, name);
        return rest;
    }

    static Plane[] Outline(Vec u, Vec v, UV[] points, double inset = 0)
    {
        UV center = new(points.Average(p => p.U), points.Average(p => p.V));
        var planes = new Plane[points.Length];
        for (int i = 0; i < points.Length; i++)
        {
            var (x, y) = points[i];
            var (x1, y1) = points[(i + 1) % points.Length];
            Vec normal = new Vec(y1 - y, x - x1, 0).Unit;
            double a = normal.X, b = normal.Y;
            double d = a * x + b * y;
            int sign = a * center.U + b * center.V < d ? 1 : -1;
            planes[i] = (sign * (u * a + v * b), sign * d - inset);
        }
        return planes;
    }

    static Polygons Pane(Mesh m, Mesh glass, Polygons polys, Func<double, Plane[]> outline)
    {
        var (rest, patch) = Cut(polys, outline(0));
        var (gasket, window) = Cut(patch, outline(.024));
        Emit(m, gasket, "trim");
        Emit(glass, window, "glass");
        return rest;
    }

    static void Line(Mesh m, ReadOnlySpan<Vec> pts, double radius, string name) =>
        Material(name).Tube(m, pts, radius, sides: 5, cap: false);
}
