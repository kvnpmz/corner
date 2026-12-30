using System.Security.Cryptography;

namespace Gia.Tests;

public sealed class StageTests
{
    [Fact]
    public void PaintedLocksClothAndTransparentLettersKeepTheirOriginalPixels()
    {
        var maps = StageMaps.Shared;
        Assert.Equal(11, maps.Count);
        string Digest(string key) => Convert.ToHexStringLower(SHA256.HashData(maps[key].Data));
        Assert.Equal("24f8e5cbb45029b9113cb86587f15bbd1f775ad43c3ad7667d202e106534ca12", Digest("Mhair"));
        Assert.Equal("bdc393d666edb1ffcc77ab06808834f8e032784aee7570f00148680ca6bf4c56", Digest("Ghair"));
        Assert.Equal("f4af897cfccf4f386c7a228caff1b05b4799d6aa930f896db0155d9d84d17c17", Digest("Dhair"));
        Assert.Equal("ea42151a605d5f6f209c77e30a9e2f11597588f0398b8ad4eff65a52ed60a9f1", Digest("Mprint"));
        Assert.Equal("1d07c3a4c0855a583915257e250034f389311a7d6ea92bb6d672dd88da042f2b", Digest("Gprint"));
        Assert.Equal("80d2028d7ab3d5a7142c66d92016ddad9d2f19a54ffcdeca1dcd90b1b259a13d", Digest("hide"));
        Assert.Equal("5bdee13274e103ef09ae72c13c8f7a6a9d33a36cc560f7380b3d04e4167a44b6", Digest("twill"));
        Assert.Equal("4554fb1be3aeb5b8b6030f5d763b86685725996f0be2fbc31788eb39422a184a", Digest("seat"));
        Assert.Equal("122845cdd2437367f8d0b98fc0e60da8fcfc4439c6762db46dbcd6e3711d38b2", Digest("tee"));
        Assert.Equal("b2cb1bea93cacc981e87c284eb285f6fd4669ea1f9e85414ef4c31d851e69465", Digest("road"));
    }

    [Fact]
    public void PortraitKeepsTheFirstStageLightingAndFraming()
    {
        var (batch, maps) = Players.Specimen("M");
        var pixels = Stage.Portrait(batch, maps);
        Assert.Equal(288*512*3, pixels.Length);
        void Patch(int left, int top, int right, int bottom, Vec color)
        {
            Vec sum = default;
            for (int y = top; y < bottom; y++)
                for (int x = left; x < right; x++)
                {
                    int i = 3 * (y*288+x);
                    sum += new Vec(pixels[i], pixels[i+1], pixels[i+2]);
                }
            var actual = sum / ((right-left) * (bottom-top));
            Assert.InRange((actual - color).Length, 0, 3);
        }
        Patch(0, 0, 288, 512, (106.277, 118.678, 131.723));
        Patch(104, 112, 176, 168, (168.471, 112.086, 85.061));
        Patch(90, 338, 185, 408, (42.378, 36.745, 37.130));
        Patch(127, 84, 157, 100, (58.333, 44.642, 41.671));
    }

    [Fact]
    public void FocusRetainsDepthAndTheNextPassSeesNewGeometry()
    {
        using var stage = new Stage(144, 256);
        var b = new Batch();
        b.Box((0,0,0), (.35,.35,.1), (1,0,0), m: 6);
        var behind = new Batch();
        behind.Box((0,0,-.5), (.32,.32,.15), (0,1,0), m: 6);
        stage.Start();
        stage.Terrace([(b, Vec.Zero)]);
        stage.Shadow(b, Vec.Zero);
        stage.Start();
        stage.Camera((0,0,1.4), Vec.Zero, 57);
        stage.Draw(b);
        stage.Soften(.012);
        stage.Draw(behind);
        int center = 3 * (128*144+72);
        byte[] first = stage.Read();
        Assert.InRange(first[center], 230, 255);
        Assert.InRange(first[center+1], 0, 12);
        b.Box((0,0,.35), (.23,.23,.1), (0,0,1), m: 6);
        stage.Draw(b);
        byte[] second = stage.Read();
        Assert.InRange(second[center+2], 230, 255);
        Assert.InRange(second[center], 0, 12);
        stage.Release(b);
    }

    [Fact]
    public void SnapshotCompactsReferencedPointsEmbedsAlphaAndRejectsLinkedDestinations()
    {
        string home = Environment.GetEnvironmentVariable("GIA_ROOT")!;
        string folder = Files.Inside(home, ".build", "tmp", Path.GetRandomFileName());
        Directory.CreateDirectory(folder);
        try
        {
            var b = new Batch();
            b.Add([Vec.Zero, (99,99,99), Vec.UnitX, Vec.UnitY], [Vec.Zero, Vec.Zero, Vec.UnitZ, Vec.UnitZ],
                [default, default, (1,0), (0,1)], [new Face(0,2,3)], (.25,1,1.8), "testprint");
            Dictionary<string, RawMap> maps = new() { ["testprint"] = new(1,1,[32,34,36,100],4) };
            Assert.Equal(1, StageSnapshot.Export(b, "portrait", folder, maps));
            var file = Glb.Read(Path.Combine(folder, "portrait.glb"));
            var j = file.Document;
            Assert.Equal("MASK", j.A("materials")[0].Obj().S("alphaMode"));
            Assert.False(j.ContainsKey("skins"));
            var primitive = j.A("meshes")[0].Obj().A("primitives")[0].Obj();
            var a = primitive.O("attributes");
            Assert.Equal(new[] { Vec.Zero, Vec.UnitX, Vec.UnitY }, file.Points(a.I("POSITION")));
            Assert.Equal(Vec.UnitY, file.Points(a.I("NORMAL"))[0]);
            Assert.Equal(1, file.Accessor(a.I("COLOR_0"))[0][2]);
            Assert.Equal(new Face(0,1,2), Assert.Single(file.Faces(primitive.I("indices"))));
            Assert.Throws<Failure>(() => StageSnapshot.Export(b, "portrait", folder, maps));
            Assert.Throws<Failure>(() => StageSnapshot.Export(b, "../bad", folder, maps));
            string link = Path.Combine(folder, "link");
            Directory.CreateSymbolicLink(link, folder);
            Assert.Throws<Failure>(() => StageSnapshot.Export(b, "copy", link, maps));
            Assert.False(File.Exists(Path.Combine(folder, "copy.glb")));
        }
        finally { Directory.Delete(folder, true); }
    }
}
