using Xunit.Abstractions;

namespace Gia.Tests;

public sealed class FootstepsTests(ITestOutputHelper log)
{
    [Fact]
    public void CountEachArrivalOnceAndInterpolateTheTimeOfTheChangeOfSign()
    {
        var walks = new Dictionary<string, double[]>
        {
            ["M"] = [.25, -.75, 0, -0.0, .4, 0],
            ["X"] = [0, 0, -.5, .5, .4, .2]
        };
        Assert.Equal([(10.25, "M", "L"), (12.0, "M", "R"), (12.5, "X", "R"), (15.0, "M", "L")],
            Footsteps.Contacts(walks, start: 10));
        walks["X"][2] = double.NaN;
        Assert.Contains("X", Assert.Throws<Failure>(() => Footsteps.Contacts(walks)).Message);
    }

    [Fact]
    public void SeedAndBodyFrequencyChooseTheFootfall()
    {
        double[] sole = Footsteps.Shoe(new Rng(123), "M");
        Assert.Equal(sole, Footsteps.Shoe(new Rng(123), "X", 190));
        Assert.Equal(9405, sole.Length);
        Assert.Equal(0, sole[0]);
        Assert.Equal(0, sole[^1]);
        Assert.Equal(.4395718346285199, sole[1253], 9);
        Assert.Equal(.911138579765977, sole.Max(Math.Abs), 9);
        Assert.Contains("X", Assert.Throws<Failure>(() => Footsteps.Shoe(new Rng(123), "X")).Message);
        if (Environment.GetEnvironmentVariable("GIA_EXTENDED_VECTORS") == "1") CheckSeries();
    }

    void CheckSeries()
    {
        string root = Environment.GetEnvironmentVariable("GIA_ROOT") ?? throw new InvalidOperationException("Run tests through gia.");
        using var reader = new BinaryReader(File.OpenRead(Path.Combine(root, ".golden", "Ground", "soles.bin")));
        int samples = 0;
        double worst = 0;
        foreach (int seed in new[] { 123, 0, 45777776, 891, 56, 1478, 321 })
        {
            var rng = new Rng(seed);
            foreach (var actor in new[] { "M", "G", "F", "C", "X" })
            {
                var step = Footsteps.Shoe(rng, actor, actor == "X" ? 183.12 : null);
                Assert.Equal(reader.ReadInt32(), step.Length);
                samples += step.Length;
                foreach (double sample in step) worst = Math.Max(worst, Math.Abs(reader.ReadDouble() - sample));
            }
            Assert.Equal(reader.ReadDouble(), rng.Random());
        }
        Assert.Equal(reader.BaseStream.Length, reader.BaseStream.Position);
        log.WriteLine($"35 soles, {samples} samples, maximum absolute difference {worst:R}");
        Assert.InRange(worst, 0, 5e-12);
    }
}
