using System.Runtime.InteropServices;
using System.Security.Cryptography;

namespace Gia.Tests;

public class PackedTests
{
    private static readonly double[] Identity = [1, 0, 0, 0, 1, 0, 0, 0, 1];
    private static readonly double[] Points = [0, 0, 0, 1, 0, 0, 0, 1, 0];

    [Fact]
    public void ReadbackFlipsRowsDropsAlphaAndReturnsRoundedLuminance()
    {
        byte[] rgba = [255, 255, 255, 0, 0, 0, 255, 80, 255, 0, 0, 170, 0, 255, 0, 255];
        byte[] rgb = new byte[13];
        rgb[^1] = 42;
        Assert.Equal(29, Packed.Rgb24(2, 2, rgba, rgb));
        Assert.Equal(new byte[] { 255, 0, 0, 0, 255, 0, 255, 255, 255, 0, 0, 255, 42 }, rgb);
        Assert.Equal(255, Packed.Rgb24(1, 1, [255, 255, 255, 0], rgb));
        Assert.Equal(76, Packed.Rgb24(1, 1, [255, 0, 0, 255], rgb));
        Assert.Equal(150, Packed.Rgb24(1, 1, [0, 255, 0, 255], rgb));
    }

    [Fact]
    public void ReadbackGuardsNativeMemory()
    {
        byte[] frame = new byte[16];
        Assert.Throws<ArgumentOutOfRangeException>(() => Packed.Rgb24(0, 1, frame, frame));
        Assert.Throws<OverflowException>(() => Packed.Rgb24(50000, 50000, frame, frame));
        Assert.Throws<ArgumentOutOfRangeException>(() => Packed.Rgb24(2, 2, frame, new byte[11]));
        Assert.Throws<ArgumentOutOfRangeException>(() => Packed.Rgb24(2, 2, new byte[15], frame));
        Assert.Throws<ArgumentException>(() => Packed.Rgb24(2, 2, frame, frame));
    }

    [Fact]
    public void PackedCornersSelectTheirOwnAttributes()
    {
        var output = new float[36];
        Packed.Triangles(Points, [1, 2, 0], [0, 0, 1, 0, 0, 1], Identity, Identity, [2, 3, 4],
                         output, tag: 12, cornerRgb: true);
        Assert.Equal(new float[]
        {
            3, 3, 4, 0, 0, 1, 1, 0, 1, 0, 0, 12,
            2, 4, 4, 0, 0, 1, 0, 1, 0, 1, 0, 12,
            2, 3, 4, 0, 0, 1, 0, 0, 0, 0, 1, 12
        }, output);
    }

    [Fact]
    public void MatchesCornerWithSmoothedNormalsCornerMappingAndFusedDotProducts()
    {
        double[] points = [0.7, -0.13, 0.2, 1, -1, 0.3, 1e-4, 0.7, 3, 1.5, 0.4, 0.001];
        ulong[] indices = [0, 2, 3, 2, 3, 1, 0, 3, 1, 1, 0, 0];
        double[] uv = Enumerable.Range(0, 24).Select(x => (double)x).ToArray();
        double[] rgb = [0.3, 0.2, 0.1, 0.7, 0.8, 0.9, 0, 0, 0, 0.2, 0, 0.2];
        double[] rotation = [0.2, 0.3, 0.54, 1, 0.1, 0.3, 0.003, 0.6, 1];
        double[] position = [-0.06200000000000003, -0.99, 0.297];
        var output = new float[indices.Length * Packed.Stride];
        Packed.Triangles(points, indices, uv, rgb, rotation, position, output, soft: 0.73,
                         tags: [2, 7, 0, 4], cornerUv: true);
        Assert.Equal("3e98f430193dea2fcc704fdf46d1599c5b5eb32fd33892ae9bd8347b99eb204a",
            Convert.ToHexStringLower(SHA256.HashData(MemoryMarshal.AsBytes(output.AsSpan()))));
    }

    [Fact]
    public void InvalidTriangleInputsCannotWriteOutput()
    {
        var output = Enumerable.Repeat(9f, 36).ToArray();
        Assert.Throws<ArgumentOutOfRangeException>(() =>
            Packed.Triangles(Points, [1, 2, ulong.MaxValue], new double[6], Identity, Identity, [0, 0, 0], output));
        Assert.Throws<ArgumentException>(() =>
            Packed.Triangles(Points, [1, 2, 0], new double[5], Identity, Identity, [0, 0, 0], output));
        Assert.Throws<ArgumentException>(() =>
            Packed.Triangles(Points, [1, 2, 0], new double[6], Identity, Identity, [0, 0, 0], output, tags: [1]));
        Assert.Throws<ArgumentOutOfRangeException>(() =>
            Packed.Triangles(Points, [1, 2, 0], new double[6], Identity, Identity, [0, 0, 0], output.AsSpan(0, 35)));
        Assert.All(output, f => Assert.Equal(9f, f));
    }
}
