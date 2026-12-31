using System.Security.Cryptography;

namespace Gia.Tests;

public class FigureLegacyTests
{
    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void BootstrapSeparatesMarvOnFreshAndExistingInstallations(bool upgrade)
    {
        var root = Directory.CreateTempSubdirectory("gia-cast-");
        try
        {
            string home = root.CreateSubdirectory("gia").FullName;
            string Local(string name) => Path.Combine(home, "library", name);
            string archive = Path.Combine(root.FullName, "archive/python-corner/corner/library");
            string rig = Path.Combine(root.FullName, "archive/gia/cast_sh2/marv_legacy.glb");
            const string original = "cast/renzo.npz", early = "cast_sh2/marv.glb";
            const string head = "cast/marv.npz", legacy = "legacy/cast_sh2/marv_legacy.glb";
            foreach (string file in new[] { original, early, "cast/hair.npz", "cast_sh2/gus.glb", "cast_sh2/destiny.glb" })
                Files.Write(Path.Combine(archive, file), file);
            if (upgrade)
            {
                Files.Write(Local(original), "local head");
                Files.Write(Local(early), "local rig");
            }
            ToolOutput Restore() => ProcessTool.Run("sh", [Files.Inside(Program.Home,"scripts/restore-cast.sh"), archive], home);
            Restore().Require("restore cast");
            var installed = File.GetLastWriteTimeUtc(Local(head));
            Restore().Require("restore cast");
            Assert.Equal(installed, File.GetLastWriteTimeUtc(Local(head)));
            Assert.False(File.Exists(Local(original)));
            Assert.False(File.Exists(Local(early)));
            Assert.Equal(upgrade ? "local head" : original, File.ReadAllText(Local(head)));
            Assert.False(File.Exists(Local(legacy)));
            if (upgrade) Assert.Equal("local rig", File.ReadAllText(rig));
            else Assert.False(File.Exists(rig));
            foreach (string file in new[] { "cast/hair.npz", "cast_sh2/gus.glb", "cast_sh2/destiny.glb" })
                Assert.Equal(file, File.ReadAllText(Local(file)));
            Files.Write(Local(legacy), "local rig");
            Restore().Require("archive previously relocated rig");
            Assert.False(File.Exists(Local(legacy)));
            Assert.Equal("local rig", File.ReadAllText(rig));
            Files.Write(Local(original), "conflicting head");
            Assert.NotEqual(0, Restore().Code);
            Assert.Equal("conflicting head", File.ReadAllText(Local(original)));
            Assert.Equal(upgrade ? "local head" : original, File.ReadAllText(Local(head)));
            Assert.Equal(installed, File.GetLastWriteTimeUtc(Local(head)));
            File.Delete(Local(original));
            Files.Write(Local(early), "different rig");
            Assert.NotEqual(0, Restore().Code);
            Assert.Equal("different rig", File.ReadAllText(Local(early)));
            Assert.Equal("local rig", File.ReadAllText(rig));
            Assert.Equal(early, File.ReadAllText(Path.Combine(archive, early)));
        }
        finally { root.Delete(true); }
    }

    [Theory]
    [InlineData("M", 6843, 8362, 1520, .04199758, .9975641, "d2ea534681f69580bb14a69a80518a7cc111f7fadfe4834a3a799f9b4ea852ec")]
    [InlineData("G", 6659, 8020, 1176, .02456831, .9809676, "03975dd264b086f4c7bbc62e2c338cc11a91af5ed9e2909aa32a823fd984ddb6")]
    [InlineData("D", 6996, 8848, 1508, .05207564, .9853876, "ab78c41a4454ff3bc9cd2483ad5a85ba29aaf663418b935e81e9b1a0018386ca")]
    public void FirstCastKeepsItsPaintedPortraitHairAndJacket(string key, int count, int triangles, int locks,
        double x, double ny, string digest)
    {
        var (batch, maps) = Players.Specimen(key);
        var parts = batch.Pack();
        Assert.Equal(count * 11, parts.Values.Sum(a => a.Vertices.Length));
        Assert.Equal(triangles * 3, parts.Values.Sum(a => a.Indices.Length));
        Assert.All(parts.Values, part =>
        {
            Assert.True(part.Indices.All(i => i >= 0 && i < part.Vertices.Length / 11));
            Assert.True(part.Vertices.All(float.IsFinite));
        });
        var hair = parts[(key + "hair", 3)];
        Assert.Equal(locks * 3, hair.Indices.Length);
        Assert.InRange(Math.Abs(x - hair.Vertices[0]), 0, 1e-6);
        Assert.InRange(Math.Abs(ny - hair.Vertices[4]), 0, 1e-6);
        Assert.Equal(key != "D", parts.ContainsKey((key + "print", 0)));
        Assert.Equal(digest, Convert.ToHexStringLower(SHA256.HashData(maps[key + "0"].Data)));
        Assert.Equal(4, maps[key + "6"].Channels);
        Assert.Equal(3, maps[key + "3"].Channels);
    }

    [Fact]
    public void IndexedStageOffsetsFurtherSurfacesOnTheSameMaterial()
    {
        Batch b = new();
        Vec[] square = [Vec.Zero, Vec.UnitX, Vec.UnitY, Vec.UnitX + Vec.UnitY];
        b.Grid(square, 2, (.2, .3, .4));
        b.Grid(square, 2, .7, flip: true);
        var (data, faces) = b.Pack()[("", 0)];
        Assert.Equal(new[] { 0,2,1,1,2,3,4,6,5,5,6,7 }, faces);
        Assert.Equal(1, data[5]);
        Assert.Equal(-1, data[49]);
        Assert.Equal(.7f, data[52]);
        Assert.Throws<ArgumentException>(() => b.Grid(square, 3, 1));
    }

    [Fact]
    public void PinchingHandReturnsItsContactAndTheRingKeepsItsMetalPass()
    {
        Batch b = new();
        Vec target = Wardrobe.Hand(b, Vec.UnitY, Mat.Identity, Vec.One, "pinch", -1);
        Assert.Equal(new Vec(.034, 1.126, .033), target);
        Wardrobe.Ring(b, target, Mat.Identity);
        var parts = b.Pack();
        Assert.Equal((8*32 + 3*8 + 2*6) * 6, parts[("",7)].Indices.Length);
        Assert.Throws<ArgumentException>(() => Wardrobe.Hand(b, Vec.Zero, Mat.Identity, Vec.One, "gone"));
        Assert.Throws<Failure>(() => new Cast("other"));
    }
}
