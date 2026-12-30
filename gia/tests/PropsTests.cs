using System.Buffers.Binary;
using System.Runtime.InteropServices;

namespace Gia.Tests;

public class PropsTests
{
    static Dictionary<string, float[]> Frame(int frame, string asset = MarvPistol.Take)
    {
        var mesh = new Mesh();
        MarvPistol.Draw(mesh, frame, asset);
        return mesh.Pack();
    }

    static double Extent(float[] vertices, int channel)
    {
        var column = vertices.Where((_, i) => i % Packed.Stride == channel).ToArray();
        return column.Max() - column.Min();
    }

    [Fact]
    public void LibraryContainsThePaintedPropAndAllSixTextureMaps()
    {
        foreach (var path in MarvPistol.Inputs()) Assert.True(File.Exists(Path.Combine(Program.Home, path)), path);
        var maps = MarvPistol.Maps();
        Assert.Equal(6, maps.Count);
        Assert.Equal(maps.Keys.Order(), Frame(32).Keys.Order());
        var prop = Frame(0, MarvPistol.Prop)[MarvPistol.Prefix + "blued_walnut"];
        Assert.Equal(400 * 3 * Packed.Stride, prop.Length);
        Assert.Equal(.216, Extent(prop, 0), 6);
        Assert.Equal(.139, Extent(prop, 1), 6);
        Assert.Equal(.034, Extent(prop, 2), 6);
        Assert.True(Extent(prop, 6) > .9 && Extent(prop, 7) > .9);
        Assert.Equal(prop, Frame(-5, MarvPistol.Prop)[MarvPistol.Prefix + "blued_walnut"]);
    }

    [Fact]
    public void SyncTrackPeaksOnTheSameFrameAsTheCloseUp()
    {
        var bytes = File.ReadAllBytes(Path.Combine(Program.Home, MarvPistol.Sound));
        Assert.Equal(48000, BinaryPrimitives.ReadInt32LittleEndian(bytes.AsSpan(24)));
        Assert.Equal(2, BinaryPrimitives.ReadUInt16LittleEndian(bytes.AsSpan(22)));
        Assert.Equal(16, BinaryPrimitives.ReadUInt16LittleEndian(bytes.AsSpan(34)));
        int start = bytes.AsSpan().IndexOf("data"u8);
        Assert.True(start >= 36);
        var samples = MemoryMarshal.Cast<byte, short>(bytes.AsSpan(start + 8));
        Assert.Equal(MarvPistol.Frames * 3200, samples.Length);
        int peak = 0;
        for (int i = 1; i < samples.Length; i++)
            if (Math.Abs((int)samples[i]) > Math.Abs((int)samples[peak])) peak = i;
        Assert.Equal(MarvPistol.Peak, peak / 3200);
    }

    [Fact]
    public void FlashAndBrassAppearOnlyOnTheirActiveFrames()
    {
        Assert.Empty(Frame(-1));
        Assert.Empty(Frame(MarvPistol.Frames));
        Assert.Throws<ArgumentOutOfRangeException>(() => MarvPistol.MuzzleAt(-1));
        Assert.Throws<ArgumentOutOfRangeException>(() => MarvPistol.MuzzleAt(MarvPistol.Frames));
        for (int i = 0; i < MarvPistol.Frames; i++)
        {
            var batch = Frame(i);
            Assert.All(batch.Values, block => Assert.True(block.All(float.IsFinite)));
            Assert.Equal(i is >= 31 and <= 35, batch.ContainsKey(MarvPistol.Prefix + "burst"));
            Assert.Equal(i is >= 32 and <= 47, batch.ContainsKey(MarvPistol.Prefix + "brass"));
        }
        for (int i = -1; i < 7; i++)
            Assert.Equal(i is >= 0 and < 5, Frame(i, MarvPistol.Flash).Count != 0);
    }

    [Fact]
    public void HandChangesShapeWithoutMovingItsMapAndTakingFramesOutOfOrderIsStable()
    {
        string hand = MarvPistol.Prefix + "marv_hand";
        var peak = Frame(31);
        var rest = Frame(0);
        Assert.Equal(rest[hand].Where((_, i) => i % 12 is 6 or 7), peak[hand].Where((_, i) => i % 12 is 6 or 7));
        static double Size(float[] block) => new Vec(Extent(block, 0), Extent(block, 1), Extent(block, 2)).Length;
        Assert.True(Math.Abs(Size(rest[hand]) - Size(peak[hand])) > .002);
        Vec offset = new(.22, .45, -.31);
        var shifted = new Mesh();
        using (shifted.At(offset)) MarvPistol.Draw(shifted, 31);
        foreach (var (key, block) in shifted.Pack())
        {
            var original = peak[key];
            Assert.Equal(original.Length, block.Length);
            for (int i = 0; i < block.Length; i += 12)
            {
                for (int j = 0; j < 3; j++) Assert.InRange(Math.Abs(block[i + j] - original[i + j] - offset[j]), 0, 1e-6);
                Assert.True(block.AsSpan(i + 3, 9).SequenceEqual(original.AsSpan(i + 3, 9)));
            }
        }
        Assert.Equal("3894e92f191ac19cf443990b1571ec31151b027584a008cd5e93c6cf91510095", CarTests.Digest(rest));
        Assert.Equal("faad954e87eca19340ec5177877c2bc74b5b264d074b481a314e95ea9009047c", CarTests.Digest(peak));
        Assert.Equal("bc454e49ab52f72c78a84c203da438856fa043c4e2291047d1d343280cc7c0af", CarTests.Digest(Frame(32)));
    }

    [Fact]
    public void EveryShotHasFiveLitFramesOnTheProp()
    {
        List<int> lit = [];
        for (int i = 0; i < 60; i++)
        {
            Mesh mesh = new();
            MarvPistol.Show(mesh, i, [10, 40]);
            if (mesh.Batches.ContainsKey(MarvPistol.Prefix + "burst")) lit.Add(i);
        }
        Assert.Equal(new[] { 10, 11, 12, 13, 14, 40, 41, 42, 43, 44 }, lit);
    }
}
