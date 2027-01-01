namespace Gia.Tests;

public sealed class EncodeTests : IDisposable
{
    readonly Context ctx;
    readonly string mix;

    public EncodeTests()
    {
        string home = Environment.GetEnvironmentVariable("GIA_ROOT")!;
        string folder = Directory.CreateDirectory(Path.Combine(home, ".build", "tmp", Path.GetRandomFileName())).FullName;
        Files.Write(Path.Combine(folder, "gia.toml"), "");
        ctx = new(home, ["--project", folder]);
        mix = ctx.PathTo("master 'a b'.wav");
    }

    static byte[] Draw(int f)
    {
        var rgb = new byte[90 * 160 * 3];
        for (int i = 0; i < rgb.Length; i += 3)
        {
            rgb[i] = (byte)(f * 5);
            rgb[i + 1] = 9;
            rgb[i + 2] = 20;
        }
        return rgb;
    }

    void Sound(bool updated = false)
    {
        const int size = 32 * 1600 * 4;
        using var writer = new BinaryWriter(File.Create(mix));
        writer.Write("RIFF"u8);
        writer.Write(size + 36);
        writer.Write("WAVEfmt "u8);
        writer.Write(16);
        writer.Write((short)1);
        writer.Write((short)2);
        writer.Write(48000);
        writer.Write(192000);
        writer.Write((short)4);
        writer.Write((short)16);
        writer.Write("data"u8);
        writer.Write(size);
        for (int i = 0; i < size / 4; i++)
        {
            short sample = (short)(updated && i is >= 1600 and < 1900 ? 1024 : 0);
            writer.Write(sample);
            writer.Write(sample);
        }
    }

    [Fact]
    public void ReplacingAMasterMatchesAFullDeliveryEncodeByteForByte()
    {
        string first = ctx.PathTo("first.mp4"), updated = ctx.PathTo("updated.mp4"), full = ctx.PathTo("candidate.mp4");
        Sound();
        Presets.Encode(ctx, Draw, first, 90, 0, 32, mix);
        Sound(true);
        Encode.Remix(ctx, first, updated, 32, mix);
        Presets.Encode(ctx, Draw, full, 90, 0, 32, mix, "candidate");
        Assert.NotEqual(Files.Sha(first), Files.Sha(updated));
        Assert.Equal(File.ReadAllBytes(full), File.ReadAllBytes(updated));
        Assert.Equal("15.0", Presets.Delivery(full)["crf"]);
        Assert.Throws<Failure>(() => Encode.Remix(ctx, first, full, 33, mix));
        Assert.Equal(File.ReadAllBytes(full), File.ReadAllBytes(updated));
        NoTemporaryFiles();
    }

    [Fact]
    public void AShortWorkprintUsesTheIterationProfileAndAbsoluteFrames()
    {
        Sound(true);
        List<int> frames = [];
        string path = ctx.PathTo("a workprint $(false).mp4");
        Presets.Encode(ctx, f =>
        {
            frames.Add(f);
            return Draw(f);
        }, path, 90, 1, 21, mix, "workprint");
        Assert.Equal(Enumerable.Range(1, 20), frames);
        var settings = Presets.Settings(path);
        Assert.Equal("15.0", settings["crf"]);
        Assert.Equal("1:1.00", settings["aq"]);
        Assert.Throws<Failure>(() => Presets.Delivery(path));
        NoTemporaryFiles();
    }

    Context Select(string preset)
    {
        Files.Write(ctx.PathTo("gia.toml"), $"[encoding]\ndelivery = \"{preset}\"\n");
        return new(ctx.Home, ["--project", ctx.Root]);
    }

    [Theory]
    [InlineData("fast","6","1:0.60")]
    [InlineData("veryfast","3","1:1.00")]
    public void SilentSamplesStillUseTheDeliveryEncoder(string preset, string subme, string aq)
    {
        var selected = Select(preset);
        string output = ctx.PathTo("pictures.mp4");
        Encode.Sample(selected, [new byte[720 * 1280 * 3]], output);
        var settings = Presets.Delivery(output, preset);
        Assert.Equal(subme, settings["subme"]);
        Assert.Equal(aq, settings["aq"]);
        Assert.Throws<Failure>(() => Presets.Delivery(output, preset == "fast" ? "veryfast" : "fast"));
        string digest = Files.Sha(output);
        Assert.Throws<Failure>(() => Encode.Sample(selected, [Draw(0)], output));
        Assert.Equal(digest, Files.Sha(output));
        NoTemporaryFiles();
    }

    [Theory]
    [InlineData("veryfast", "15", "subme=2")]
    [InlineData("veryfast", "15", "subme=3")]
    [InlineData("veryfast", "15", "subme=3:rc-lookahead=20:ref=2")]
    [InlineData("veryfast", "16", "subme=3:rc-lookahead=20")]
    [InlineData("fast", "15", "subme=3")]
    public void RejectOrdinaryVeryfastAndMixedSettings(string preset, string crf, string options)
    {
        string file = ctx.PathTo("wrong.mp4");
        ProcessTool.Run("ffmpeg", ["-nostdin", "-v", "error", "-f", "lavfi", "-i", "color=s=90x160",
            "-frames:v", "1", "-c:v", "libx264", "-threads", "1", "-preset", preset, "-crf", crf,
            "-x264-params", options, file]).Require("test clip");
        Assert.Throws<Failure>(() => Presets.Delivery(file));
    }

    [Theory]
    [InlineData("superfast")]
    [InlineData("unknown")]
    public void RejectUndeliverableSettingsBeforeDrawing(string preset)
    {
        var selected = Select(preset);
        Assert.Throws<Failure>(() => Presets.Preset(selected, "candidate"));
        Assert.Equal("superfast", Presets.Preset(selected, "workprint"));
    }

    [Fact]
    public void UnsuccessfulEncodesNeverReplaceAGoodFile()
    {
        Sound();
        string output = ctx.PathTo("clean.mp4");
        File.WriteAllText(output, "saved");
        Assert.Throws<Failure>(() => Presets.Encode(ctx, _ => [], output, 90, 0, 3, mix));
        Assert.Throws<InvalidDataException>(() => Presets.Encode(ctx,
            f => f == 2 ? throw new InvalidDataException("render failed") : Draw(f), output, 90, 0, 5, mix));
        using var stop = new CancellationTokenSource();
        Assert.ThrowsAny<OperationCanceledException>(() => Presets.Encode(ctx, f =>
        {
            stop.Cancel();
            return Draw(f);
        }, output, 90, 0, 5, mix, cancel: stop.Token));
        File.WriteAllText(mix, "invalid wave");
        Assert.Throws<Failure>(() => Presets.Encode(ctx, Draw, output, 90, 0, 3, mix));
        Assert.Equal("saved", File.ReadAllText(output));
        NoTemporaryFiles();
    }

    [Fact]
    public void ReleaseAndApprovalRulesApplyBeforeRendering()
    {
        foreach (string mode in new[] { "fit", "turn", "clip", "workprint" })
        {
            Assert.Equal("superfast", Presets.Preset(ctx, mode));
            foreach (string name in new[] { "candidate.mp4", "candidate_87.mp4" })
                Assert.Equal(3, Assert.Throws<Failure>(() => Presets.Check(ctx, name, mode)).Code);
        }
        Assert.Equal(ctx.PathTo("candidate_late.mp4"), Presets.Check(ctx, "candidate_late.mp4", "clip"));
        foreach (string? mode in new[] { null, "review", "candidate", "other" })
            Assert.Equal("fast", Presets.Preset(ctx, mode));
        Assert.Throws<Failure>(() => Presets.Check(ctx, "any.mp4", "release"));
        Assert.Throws<Failure>(() => Presets.Check(ctx, "masters/part24.mp4", "candidate"));
        Assert.Throws<Failure>(() => Presets.Check(ctx, "../outside.mp4", "candidate"));
        string path = Presets.Check(ctx, "out/candidate_87.mp4", "candidate");
        Files.Write(ctx.PathTo("out/checks/release/approval.json"), "{}");
        Assert.Equal(3, Assert.Throws<Failure>(() => Presets.Check(ctx, path, "candidate")).Code);
        File.Delete(ctx.PathTo("out/checks/release/approval.json"));
        Files.Write(ctx.PathTo("out/release/approval.json"), "{}");
        Assert.Equal(3, Assert.Throws<Failure>(() => Presets.Encode(ctx, Draw, path, 90, 0, 3, mix, "candidate")).Code);
        Assert.Equal(3, Assert.Throws<Failure>(() => Encode.Remix(ctx, "unused", path, 3, mix)).Code);
        Assert.False(File.Exists(path));
    }

    void NoTemporaryFiles() => Assert.Empty(Directory.GetFiles(ctx.Root, "*.partial.mp4", SearchOption.AllDirectories));
    public void Dispose() => Directory.Delete(ctx.Root, true);
}
