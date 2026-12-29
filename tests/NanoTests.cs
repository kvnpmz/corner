using System.Runtime.InteropServices;
using System.Security.Cryptography;

namespace Gia.Tests;

public sealed class NanoFactAttribute : FactAttribute
{
    public NanoFactAttribute()
    {
        if (Environment.GetEnvironmentVariable("GIA_NANO_CHECK") != "1")
            Skip = "Set GIA_NANO_CHECK=1 to exercise Nano on the graphics chip";
    }
}

public sealed class NanoTests
{
    static string Root => Environment.GetEnvironmentVariable("GIA_ROOT")
        ?? throw new InvalidOperationException("Run tests through gia.");

    static string Digest(float[] samples) =>
        Convert.ToHexStringLower(SHA256.HashData(MemoryMarshal.AsBytes(samples.AsSpan())));

    [Fact]
    public void QuantizationAndDownsamplingAgreeWithTheReferenceSamples()
    {
        var x = Enumerable.Range(0, 1283).Select(i => ((i * 137 % 70001) - 35000) / 32768f).ToArray();
        Assert.Equal("cb045a7b493c96ecb5c1f0380ab372b746926add02474e08945934e8e59e3b86", Digest(Nano.Resample(x)));
        Assert.Equal("f3c3304c0dcbdc3c65f0c8061ac38a7a8985bdfa93b98766036d03d857f18806", Digest(Recognition.Quantize(x, pad: 21)));
        Assert.Equal("19f559e67860b33c9c0dea45b60f65daf1751152fa4273158f9880e51d271030", Digest(Recognition.Quantize(x, 32000, 21)));
        Assert.Equal(new float[] { 0, -32000 / 32768f, 32000 / 32768f, 0 }, Recognition.Quantize([-2, 2], 32000, 1));
    }

    [Fact]
    public void KernelBoundariesUseSilenceOutsideTheClip()
    {
        Assert.Empty(Nano.Resample([]));
        Assert.Equal(.3335353911845924f, Assert.Single(Nano.Resample([1])));
        Assert.Equal(.2751477226789338f, Assert.Single(Nano.Resample([0, 1])));
        Assert.Equal(2, Nano.Resample([0, 0, 0, 1]).Length);
        Assert.Throws<Failure>(() => Nano.Resample([float.NaN, 0]));
        Assert.Throws<Failure>(() => Recognition.Quantize([0, float.PositiveInfinity]));
        Assert.Throws<Failure>(() => Recognition.Quantize([1], pad: -1));
    }

    [Fact]
    public void NoAutomaticChoiceOfDevice()
    {
        var folder = Path.Combine(Root, ".build", "tmp", Path.GetRandomFileName());
        Files.Write(Path.Combine(folder, "gia.toml"), "[listener]\nbackend = \"auto\"\n");
        try
        {
            var ctx = new Context(Root, ["doctor", "--project", folder]);
            var error = Assert.Throws<Failure>(() => new Nano(ctx));
            Assert.Contains("vulkan or cpu", error.Message);
        }
        finally { Directory.Delete(folder, true); }
    }

    [NanoFact]
    public void OneCallReturnsTextAndWordTimesOnVulkan()
    {
        var ctx = new Context(Root, ["doctor"]);
        var study = ctx.Settings.Text("paths.nano");
        var expected = Files.Load(Path.Combine(study, "answers", "nano.json")).Obj().O("take");
        using var nano = new Nano(ctx);
        Assert.Equal("vulkan", nano.Backend);
        Assert.NotEmpty(nano.DeviceName);
        var clips = Files.Load(Path.Combine(study, "lines.json")).Obj().A("lines")
                         .Select(Data.Obj).Where(row => row.I("part") == 44).Take(20).ToArray();
        Assert.Equal(20, clips.Length);
        foreach (var clip in clips)
        {
            var result = nano.Hear(Sound.Raw(Files.Inside(study, clip.S("take"))));
            Assert.Equal(expected.S(clip.S("name")), result.Text);
            Assert.NotEmpty(result.Words);
            Assert.All(result.Words, word => Assert.True(word.Start >= 0 && word.End >= word.Start));
        }
        nano.Dispose();
        Assert.Throws<ObjectDisposedException>(() => nano.Hear([0]));
    }
}
