using System.Runtime.InteropServices;
using System.Text.Json;
using System.Text.Json.Nodes;
using Xunit.Abstractions;

namespace Gia.Tests;

public class MathsTests(ITestOutputHelper log)
{
    double largest;
    int compared;
    string worst = "";

    [Fact]
    public void ReferenceVectorsMatchToTwelveDecimalPlaces()
    {
        string root = Environment.GetEnvironmentVariable("GIA_ROOT") ?? throw new InvalidOperationException("Run tests through gia.");
        CompareFile(Path.Combine(root, "specs", "vectors", "maths.json"));
        if (Environment.GetEnvironmentVariable("GIA_EXTENDED_VECTORS") == "1")
            CompareFile(Path.Combine(root, ".golden", "Maths", "full.json"));
    }

    void CompareFile(string path)
    {
        using var data = JsonDocument.Parse(File.ReadAllBytes(path));
        compared = 0;
        largest = 0;
        worst = "";
        foreach (var (name, check) in new (string, Action<JsonElement>)[]
        {
            ("scalar", Scalars), ("vector", Vectors), ("rotation", Rotations),
            ("movement", Movement), ("geometry", Geometry), ("spherical", Spherical)
        })
        {
            int i = 0;
            foreach (var row in data.RootElement.GetProperty(name).EnumerateArray())
            {
                check(row);
                Assert.True(largest <= 5e-13, $"{name}[{i}] {worst}");
                i++;
            }
            Assert.True(i > 0);
        }
        log.WriteLine($"{Path.GetFileName(path)}: {compared} numbers, maximum absolute difference {largest:R} ({worst})");
    }

    void Same(double actual, JsonElement expected, string at)
    {
        double target = expected.GetDouble();
        double error = Math.Abs(actual - target);
        compared++;
        if (error > largest || !double.IsFinite(error))
        {
            largest = error;
            worst = $"{at} was {actual:R}, expected {target:R}, difference {error:R}.";
        }
    }

    void Same(double[] actual, JsonElement expected, string at)
    {
        Assert.Equal(expected.GetArrayLength(), actual.Length);
        for (int i = 0; i < actual.Length; i++) Same(actual[i], expected[i], at);
    }

    void Same(Vec actual, JsonElement expected, string at) => Same(actual.ToArray(), expected, at);

    void Same(Mat actual, JsonElement expected, string at)
    {
        for (int i = 0; i < 3; i++) Same(actual.Row(i), expected[i], at);
    }

    static double Number(JsonElement row, string key) => row.GetProperty(key).GetDouble();
    static Vec V(JsonElement row, string key) => row.GetProperty(key).Deserialize<Vec>();

    void Scalars(JsonElement row)
    {
        double x = Number(row, "x"), a = Number(row, "a"), b = Number(row, "b");
        double t = Number(row, "t"), width = Number(row, "width"), grey = Number(row, "grey");
        string hex = row.GetProperty("hex").GetString()!;
        Same([Motion.Ease(x, a, b), Motion.Ease(x), Motion.Pulse(x, t, width), Motion.Pulse(x, t),
              Motion.Mix(a, b, x), Model.Sat(x), Model.Ease(x), Model.Rad(x)], row.GetProperty("results"), "scalars");
        Vec[] col = [Model.Col(hex), Model.Col(grey), Model.Lit(hex, x), Model.Lit(grey, x)];
        for (int i = 0; i < col.Length; i++) Same(col[i], row.GetProperty("col")[i], $"colour {i}");
    }

    void Vectors(JsonElement row)
    {
        Vec x = V(row, "x"), y = V(row, "y");
        double angle = Number(row, "angle"), t = Number(row, "t");
        Mat a = Model.Rx(angle), b = Model.Ry(angle), c = Model.Rz(angle);
        Same(Model.Length(x), row.GetProperty("length"), "length");
        Same(x.Dot(y), row.GetProperty("dot"), "dot");
        Vec[] vectors = [Model.Norm(x), Model.Cross3(x, y), Model.Cross([x], [y])[0], Model.Mix(x, y, t),
            Model.Sat(x), Model.Ease(x), x + y, x - y, x * y, x * t, t * x, y.X * y.Y * y.Z == 0 ? x : x / y,
            a * x, x * a, Model.Lit(x, t), Model.Mix(x, y, y)];
        Mat[] matrices = [a, b, c, a * b * c, (a * b * c).T, Model.Align(x), Model.Align(x, y)];
        for (int i = 0; i < vectors.Length; i++) Same(vectors[i], row.GetProperty("vec")[i], $"vector {i}");
        for (int i = 0; i < matrices.Length; i++) Same(matrices[i], row.GetProperty("mat")[i], $"matrix {i}");
    }

    void Rotations(JsonElement row)
    {
        var x = V(row, "x"); var y = V(row, "y");
        var d = V(row, "d"); var e = V(row, "e");
        var a = Rotation.Euler(d.X, d.Y, d.Z);
        var b = Rotation.Euler(e.X, e.Y, e.Z);
        double t = Number(row, "t");
        Same(Rotation.TwistAbout(a, y / y.Length), row.GetProperty("twist"), "twist");
        var q = row.GetProperty("quat").Deserialize<double[]>()!;
        Mat[] matrices = [Rotation.Between(x, y), Rotation.AxisAngle(x, t), Rotation.Frame(x, y), Rotation.Slerp(a, b, t),
                          Rotation.FromQuaternion(q[0], q[1], q[2], q[3]), a, Rotation.Spherical(a, b, t)];
        for (int i = 0; i < matrices.Length; i++) Same(matrices[i], row.GetProperty("mat")[i], $"rotation {i}");
        var turns = Rotation.Slerp(a, b, [.12, .74, 1.2]);
        for (int i = 0; i < turns.Length; i++) Same(turns[i], row.GetProperty("turns")[i], $"turn {i}");
    }

    void Spherical(JsonElement row)
    {
        var a = row.GetProperty("a").Deserialize<Mat>();
        var b = row.GetProperty("b").Deserialize<Mat>();
        Same(Rotation.Spherical(a, b, Number(row, "t")), row.GetProperty("expected"), "keyframe");
    }

    void Movement(JsonElement row)
    {
        var path = row.GetProperty("path").Deserialize<double[][]>()!;
        var width = row.GetProperty("width").GetInt32();
        var keys = row.GetProperty("keys").Deserialize<double[][]>()!;
        Same(Motion.Keys(Number(row, "frame"), keys), row.GetProperty("selected"), "keys");
        var steady = Motion.Steady(path, width);
        for (int i = 0; i < path.Length; i++) Same(steady[i], row.GetProperty("steady")[i], "steady");
        if (path[0].Length != 3) return;
        var points = Motion.Steady(path.Select(p => new Vec(p)).ToArray(), width);
        for (int i = 0; i < points.Length; i++) Same(points[i], row.GetProperty("steady")[i], "steady XYZ");
    }

    void Geometry(JsonElement row)
    {
        var points = row.GetProperty("points").Deserialize<Vec[]>()!;
        var faces = row.GetProperty("faces").EnumerateArray().Select(f => new Face(f[0].GetInt32(), f[1].GetInt32(), f[2].GetInt32())).ToArray();
        var (vertex, face) = Model.Normals(points, faces);
        for (int i = 0; i < vertex.Length; i++) Same(vertex[i], row.GetProperty("vertices")[i], "vertex normal");
        for (int i = 0; i < face.Length; i++) Same(face[i], row.GetProperty("normals")[i], "face normal");
        var raw = faces.Select(f => (points[f.B] - points[f.A]).Cross(points[f.C] - points[f.A])).ToArray();
        var supplied = Model.Normals(points, faces, raw);
        Assert.Equal(vertex, supplied.Vertex);
        Assert.Equal(face, supplied.Face);
        var rows = row.GetProperty("rows").GetInt32();
        var sides = row.GetProperty("sides").GetInt32();
        var quads = Model.RingFaces(rows, sides);
        var tri = Model.Tri(quads);
        var uv = Model.RingUV(rows, sides, row.GetProperty("v").Deserialize<double[]>());
        Assert.Equal(row.GetProperty("quads").GetArrayLength(), quads.Length);
        Assert.Equal(row.GetProperty("tri").GetArrayLength(), tri.Length);
        Assert.Equal(row.GetProperty("uv").GetArrayLength(), uv.Length);
        for (int i = 0; i < quads.Length; i++)
            for (int j = 0; j < 4; j++)
                Same(quads[i][j], row.GetProperty("quads")[i][j], "ring face");
        for (int i = 0; i < tri.Length; i++)
            for (int j = 0; j < 3; j++)
                Same(tri[i][j], row.GetProperty("tri")[i][j], "triangle");
        for (int i = 0; i < uv.Length; i++)
        {
            Same(uv[i].U, row.GetProperty("uv")[i][0], "ring u");
            Same(uv[i].V, row.GetProperty("uv")[i][1], "ring v");
        }
    }

    [Fact]
    public void AnchorsUseTheLastMatchingLineAndCaptureTheCurrentTime()
    {
        JsonArray lines = [new JsonObject { ["id"] = "x", ["start"] = 7 }, new JsonObject { ["id"] = "x", ["start"] = 31 }];
        var mark = Motion.Anchored(lines);
        lines[1]!["start"] = 53;
        Assert.Equal(31, mark("x"));
        Assert.Equal(29, mark("x", -2));
        Assert.Equal(.5, Motion.Ease(23, 15, "x", id => mark(id)));
        Assert.Throws<KeyNotFoundException>(() => mark("unknown"));
        Assert.Throws<DivideByZeroException>(() => Motion.Ease(1, 2, 2));
        Assert.Throws<DivideByZeroException>(() => Motion.Pulse(4, 1, 0));
    }

    [Fact]
    public void VectorsAndMatricesKeepTheSameLayoutInJsonAndNativeBuffers()
    {
        Mat m = new(1, 2, 3, 4, 5, 6, 7, 8, 9);
        const string text = "[[1,2,3],[4,5,6],[7,8,9]]";
        Assert.Equal(text, JsonSerializer.Serialize(m));
        Assert.Equal(m, JsonSerializer.Deserialize<Mat>(text));
        Assert.Equal(m, Mat.From(JsonNode.Parse(text)));
        Assert.Equal(m, Mat.From(m.ToJson()));
        Assert.Equal(new Vec(2, 5, 8), m.Col(1));
        Assert.Equal(m.Transpose().Row(2), m.Col(2));
        Assert.Equal("[1, 2, 3]", m.Row(0).ToString());
        Assert.Equal(9 * sizeof(double), Marshal.SizeOf<Mat>());
        Assert.Equal(3 * sizeof(double), Marshal.SizeOf<Vec>());
        Assert.Equal(3 * sizeof(long), Marshal.SizeOf<Face>());
        Assert.Equal(2 * sizeof(double), Marshal.SizeOf<UV>());
        Assert.Equal(m.ToArray().SelectMany(r => r), MemoryMarshal.Cast<Mat, double>([m]).ToArray());
        Assert.Throws<JsonException>(() => JsonSerializer.Deserialize<Vec>("[1,2]"));
        Assert.Throws<JsonException>(() => JsonSerializer.Deserialize<Mat>("[[1,2,3]]"));
        Assert.Throws<FormatException>(() => Model.Col("ff539g"));
    }

    [Fact]
    public void KeyframesAndFittedBonesRetainDifferentHalfTurnRules()
    {
        Mat turn = new(1, 0, 0, 0, -1, 0, 0, 0, -1);
        Assert.False(Rotation.Slerp(Mat.Identity, turn, .5).IsFinite);
        Assert.True(Rotation.Spherical(Mat.Identity, turn, .5).IsFinite);
        Assert.Equal(Mat.Identity, Rotation.Slerp(Mat.Identity, Model.Rx(.00001), 1));
        Assert.Equal(Math.PI, Rotation.TwistAbout(turn, Vec.UnitX));
        Assert.True((Rotation.Between(Vec.UnitX, -Vec.UnitX) * Vec.UnitX + Vec.UnitX).Length < 1e-14);
        Assert.Throws<ArgumentException>(() => Rotation.Spherical(-Mat.Identity, Mat.Identity, .5));
    }
}
