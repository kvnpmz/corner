using System.Text.Json.Nodes;

namespace Gia;

public static partial class MarvPistol
{
    readonly record struct Transform(Vec Position, Mat Linear);
    sealed record Part(Transform[] Transforms, Vec[][] Points, Vec[][] Normals, Face[] Faces, UV[] Map,
                       string Texture, Vec Tint, int Tag);
    sealed record Clip(Part[] Parts, Transform[] Muzzle);

    static Clip Load(string asset, int count, int rate)
    {
        var glb = Glb.Read(Path.Combine(Program.Home, asset));
        var doc = glb.Document;
        Dictionary<(int Node, string Key), double[][]> tracks = [];
        foreach (var animation in doc.A("animations"))
        {
            var samplers = animation.Obj().A("samplers");
            foreach (var channel in animation.Obj().A("channels"))
            {
                var sampler = samplers[channel.Obj()["sampler"].Int()].Obj();
                var times = glb.Accessor(sampler["input"].Int());
                if (times.Length != count || times.Where((time, i) =>
                    Math.Abs(time[0] - i / (double)rate) > 1e-8 + 1e-5 * (i / (double)rate)).Any())
                    throw new InvalidDataException($"{asset} requires uniformly sampled channels at {rate} fps.");
                var target = channel.Obj().O("target");
                var values = glb.Accessor(sampler["output"].Int());
                var rows = values.Length == count ? values : values.SelectMany(r => r).Chunk(values.Length * values[0].Length / count).ToArray();
                if (rows.Length != count) throw new InvalidDataException("Invalid pistol animation track.");
                tracks[(target["node"].Int(), target.S("path"))] = rows;
            }
        }

        List<Part> parts = [];
        Transform[] muzzle = [];
        var scene = doc.A("scenes")[doc.I("scene")].Obj();
        foreach (var root in scene.A("nodes")) Visit(root.Int(), null);
        if (asset == Take && muzzle.Length != count) throw new InvalidDataException("Missing muzzle track.");
        return new(parts.ToArray(), muzzle);

        void Visit(int index, Transform[]? parent)
        {
            var node = doc.A("nodes")[index].Obj();
            double[][] Track(string key, double[] fallback) =>
                tracks.TryGetValue((index, key), out var track) ? track :
                    Enumerable.Repeat(node[key]?.Doubles() ?? fallback, count).ToArray();

            var translation = Track("translation", [0, 0, 0]);
            var rotation = Track("rotation", [0, 0, 0, 1]);
            var scale = Track("scale", [1, 1, 1]);
            var transforms = new Transform[count];
            for (int i = 0; i < count; i++)
            {
                var q = rotation[i];
                var r = Rotation.FromQuaternion(q[0], q[1], q[2], q[3]);
                var s = new Vec(scale[i]);
                var basis = new Mat(r.R0 * s, r.R1 * s, r.R2 * s);
                Vec pos = new(translation[i]);
                if (parent != null)
                {
                    pos = parent[i].Linear.TransformRow(pos) + parent[i].Position;
                    basis = parent[i].Linear * basis;
                }
                transforms[i] = new(pos, basis);
            }
            if (node.S("name") == "Muzzle flash") muzzle = transforms;
            foreach (var child in node.A("children")) Visit(child.Int(), transforms);
            if (node["mesh"] is not { } mesh) return;
            foreach (var entry in doc.A("meshes")[mesh.Int()].Obj().A("primitives"))
            {
                var prim = entry.Obj();
                var attrs = prim.O("attributes");
                Vec[][] Attribute(string key)
                {
                    var points = glb.Points(attrs[key].Int());
                    if (prim["targets"] is not JsonArray targets) return [points];
                    var deltas = targets.Select(t => glb.Points(t.Obj()[key].Int())).ToArray();
                    return Morph(points, deltas, tracks[(index, "weights")]);
                }

                var material = doc.A("materials")[prim["material"].Int()].Obj();
                var texture = material.O("pbrMetallicRoughness").O("baseColorTexture")["index"].Int();
                var image = doc.A("textures")[texture].Obj()["source"].Int();
                string name = doc.A("images")[image].Obj().S("name");
                var map = glb.UVs(attrs["TEXCOORD_0"].Int());
                for (int j = 0; j < map.Length; j++) map[j] = map[j] with { V = 1f - (float)map[j].V };
                int tag = name switch { "marv_hand" => 5, "midnight" or "linen" => 2, "burst" => -1, _ => 8 };
                Vec tint = material.S("name") == "Horn" ? new(.58, .44, .51) : Vec.One;
                if (tag == -1)
                {
                    double strength = material.O("extensions").O("KHR_materials_emissive_strength").N("emissiveStrength");
                    tint = new Vec(1.38, 1.08, .89) * Math.Sqrt(strength / 1.68);
                }
                parts.Add(new(transforms, Attribute("POSITION"), Attribute("NORMAL"),
                              glb.Faces(prim["indices"].Int()), map, Prefix + name, tint, tag));
            }
        }
    }

    static Vec[][] Morph(Vec[] basis, Vec[][] deltas, double[][] weights)
    {
        var result = new Vec[weights.Length][];
        for (int t = 0; t < result.Length; t++)
        {
            var row = result[t] = new Vec[basis.Length];
            if (weights[t].Length != deltas.Length) throw new InvalidDataException("Wrong number of morph targets.");
            for (int i = 0; i < row.Length; i++)
            {
                float x = 0, y = 0, z = 0;
                for (int j = 0; j < deltas.Length; j++)
                {
                    float weight = (float)weights[t][j];
                    var d = deltas[j][i];
                    x = MathF.FusedMultiplyAdd(weight, (float)d.X, x);
                    y = MathF.FusedMultiplyAdd(weight, (float)d.Y, y);
                    z = MathF.FusedMultiplyAdd(weight, (float)d.Z, z);
                }
                row[i] = new((float)basis[i].X + x, (float)basis[i].Y + y, (float)basis[i].Z + z);
            }
        }
        return result;
    }
}
