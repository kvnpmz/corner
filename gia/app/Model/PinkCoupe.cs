using System.Text.Json.Nodes;
using static Gia.Model;

namespace Gia;

/// The verified pink coupe. Local +Z follows the nose and +X is its left side.
public static class PinkCoupe
{
    public static string Folder => Path.Combine(Program.Home, "library", "vehicles", "pink_coupe", "v1");
    public static readonly string[] Samplers = ["key", "coupeView"];
    public static string Paint => Source("coupe") + Source("actors");
    static string Source(string name) => File.ReadAllText(Path.Combine(Folder, name + ".glsl"));
    static readonly JsonObject rig = Files.Load(Path.Combine(Folder, "rig.json")).Obj();

    public sealed record Joint(string File, string Name, Vec Pivot);
    static readonly Dictionary<string, Joint> joints = rig.O("parts").ToDictionary(item => item.Key, item =>
    {
        var row = item.Value.Obj();
        return new Joint(row.S("file"), row.S("joint"), Vec.From(row["pivot"]));
    });
    public static string[] Parts => [.. joints.Keys];
    public static Joint Part(string name) => joints[name];
    public static double SteeringTilt { get; } = rig.N("steering_tilt");

    sealed record Rider(Vec Anchor, Dictionary<string, string> Bind);
    static readonly Dictionary<string, Rider> riders = rig.O("actors").ToDictionary(item => item.Key, item =>
    {
        var actor = item.Value.Obj();
        return new Rider(Vec.From(actor["anchor"]), actor.O("bind").ToDictionary(k => k.Key, k => k.Value.Str()));
    });

    static readonly Lazy<Dictionary<string, Dictionary<string, float[]>>> exteriorParts = new(() => Load("exterior"));
    static readonly Lazy<Dictionary<string, Dictionary<string, float[]>>> cabinParts = new(() => Load("cabin"));
    static readonly Lazy<Dictionary<string, Dictionary<string, float[]>>> castParts = new(() => Load("cast"));

    static Dictionary<string, Dictionary<string, float[]>> Load(string name)
    {
        var data = new Npz(Path.Combine(Folder, name + ".npz"));
        Dictionary<string, Dictionary<string, float[]>> parts = [];
        foreach (var key in data.Keys)
        {
            int end = key.IndexOf("__", StringComparison.Ordinal);
            if (end <= 0 || data[key].Shape is not [_, Packed.Stride])
                throw new InvalidDataException($"Invalid coupe batch {key}.");
            string part = key[..end];
            if (!parts.TryGetValue(part, out var blocks)) parts.Add(part, blocks = []);
            blocks.Add(key[(end + 2)..], data[key].Singles());
        }
        return parts;
    }

    internal static Dictionary<string, float[]> Blocks(string name) =>
        Part(name).File switch
        {
            "exterior" => exteriorParts.Value[name],
            "cabin" => cabinParts.Value[name],
            "cast" => castParts.Value[name],
            _ => throw new InvalidDataException($"Missing group for coupe part {name}.")
        };

    /// Place the selected groups, optional glazing and moving parts in the current mesh frame.
    public static Mesh Draw(Mesh m, Controls controls = default, bool exterior = true, bool cabin = true,
                            bool glass = true, IEnumerable<string>? omit = null)
    {
        var hidden = omit?.ToHashSet(StringComparer.Ordinal);
        if (exterior) Group(exteriorParts.Value);
        if (cabin) Group(cabinParts.Value);
        return m;

        void Group(Dictionary<string, Dictionary<string, float[]>> parts)
        {
            foreach (var (name, batches) in parts)
            {
                if (hidden?.Contains(name) == true || !glass && name.StartsWith("glass_", StringComparison.Ordinal))
                    continue;
                var part = Part(name);
                var basis = m.Rot * controls.Rotation(part.Name);
                var origin = m.Pos + m.Rot * part.Pivot;
                foreach (var (tex, block) in batches)
                {
                    float[] vertices = Place(block, origin, basis);
                    if (name.StartsWith("wheel_", StringComparison.Ordinal) && tex == "grain")
                        FlattenTyre(vertices, m.Pos, m.Rot.Col(1));
                    m.Append(tex, vertices);
                }
            }
        }
    }

    static float[] Place(float[] block, Vec origin, Mat basis)
    {
        var v = (float[])block.Clone();
        for (int i = 0; i < v.Length; i += Packed.Stride)
        {
            var p = basis.TransformRow(new(v[i], v[i + 1], v[i + 2])) + origin;
            var n = basis.TransformRow(new(v[i + 3], v[i + 4], v[i + 5]));
            v[i] = (float)p.X;
            v[i + 1] = (float)p.Y;
            v[i + 2] = (float)p.Z;
            v[i + 3] = (float)n.X;
            v[i + 4] = (float)n.Y;
            v[i + 5] = (float)n.Z;
        }
        return v;
    }

    static void FlattenTyre(float[] vertices, Vec origin, Vec up)
    {
        for (int i = 0; i < vertices.Length; i += Packed.Stride)
        {
            if (vertices[i + 11] != 43) continue;
            Vec p = new(vertices[i], vertices[i + 1], vertices[i + 2]);
            double y = (p - origin).ColumnDot(up);
            if (y >= .006) continue;
            p -= Sat((.006 - y) / .004) * y * up;
            vertices[i] = (float)p.X;
            vertices[i + 1] = (float)p.Y;
            vertices[i + 2] = (float)p.Z;
        }
    }

    public static Mesh Make(Controls controls = default, bool exterior = true, bool cabin = true, bool glass = true,
                            IEnumerable<string>? omit = null) => Draw(new Mesh(), controls, exterior, cabin, glass, omit);

    /// Return one car layer followed by the requested occupants with their own bindings.
    public static Layer[] Layers(Controls controls = default, string cast = "GM", Vec pos = default, Mat? rot = null,
                                 bool exterior = true, bool cabin = true, bool glass = true, IEnumerable<string>? omit = null)
    {
        var basis = rot ?? Mat.Identity;
        var m = new Mesh();
        using (m.At(pos, basis)) Draw(m, controls, exterior, cabin, glass, omit);
        var result = new Layer[cast.Length + 1];
        result[0] = new(m.Pack(), Uniforms: new() { ["cabin"] = 0, ["coupeTransmission"] = 0.0 });
        for (int i = 0; i < cast.Length; i++)
        {
            string key = cast[i].ToString();
            var actor = riders[key];
            var packed = castParts.Value[key].ToDictionary(k => k.Key, k => Place(k.Value, pos, basis));
            result[i + 1] = new(packed, new(actor.Bind), new()
            {
                ["anchor"] = pos + basis * actor.Anchor, ["speech"] = 0.0,
                ["artist"] = "MG".IndexOf(cast[i]), ["cabin"] = 2
            });
        }
        return result;
    }

    /// Assemble the original coupe paint and seated-cast shader hook.
    public static string Shader(bool studio = false) =>
        Paint + (studio ? Source("studio") : "") +
        "\nint episode(int id,inout vec3 c,vec3 n,vec3 v,vec3 loc){\n" +
        (studio ? "    if(id<=-40)return promenade(id,c,n,v);\n" : "") +
        "\n    if(id>=40 && id<=59)return coupePaint(id,c,n,v);\n" +
        "    if(id>=10 && id<30)return seated(id,c,n,v,loc);\n    return 0;\n}\n";

    /// Read the already quantized maps with their original top row first.
    public static Dictionary<string, RawMap> Maps()
    {
        var data = new Npz(Path.Combine(Folder, "maps.npz"));
        Dictionary<string, RawMap> maps = [];
        foreach (var name in data.Keys)
        {
            var map = data[name];
            if (map.Dtype != "|u1" || map.Shape is not [int height, int width, int channels])
                throw new InvalidDataException($"Invalid coupe map {name}.");
            maps.Add(name, new(width, height, map.Bytes(), channels));
        }
        return maps;
    }
}
