using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text.Json.Nodes;

namespace Gia.Tests;

public class ArtTests
{
    static string Folder => Path.Combine(Program.Home, ".golden", "Paint");

    [Fact]
    public void ReadValuesWithAndWithoutStridesAndPatches()
    {
        var scene = new Glb(Data.Object(new {
            bufferViews = new object[] {
                new { byteLength = 8, byteStride = 4 },
                new { byteOffset = 8, byteLength = 1 },
                new { byteOffset = 9, byteLength = 2 }
            },
            accessors = new object[] {
                new { bufferView = 0, byteOffset = 1, count = 2, componentType = 5120, type = "VEC2" },
                new { count = 2, componentType = 5121, type = "VEC2", sparse = new {
                    count = 1, indices = new { bufferView = 1, componentType = 5121 }, values = new { bufferView = 2 }
                } }
            }
        }), [0,4,255,0,0,8,7,0,1,9,10]);
        Assert.Equal([new UV(4,-1),new UV(8,7)],scene.UVs(0));
        Assert.Equal([default(UV),new UV(9,10)],scene.UVs(1));
        scene.Binary[8] = 2;
        Assert.Throws<InvalidDataException>(() => scene.UVs(1));
        Assert.Throws<InvalidDataException>(() => Glb.Parse("glTF"u8));
        scene.Document["bufferViews"]![0]!["byteLength"] = 10000;
        Assert.Throws<InvalidDataException>(() => scene.Accessor(0));
    }

    [Fact]
    public void TextureUploadFlipsTheRowsAndReservesHalfTheRangeForHighlights()
    {
        var texture = new PaintMap(2,2,[0,1,-1,3],1);
        Assert.Equal(new byte[]{0,255,0,128},Art.Pixels(texture));
        Assert.Equal([.25f,.5f,.75f],(texture.Crop(1,0,1,1)*new Vec(.25,.5,.75)).Data);
        Assert.Equal(.75f,Art.Size(texture,1).Data.Single());
        Assert.Throws<ArgumentException>(() => new PaintMap(1,1,[1]));
        Assert.Throws<ArgumentException>(() => texture.Crop(1,0,2,1));
        Assert.Throws<InvalidDataException>(() => Art.Decode([1,2,3,4]));
    }

    [Fact]
    public void SeedAndDrawingOrderPinTheWholeLibrary()
    {
        var images = Maps.Study();
        Assert.Equal(15,images.Count);
        Assert.Equal("a4bf06d94a5dd80d1a44d80e7ecc58227cf968e7858a04444adbceb133b0d0f9",
            Convert.ToHexStringLower(SHA256.HashData(Art.Pixels(images["grain"]))));
        Assert.Equal(162,images["plaster"].Width);
    }

    [ArchiveFact]
    public void ReadEveryAttributeFromTheActorsCarAndPistol()
    {
        var expected = Files.Load(Path.Combine(Folder,"geometry.json")).Obj();
        Assert.Equal(8, expected.Count);
        foreach (var (name,digest) in expected)
        {
            var glb = Glb.Read(Path.Combine(Program.Home,name));
            using var hash = IncrementalHash.CreateHash(HashAlgorithmName.SHA256);
            var accessors = glb.Document.A("accessors");
            for (int i = 0; i < accessors.Count; i++)
            {
                var acc = accessors[i].Obj();
                if (acc.ContainsKey("sparse") || !acc.ContainsKey("bufferView")) continue;
                foreach (var row in glb.Accessor(i)) hash.AppendData(MemoryMarshal.AsBytes(row.AsSpan()));
            }
            Assert.Equal(digest.Str(),Convert.ToHexStringLower(hash.GetHashAndReset()));
        }
    }

    [ArchiveFact]
    public void OriginalPaintingsAndEveryResizePath()
    {
        var maps = Maps.Study();
        var rng = new Rng(31337);
        int index = 0;
        foreach (var (w,h) in new[]{(9,4),(24,12),(12,14),(12,10),(3,7),(17,18),(1,1),(9,42),(36,70)})
        {
            var values = rng.StandardNormalFloat(28*36*3);
            maps["size"+index] = Art.Size(new(36,28,values),w,h);
            maps["spread"+index] = Art.Spread(new(36,28,values.Where((_,i) => i%3 == 0).ToArray(),1),w,h);
            index++;
        }
        var reference = Files.Load(Path.Combine(Folder,"maps.json")).Obj();
        Assert.Equal(reference.Count,maps.Count);
        var log = new List<string>();
        int bad = 0;
        foreach (var (name,image) in maps)
        {
            var expected = MemoryMarshal.Cast<byte,float>(File.ReadAllBytes(Path.Combine(Folder,name+".f32")));
            var pixels = File.ReadAllBytes(Path.Combine(Folder,name+".rgb"));
            var data = Art.Pixels(image);
            Assert.Equal(expected.Length,data.Length);
            int changed = 0, texels = 0;
            float largest = 0;
            for (int i = 0; i < data.Length; i++)
            {
                float diff = Math.Abs(expected[i]-image.Data[i]);
                if (diff != 0) changed++;
                largest = Math.Max(largest,diff);
                if (pixels[i] != data[i]) texels++;
            }
            log.Add($"{name} {data.Length} {changed} {largest:R} {texels}");
            if (texels != 0 || changed != 0) bad++;
        }
        File.WriteAllLines(Path.Combine(Folder,"comparisons.txt"),log);
        Assert.Equal(0,bad);
    }
}
