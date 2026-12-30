using System.Text.Json.Nodes;
using SkiaSharp;

namespace Gia;

/// Save a posed early cast member as a static GLB, with compact vertex groups and embedded paintings.
public static class StageSnapshot
{
    static byte[] Texture(RawMap map)
    {
        var rgba = StageMaps.Rgba(map);
        using var pixels = new SKBitmap(new SKImageInfo(map.Width, map.Height, SKColorType.Rgba8888, SKAlphaType.Unpremul));
        rgba.CopyTo(pixels.GetPixelSpan());
        using var png = pixels.Encode(SKEncodedImageFormat.Png, 100);
        return png.ToArray();
    }

    static GlbPrimitive Compact(BatchPart part, int material)
    {
        var (v, indices) = part;
        var used = indices.Distinct().Order().ToArray();
        var p = new Vec[used.Length];
        var n = new Vec[used.Length];
        var uv = new UV[used.Length];
        var color = new float[4 * used.Length];
        var inverse = new int[v.Length / 11];
        for (int i = 0; i < used.Length; i++)
        {
            inverse[used[i]] = i;
            int j = used[i] * 11;
            p[i] = new(v[j], v[j+1], v[j+2]);
            float x = v[j+3], y = v[j+4], z = v[j+5];
            float norm = MathF.Sqrt(x*x + y*y + z*z) + 1e-10f;
            n[i] = new(x/norm, y/norm, z/norm);
            if (n[i].Length < .8) n[i] = Vec.UnitY;
            uv[i] = new(v[j+6], v[j+7]);
            for (int k = 0; k < 3; k++) color[4*i+k] = MathF.Pow(Math.Clamp(v[j+8+k], 0, 1), 2.2f);
            color[4*i+3] = 1;
        }
        var faces = new Face[indices.Length / 3];
        for (int i = 0; i < faces.Length; i++) faces[i] = new(inverse[indices[3*i]], inverse[indices[3*i+1]], inverse[indices[3*i+2]]);
        return new(p, n, faces, material, uv, Colours: color);
    }

    static (byte[] Bytes, int Count) Build(Batch batch, string name, IReadOnlyDictionary<string, RawMap>? maps)
    {
        var writer = new GlbWriter();
        var doc = writer.Document;
        List<GlbPrimitive> shapes = [];
        int triangles = 0;
        foreach (var ((texture, mode), part) in batch.Pack())
        {
            int? image = null;
            if (texture.Length > 0)
            {
                if ((maps == null || !maps.TryGetValue(texture, out var map)) && !StageMaps.Shared.TryGetValue(texture, out map))
                    throw new Failure($"Missing early painting {texture}.");
                image = writer.AddTexture(Texture(map), texture);
            }
            int material = writer.Material($"{(texture.Length == 0 ? "color" : texture)}_{mode}", [1,1,1,1], image);
            if (texture.EndsWith("print", StringComparison.Ordinal)) doc.A("materials")[material].Obj()["alphaMode"] = "MASK";
            var shape = Compact(part, material);
            shapes.Add(shape);
            triangles += shape.Faces.Length;
        }
        int mesh = writer.Mesh(name, shapes);
        doc["nodes"] = new JsonArray(Data.Object(new { name, mesh }));
        doc.A("scenes")[0].Obj()["nodes"] = new JsonArray(0);
        doc.Remove("skins");
        doc.Remove("animations");
        return (writer.Encode(), triangles);
    }

    public static byte[] Encode(Batch batch, string name, IReadOnlyDictionary<string, RawMap>? maps = null) =>
        Build(batch, name, maps).Bytes;

    public static int Export(Batch batch, string name, string root, IReadOnlyDictionary<string, RawMap>? maps = null, bool replace = false)
    {
        if (string.IsNullOrWhiteSpace(name) || name is "." or ".." || Path.GetFileName(name) != name || name.Contains('\\') || name.Any(char.IsControl))
            throw Failure.Refuse("Give the cast snapshot a single filename stem.");
        string directory = Files.Inside(Program.Home, root);
        string path = Files.Inside(Program.Home, directory, name + ".glb");
        if (!replace && File.Exists(path)) throw Failure.Refuse($"The snapshot {path} already exists.");
        var (bytes, count) = Build(batch, name, maps);
        Directory.CreateDirectory(directory);
        string temp = Files.Inside(Program.Home, directory, "." + Path.GetRandomFileName());
        try
        {
            using (var stream = new FileStream(temp, FileMode.CreateNew, FileAccess.Write, FileShare.None)) stream.Write(bytes);
            var copy = Glb.Read(temp).Document;
            int written = copy.A("meshes")[0].Obj().A("primitives").Sum(row => copy.A("accessors")[row.Obj().I("indices")].Obj().I("count") / 3);
            if (written != count) throw new InvalidDataException("The cast snapshot lost triangles.");
            File.Move(temp, Files.Inside(Program.Home, path), replace);
        }
        finally { File.Delete(temp); }
        return count;
    }
}
