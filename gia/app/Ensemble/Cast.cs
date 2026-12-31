using System.Text.Json.Nodes;
using SkiaSharp;

namespace Gia;

public readonly record struct Affine(Mat R, Vec P)
{
    public static readonly Affine Identity = new(Mat.Identity, Vec.Zero);
    public Vec Apply(Vec p) => R.TransformRow(p) + P;
    public static Affine operator *(Affine a, Affine b) => new(a.R * b.R, a.Apply(b.P));
}

public sealed record LegacyPart(Vec[] Points, Vec[] Normals, UV[] UV, Face[] Faces);

/// The early cast has one joint hierarchy and a collection of independently painted skin groups.
public sealed class Cast
{
    readonly Glb glb;
    readonly Dictionary<int, (double[][] Joints, double[][] Weights)> influence = [];
    readonly Affine[] inverse;
    readonly string[] joints;
    public string Key { get; }
    public Dictionary<int, LegacyPart> Geo { get; } = [];
    public Dictionary<int, RawMap> Images { get; } = [];

    static string LegacyMarv()
    {
        string archive = Path.Combine(Program.Home, "..", "archive");
        string rig = Files.Inside(archive, "gia", "cast_sh2", "marv_legacy.glb");
        if (File.Exists(rig)) return rig;
        var settings = new Settings(Files.Inside(Program.Home, "gia.toml"));
        return Files.Inside(settings.Text("paths.corner"), "library", "cast_sh2", "marv.glb");
    }

    public Cast(string key)
    {
        Key = key;
        string file = key switch
        {
            "M" => LegacyMarv(),
            "G" => Files.Inside(Program.Home, "library", "cast_sh2", "gus.glb"),
            "D" => Files.Inside(Program.Home, "library", "cast_sh2", "destiny.glb"),
            _ => throw new Failure($"Unknown early cast member {key}. Choose M, G or D.")
        };
        glb = Glb.Read(file);
        var j = glb.Document;
        var nodes = j.A("nodes");
        foreach (var node in nodes.Select(Data.Obj))
        {
            string name = node.S("name");
            if (!node.ContainsKey("mesh") || !name.StartsWith("hero_", StringComparison.Ordinal)) continue;
            int k = name[^1] - '0';
            var primitive = j.A("meshes")[node.I("mesh")].Obj().A("primitives")[0].Obj();
            var a = primitive.O("attributes");
            Geo[k] = new(glb.Points(a.I("POSITION")), glb.Points(a.I("NORMAL")), glb.UVs(a.I("TEXCOORD_0")),
                glb.Faces(primitive.I("indices")));
            influence[k] = (glb.Accessor(a.I("JOINTS_0")), glb.Accessor(a.I("WEIGHTS_0")));
            var material = j.A("materials")[primitive.I("material")].Obj();
            var texture = (material["emissiveTexture"] ?? material.O("pbrMetallicRoughness")["baseColorTexture"]).Obj();
            int source = j.A("textures")[texture.I("index")].Obj().I("source");
            var bytes = glb.Bytes(j.A("images")[source].Obj().I("bufferView"));
            var info = SKBitmap.DecodeBounds(bytes);
            if (info.Width <= 0 || info.Height <= 0 || (long)info.Width * info.Height > 64_000_000)
                throw new InvalidDataException($"Invalid painting for {name}.");
            using var image = SKBitmap.Decode(bytes, new SKImageInfo(info.Width, info.Height, SKColorType.Rgba8888, SKAlphaType.Unpremul))
                ?? throw new InvalidDataException($"Unreadable painting for {name}.");
            Images[k] = new(info.Width, info.Height, image.GetPixelSpan().ToArray(), 4);
        }
        var skin = j.A("skins")[0].Obj();
        inverse = glb.Accessor(skin.I("inverseBindMatrices")).Select(a => new Affine(
            Mat.Columns(new Vec(a.AsSpan(0, 3)), new Vec(a.AsSpan(4, 3)), new Vec(a.AsSpan(8, 3))), new Vec(a.AsSpan(12, 3)))).ToArray();
        joints = skin.A("joints").Select(i => nodes[i.Int()].Obj().S("name")).ToArray();
    }

    /// Sample the rig's named animation and compose each joint from the stage root.
    public (Dictionary<string, Affine> Bones, Affine[] Skin) Pose(string? name = null, double seconds = 0)
    {
        var nodes = glb.Document.A("nodes");
        Dictionary<(int Node, string Path), double[]> channels = [];
        if (!string.IsNullOrEmpty(name))
        {
            var clip = glb.Document.A("animations").Select(Data.Obj).FirstOrDefault(a => a.S("name") == name)
                ?? throw new ArgumentException($"Missing animation {name}.", nameof(name));
            foreach (var channel in clip.A("channels").Select(Data.Obj))
            {
                var target = channel.O("target");
                string path = target.S("path");
                var sampler = clip.A("samplers")[channel.I("sampler")].Obj();
                var time = glb.Accessor(sampler.I("input"));
                var values = glb.Accessor(sampler.I("output"));
                int i = 0;
                while (i + 1 < time.Length && seconds >= time[i + 1][0]) i++;
                int next = Math.Min(i + 1, time.Length - 1);
                double u = next == i || seconds < time[i][0] ? i : i + (seconds - time[i][0]) / (time[next][0] - time[i][0]);
                var v = values[i];
                var w = values[next];
                int sign = path == "rotation" && v.Zip(w, (a, b) => a * b).Sum() < 0 ? -1 : 1;
                var result = new double[v.Length];
                for (int k = 0; k < result.Length; k++) result[k] = v[k] + (u - i) * (float)(sign * w[k] - v[k]);
                channels[(target.I("node"), path)] = result;
            }
        }
        Dictionary<string, Affine> bones = [];
        void Visit(int i, Affine parent)
        {
            var node = nodes[i].Obj();
            var q = channels.GetValueOrDefault((i, "rotation")) ?? node["rotation"]?.Doubles() ?? [0, 0, 0, 1];
            var p = channels.GetValueOrDefault((i, "translation")) ?? node["translation"]?.Doubles() ?? [0, 0, 0];
            var local = new Affine(Rotation.FromQuaternion(q[0], q[1], q[2], q[3]), new Vec(p));
            var current = parent * local;
            bones[node.S("name")] = current;
            foreach (var child in node.A("children")) Visit(child.Int(), current);
        }
        Visit(56, Affine.Identity);
        return (bones, joints.Select((joint, i) => bones[joint] * inverse[i]).ToArray());
    }

    public LegacyPart Deform(int k, Affine[] skin)
    {
        var (points, normals, uv, faces) = Geo[k];
        var (ids, weights) = influence[k];
        var p = new Vec[points.Length];
        var n = new Vec[p.Length];
        for (int i = 0; i < p.Length; i++)
        {
            Mat r = default;
            Vec at = default;
            for (int j = 0; j < weights[i].Length; j++)
            {
                var bone = skin[(int)ids[i][j]];
                r += bone.R * weights[i][j];
                at += bone.P * weights[i][j];
            }
            p[i] = r * points[i] + at;
            n[i] = r * normals[i];
        }
        return new(p, n, uv, faces);
    }
}
