using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;

namespace Gia;

public sealed record FigureMaps(Dictionary<string, PaintMap> Library, Dictionary<string, RawMap> Plain)
{
    public bool Reused { get; init; }
}

public static partial class Ensemble
{
    static readonly Lock MaterialLock = new();
    static string? lastAssets;

    static FigureMaps Paint(Figure[] actors)
    {
        var library = Maps.Study();
        Dictionary<string, RawMap> plain = new(StringComparer.Ordinal);
        Painter shared = new(1500);
        library["tie"] = Suit.Tie(shared);
        library["paper"] = Suit.Paper(shared);
        foreach (var actor in actors)
        {
            if (actor.Adapter == "study") continue;
            string key = actor.Key;
            bool women = actor.Design.Dress;
            bool gus = !women && actor.Design.Face == 11;
            int seed = actor.Design.Seed ?? key switch { "M" => 1501, "G" => 1502, "C" => 1603, _ => 1604 };
            var look = actor.Adapter switch
            {
                "tux" => Formal.Tuxedo,
                "formal" when key == "M" => Formal.Dinner,
                _ when women => Formal.Duty,
                _ when gus => Suit.Gus,
                _ => Formal.Duty with { Shirt = "fffaf1", Wing = "fffaf1" }
            };
            var paint = new Painter(seed);
            library[key + "weave"] = Suit.Weave(look, paint);
            (library[key + "front"], library[key + "key"]) = Suit.Front(look, paint, new Rng(seed));
            if (gus || women)
            {
                library[key + "paint"] = Gus.Portrait(paint);
                library[key + "head"] = Gus.HeadMap(new Rng(seed + (gus ? 100 : 0)));
                var locks = Gus.Locks(paint);
                if (women) locks *= key == "C" ? new Vec(.48,.26,.26) : new Vec(.18,.14,.22);
                if (actor.Design.LocksTint is Vec tint)
                {
                    var colour = locks.Data;
                    for (int i = 0; i < colour.Length; i += 3)
                    {
                        double tone = (colour[i] + (double)colour[i+1] + colour[i+2])/3;
                        for (int c = 0; c < 3; c++) colour[i+c] = (float)(tone*tint[c]);
                    }
                }
                library[key + "locks"] = locks;
            }
            plain["eye" + key] = SeriesEyes.Eyes(women ? "D" : gus ? "G" : "M");
            if (actor.Design.Shirt) plain[key + "front"] = Shirts.Artwork(key,actor.Design.Words);
            Printed.Maps(actor, library, plain);
        }
        return new(library, plain);
    }

    static string AssetIdentity()
    {
        string[] files =
        [
            "base.png", "brushed_concrete.png", "cotton_jersey.png", "oil.png", "twill.png",
            "weathered_plank_siding.png", "white_stucco.png", "DejaVuSerif-Bold.ttf", FigureDesign.MarvHead
        ];
        return Files.Digest(string.Concat(files.Select(name => Files.Sha(Files.Inside(Program.Home, "library", "cast", name)))));
    }

    /// Reuse only complete maps for the same painter, cast and source artwork. Bypass the disk cache with reuse disabled.
    public static FigureMaps Materials(IEnumerable<Figure> figures, bool reuse = true)
    {
        var actors = figures.ToArray();
        lock (MaterialLock)
        {
            string assets = AssetIdentity();
            if (lastAssets != null && lastAssets != assets)
            {
                Maps.Refresh();
                Lettering.Refresh();
                Suit.Refresh();
                Gus.Refresh();
            }
            lastAssets = assets;
            if (!reuse || Kept.Fresh || !string.IsNullOrEmpty(Environment.GetEnvironmentVariable("GIA_REPAINT"))) return Guest.Include(Paint(actors),actors);
            string cast = Files.Digest(Data.Array(actors.Select(f => new
            {
                f.Key, f.Adapter, f.Design.Face, f.Design.Dress, f.Design.Shirt, f.Design.Seed, f.Design.Print, f.Design.Words,
                f.Design.Cloth, locks = f.Design.LocksTint?.ToJson()
            })).ToJsonString());
            string stamp = Files.Digest(assets + cast + typeof(Figure).Module.ModuleVersionId.ToString("N"));
            var path = Files.Inside(Program.Home, ".build", "cache", "cast", cast + ".maps");
            return Guest.Include(MaterialCache.Get(path, stamp, () => Paint(actors)),actors);
        }
    }
}

static class MaterialCache
{
    const int Limit = 256 * 1024 * 1024;

    internal static FigureMaps Get(string path, string stamp, Func<FigureMaps> paint)
    {
        if (File.Exists(path))
        {
            try
            {
                var maps = Load(path, stamp);
                if (maps != null) return maps with { Reused = true };
            }
            catch (Exception error) when (error is IOException or InvalidDataException or ArgumentException or FormatException or OverflowException) { }
        }
        var result = paint();
        Save(path, stamp, result);
        return result;
    }

    static FigureMaps? Load(string path, string stamp)
    {
        using var file = File.OpenRead(path);
        if (file.Length is < 64 or > Limit) return null;
        byte[] data = new byte[(int)file.Length];
        file.ReadExactly(data);
        ReadOnlySpan<byte> body = data.AsSpan(0, data.Length - 32);
        if (!SHA256.HashData(body).AsSpan().SequenceEqual(data.AsSpan(body.Length))) return null;
        using var stream = new MemoryStream(data, 0, body.Length, false);
        using var reader = new BinaryReader(stream, Encoding.UTF8, true);
        if (reader.ReadString() != stamp) return null;
        var result = new FigureMaps(new(StringComparer.Ordinal), new(StringComparer.Ordinal));
        for (int kind = 0; kind < 2; kind++)
        {
            int count = reader.ReadInt32();
            if (count is < 0 or > 4096) return null;
            for (int i = 0; i < count; i++)
            {
                string name = reader.ReadString();
                int width = reader.ReadInt32(), height = reader.ReadInt32(), channels = reader.ReadInt32();
                if (name.Length is < 1 or > 1024 || width < 1 || height < 1 || channels is < 1 or > 4) return null;
                int length = checked(width * height * channels);
                if (checked(length * (kind == 0 ? 4 : 1)) > stream.Length - stream.Position) return null;
                if (kind == 0)
                {
                    var pixels = GC.AllocateUninitializedArray<float>(length);
                    stream.ReadExactly(MemoryMarshal.AsBytes(pixels.AsSpan()));
                    result.Library.Add(name, new(width, height, pixels, channels));
                }
                else result.Plain.Add(name, new(width, height, reader.ReadBytes(length), channels));
            }
        }
        return stream.Position == stream.Length ? result : null;
    }

    static void Save(string path, string stamp, FigureMaps maps)
    {
        using var stream = new MemoryStream();
        using var writer = new BinaryWriter(stream, Encoding.UTF8, true);
        writer.Write(stamp);
        void Write(string name, int width, int height, int channels, ReadOnlySpan<byte> bytes)
        {
            writer.Write(name);
            writer.Write(width);
            writer.Write(height);
            writer.Write(channels);
            writer.Write(bytes);
        }
        writer.Write(maps.Library.Count);
        foreach (var (name, map) in maps.Library)
            Write(name, map.Width, map.Height, map.Channels, MemoryMarshal.AsBytes(map.Data.AsSpan()));
        writer.Write(maps.Plain.Count);
        foreach (var (name, map) in maps.Plain) Write(name, map.Width, map.Height, map.Channels, map.Data);
        writer.Flush();
        if (stream.Length > Limit - 32) return;
        var body = stream.GetBuffer().AsSpan(0, (int)stream.Length);
        var folder = Path.GetDirectoryName(path)!;
        Directory.CreateDirectory(folder);
        string tmp = Path.Combine(folder, "." + Path.GetRandomFileName());
        try
        {
            using (var file = new FileStream(tmp, FileMode.CreateNew, FileAccess.Write, FileShare.None))
            {
                file.Write(body);
                file.Write(SHA256.HashData(body));
            }
            File.Move(tmp, path, true);
        }
        finally { File.Delete(tmp); }
    }
}
