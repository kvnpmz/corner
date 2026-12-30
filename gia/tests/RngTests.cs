using System.Numerics;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class RngTests
{
    private static readonly JsonNode Vectors = JsonNode.Parse(File.ReadAllText(
        Path.Combine(Environment.GetEnvironmentVariable("GIA_ROOT")!, "specs", "vectors", "rng.json")))!;

    private static string Digest<T>(T[] values) where T : unmanaged =>
        Convert.ToHexStringLower(SHA256.HashData(MemoryMarshal.AsBytes(values.AsSpan())));

    [Fact]
    public void WholeAndMultiWordSeedsFollowOneNumpyStream()
    {
        string[] paints = ["elm", "paint", "grain", "flat"];
        foreach (var entry in Vectors["scalar"]!.AsArray())
        {
            var seed = entry!["seed"]!;
            var rng = seed is JsonArray
                ? new Rng(seed.Deserialize<uint[]>()!)
                : new Rng(BigInteger.Parse(seed.GetValue<string>()));
            foreach (var raw in entry["raw"]!.AsArray()) Assert.Equal(ulong.Parse(raw!.GetValue<string>()), rng.Raw());
            void Exact(double[] values, string key) =>
                Assert.Equal(entry[key].Deserialize<double[]>()!.Select(BitConverter.DoubleToUInt64Bits),
                             values.Select(BitConverter.DoubleToUInt64Bits));
            Exact(rng.Random(3), "random");
            Exact(rng.Normal(.965, .044, 4), "normal");
            Assert.Equal(entry["integers"].Deserialize<int[]>(), rng.Integers(-38, 38, 3));
            Exact(rng.Uniform(-2.3, 2.3, 4), "uniform");
            Assert.Equal(entry["choice"].Deserialize<string[]>(), rng.Choice(paints, 3));
            Exact(rng.StandardNormal(5), "standard_normal");
            Assert.Equal(entry["normal_f32"].Deserialize<float[]>()!.Select(BitConverter.SingleToUInt32Bits),
                         rng.StandardNormalFloat(5).Select(BitConverter.SingleToUInt32Bits));
            Exact(rng.Beta(1.7, 2.5, 5), "beta");
            Assert.Equal(entry["subset"].Deserialize<int[]>(), rng.Choice(1100, 7, replace: false));
        }
    }

    [Fact]
    public void ArraysIncludeRareNormalTailsAndBothUniqueSamplingPaths()
    {
        var digests = Vectors["digest"]!;
        Assert.Equal(digests["normal"]!.ToString(), Digest(new Rng(771).StandardNormal(700000)));
        Assert.Equal(digests["normal_f32"]!.ToString(), Digest(new Rng(36).StandardNormalFloat(300000)));
        Assert.Equal(digests["choice"]!.ToString(), Digest(new Rng(450).Choice(15000, 301, replace: false)));
    }

    [Fact]
    public void BetaCoversStepsTinyShapesAndTheGammaSampler()
    {
        (double A, double B)[] cases = [(1.7, 2.5), (.5, .7), (.1, 1.7), (1, 2), (.0001, .002), (1e-112, 1e-115)];
        for (int i = 0; i < cases.Length; i++)
        {
            var (a, b) = cases[i];
            Assert.Equal(Vectors["digest"]!["beta"]![i]!.ToString(), Digest(new Rng(998821).Beta(a, b, 10003)));
        }
    }

    [Fact]
    public void MixedHalfWordsAndFullWordsStayAligned()
    {
        var rng = new Rng(524);
        var values = new double[100010];
        for (int i = 0; i < values.Length; i += 10)
        {
            values[i] = rng.Integers(-100, 250);
            values[i + 1] = rng.Random();
            values[i + 2] = rng.Choice(3);
            values[i + 3] = rng.Normal(-1.25, 1.75);
            values[i + 4] = rng.StandardNormal();
            values[i + 5] = rng.Uniform(.05, 1.08);
            values[i + 6] = rng.Beta(1.7, 2.5);
            values[i + 7] = rng.Integers(0, 1L << 50);
            values[i + 8] = rng.RandomFloat();
            values[i + 9] = rng.StandardNormalFloat();
        }
        Assert.Equal(Vectors["digest"]!["mixed"]!.ToString(), Digest(values));
    }

    [Fact]
    public void InvalidRangesNeverAdvanceTheStream()
    {
        var rng = new Rng(9UL);
        Assert.Throws<ArgumentOutOfRangeException>(() => new Rng(-1));
        Assert.Throws<ArgumentOutOfRangeException>(() => rng.Normal(1, -1));
        Assert.Throws<ArgumentOutOfRangeException>(() => rng.Beta(0, 0.5));
        Assert.Throws<ArgumentOutOfRangeException>(() => rng.Uniform(2, 1));
        Assert.Throws<ArgumentOutOfRangeException>(() => rng.Integers(4, 4));
        Assert.Throws<ArgumentOutOfRangeException>(() => rng.Choice(3, 4, replace: false));
        Assert.Throws<ArgumentException>(() => rng.Uniform([0], [2, 3]));
        Assert.Equal(2, rng.Integers(2, 3));
        Assert.Equal(new Rng(9).Raw(), rng.Raw());
    }
}
