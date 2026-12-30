using CsCheck;

namespace Gia.Tests;

public sealed class RecognitionTests : IDisposable
{
    readonly string folder = Directory.CreateDirectory(Path.Combine(
        Environment.GetEnvironmentVariable("GIA_ROOT")!, ".build", "tmp", Path.GetRandomFileName())).FullName;

    [Fact]
    public void OrderedDeduplication() => Gen.Int[0, 10].Array[0, 100].Sample(items =>
    {
        var (first, order) = Recognition.Distinct(items);
        var answers = first.Select(i => items[i]).ToArray();
        Assert.Equal(items.Distinct(), answers);
        Assert.Equal(items, order.Select(i => answers[i]));
    }, threads: 1);

    [Fact]
    public void EverySampleAndCaptionContributeToAlignmentIdentity() =>
        Gen.Select(Gen.Byte.Array[1, 150], Gen.String[Gen.Char.AlphaNumeric, 0, 25]).Sample((raw, text) =>
        {
            var x = raw.Select(v => v / 256f).ToArray();
            var key = Recognition.AlignmentKey(x, text);
            Assert.Equal(key, Recognition.AlignmentKey((float[])x.Clone(), text));
            Assert.NotEqual(key, Recognition.AlignmentKey(x, text + "!"));
            var y = (float[])x.Clone();
            y[0] += 1e-6f;
            Assert.Equal(Recognition.Quantize(x, 32000), Recognition.Quantize(y, 32000));
            Assert.NotEqual(key, Recognition.AlignmentKey(y, text));
        }, threads: 1);

    [Fact]
    public void TheCacheRejectsCorruptionAndDoesNotPublishPartialBatches()
    {
        using var listener = new TestListener();
        var batch = new Recognition(listener, folder);
        float[][] clips = [[.25f], [.5f], [.25f]];
        Assert.Empty(batch.Batch([]));
        Assert.Empty(Directory.EnumerateFiles(folder));
        batch.Batch(clips);
        string path = Path.Combine(folder, "heard.json");
        var altered = File.ReadAllText(path).Replace("0.25", "another answer");
        Assert.Contains("another answer", altered);
        File.WriteAllText(path, altered);
        batch.Batch(clips);
        Assert.Equal(2, batch.LastMisses);
        File.WriteAllText(path, "cut off");
        batch.Batch([[.25f]]);
        Assert.Equal(1, batch.LastMisses);
        var saved = File.ReadAllBytes(path);
        listener.FailAt = .75f;
        Assert.Throws<Failure>(() => batch.Batch([[.5f], [.75f]]));
        Assert.Equal(saved, File.ReadAllBytes(path));
        listener.FailAt = null;
        batch.Batch(clips);
        Assert.Equal(1, batch.LastMisses);
        using var different = new TestListener("another device");
        new Recognition(different, folder).Batch(clips);
        Assert.Equal(new[] { .25f, .5f }, different.Asked);
    }

    [Fact]
    public void FreshKeepsUnrelatedAnswersAndTheFullRequestedSetSurvivesEviction()
    {
        using var listener = new TestListener();
        var batch = new Recognition(listener, folder);
        var clips = Enumerable.Range(0, 2003).Select(i => new[] { i / 4096f }).ToArray();
        batch.Batch(clips);
        Assert.Equal(clips.Length, batch.LastMisses);
        batch.Batch(clips);
        Assert.Equal(0, batch.LastMisses);
        batch.Batch([clips[0], clips[0]], fresh: true);
        Assert.Equal(1, batch.LastMisses);
        batch.Batch([clips[0], clips[1], clips[^1]]);
        Assert.Equal(1, batch.LastMisses);
        Assert.Equal(clips[1][0], listener.Asked[^1]);
    }

    public void Dispose() => Directory.Delete(folder, true);
}
