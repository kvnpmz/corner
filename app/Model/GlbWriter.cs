using System.Runtime.InteropServices;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace Gia;

public sealed record GlbPrimitive(Vec[] Positions, Vec[] Normals, Face[] Faces, int Material, UV[]? Texture = null,
                                  byte[]? Joints = null, float[]? Weights = null, float[]? Colours = null);

/// Compose a cast, its textures and skin weights without duplicating shared material definitions.
public sealed class GlbWriter
{
    readonly MemoryStream binary = new();
    public JsonObject Document { get; } = Data.Object(new
    {
        asset = new { version = "2.0", generator = "GIA" },
        scenes = new[]{new { nodes = Array.Empty<int>() }}, scene = 0,
        nodes = new JsonArray(), meshes = new JsonArray(), materials = new JsonArray(),
        accessors = new JsonArray(), bufferViews = new JsonArray(), buffers = new JsonArray(),
        skins = new JsonArray(), animations = new JsonArray(), samplers = new JsonArray(),
        images = new JsonArray(), textures = new JsonArray()
    });

    int Append(string group, object value)
    {
        var items = Document[group].Arr();
        items.Add(Data.Node(value));
        return items.Count-1;
    }

    int Store(ReadOnlySpan<byte> bytes, int? target = null)
    {
        var view = Data.Object(new { buffer = 0, byteOffset = checked((int)binary.Position), byteLength = bytes.Length });
        if (target is not null) view["target"] = target;
        binary.Write(bytes);
        while (binary.Position%4 != 0) binary.WriteByte(0);
        return Append("bufferViews",view);
    }

    public int Attribute<T>(T[] data, int columns, bool bounds = false, int? target = null) where T : unmanaged
    {
        int code = typeof(T) == typeof(byte) ? 5121 : typeof(T) == typeof(sbyte) ? 5120 :
            typeof(T) == typeof(short) ? 5122 : typeof(T) == typeof(ushort) ? 5123 :
            typeof(T) == typeof(uint) ? 5125 : typeof(T) == typeof(float) ? 5126 :
            throw new ArgumentException("Unknown component type");
        string type = columns switch { 1 => "SCALAR", 2 => "VEC2", 3 => "VEC3", 4 => "VEC4", 16 => "MAT4",
            _ => throw new ArgumentException("Unknown attribute shape") };
        if (data.Length == 0 || data.Length%columns != 0) throw new InvalidDataException("Supply complete attribute rows");
        var entry = Data.Object(new { bufferView = Store(MemoryMarshal.AsBytes(data.AsSpan()),target),
            componentType = code, count = data.Length/columns, type });
        if (bounds)
        {
            var low = Enumerable.Repeat(double.PositiveInfinity,columns).ToArray();
            var high = Enumerable.Repeat(double.NegativeInfinity,columns).ToArray();
            for (int i = 0; i < data.Length; i++)
            {
                double value = Convert.ToDouble(data[i]);
                int j = i%columns;
                low[j] = Math.Min(low[j],value);
                high[j] = Math.Max(high[j],value);
            }
            entry["min"] = Data.Array(low);
            entry["max"] = Data.Array(high);
        }
        return Append("accessors",entry);
    }

    public int AddTexture(byte[] png, string name)
    {
        int source = Append("images",new { bufferView = Store(png), mimeType = "image/png", name });
        int sampler = Append("samplers",new { magFilter = 9728, minFilter = 9728, wrapS = 10497, wrapT = 10497 });
        return Append("textures",new { source,sampler });
    }

    public int Material(string name, double[] rgba, int? texture = null)
    {
        if (rgba.Length != 4) throw new ArgumentException("Expected RGBA");
        var pbrMetallicRoughness = Data.Object(new { baseColorFactor = rgba, metallicFactor = 0.0, roughnessFactor = 1.0 });
        if (texture is not null) pbrMetallicRoughness["baseColorTexture"] = Data.Object(new { index = texture });
        return Append("materials",new { name, doubleSided = true, pbrMetallicRoughness });
    }

    public int Mesh(string name, IEnumerable<GlbPrimitive> parts)
    {
        var primitives = new JsonArray();
        foreach (var p in parts)
        {
            int n = p.Positions.Length;
            if (p.Normals.Length != n || p.Texture != null && p.Texture.Length != n ||
                (p.Joints == null) != (p.Weights == null) || p.Joints != null && (p.Joints.Length != 4*n || p.Weights!.Length != 4*n) ||
                p.Colours != null && p.Colours.Length != 4*n)
                throw new InvalidDataException("Inconsistent mesh attributes");
            int Vector(Vec[] vectors, bool bounds) => Attribute(Array.ConvertAll(MemoryMarshal.Cast<Vec,double>(vectors.AsSpan()).ToArray(),
                x => (float)x),3,bounds,34962);
            var attrs = new JsonObject { ["POSITION"] = Vector(p.Positions,true), ["NORMAL"] = Vector(p.Normals,false) };
            if (p.Texture != null) attrs["TEXCOORD_0"] = Attribute(Array.ConvertAll(
                MemoryMarshal.Cast<UV,double>(p.Texture.AsSpan()).ToArray(),x => (float)x),2,target:34962);
            if (p.Joints != null)
            {
                attrs["JOINTS_0"] = Attribute(p.Joints,4,target:34962);
                attrs["WEIGHTS_0"] = Attribute(p.Weights!,4,target:34962);
            }
            if (p.Colours != null) attrs["COLOR_0"] = Attribute(p.Colours,4,target:34962);
            var indices = Array.ConvertAll(MemoryMarshal.Cast<Face,long>(p.Faces.AsSpan()).ToArray(), x =>
                x >= 0 && x < n ? (uint)x : throw new InvalidDataException("Triangle index outside vertex array"));
            primitives.Add(Data.Object(new { attributes = attrs,indices = Attribute(indices,1,target:34963),material = p.Material,mode = 4 }));
        }
        return Append("meshes",new { name,primitives });
    }

    /// Encode the scene and buffer as four-byte-aligned chunks.
    public byte[] Encode()
    {
        Document["buffers"] = Data.Array(new[]{new { byteLength = binary.Length }});
        var header = JsonSerializer.SerializeToUtf8Bytes(Document);
        int n = (header.Length+3)&~3;
        using var stream = new MemoryStream();
        using var output = new BinaryWriter(stream,Encoding.UTF8,true);
        output.Write("glTF"u8);
        output.Write(2);
        output.Write(checked(28+n+(int)binary.Length));
        output.Write(n);
        output.Write("JSON"u8);
        output.Write(header);
        for (int i = header.Length; i < n; i++) output.Write((byte)32);
        output.Write((int)binary.Length);
        output.Write("BIN\0"u8);
        output.Write(binary.GetBuffer(),0,(int)binary.Length);
        return stream.ToArray();
    }

    public int Save(string path)
    {
        byte[] data = Encode();
        File.WriteAllBytes(path,data);
        return data.Length;
    }
}
