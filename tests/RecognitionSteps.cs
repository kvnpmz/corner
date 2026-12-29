using System.Globalization;
using Reqnroll;

namespace Gia.Tests;

internal sealed class TestListener(string backend = "device", string identity = "v1") : IListener
{
    public string Backend => backend;
    public string Identity => identity;
    public List<float> Asked { get; } = [];
    public float? FailAt { get; set; }

    public Transcript Hear(float[] mono48000)
    {
        var value = mono48000[0];
        Asked.Add(value);
        if (FailAt == value) throw new Failure("listener failure");
        var text = value.ToString("R", CultureInfo.InvariantCulture);
        return new(text, [new HeardWord(text, .1, .22)]);
    }

    public void Dispose() { }
}

[Binding]
public sealed class RecognitionSteps : IDisposable
{
    readonly string cache = Directory.CreateDirectory(Path.Combine(
        Environment.GetEnvironmentVariable("GIA_ROOT")!, ".build", "tmp", Path.GetRandomFileName())).FullName;
    readonly TestListener listener = new();
    float[][] clips = [];
    Transcript[] answers = [];

    [Given("repeated requests including a previously unseen recording")]
    public void Requests()
    {
        var first = new Recognition(listener, cache);
        first.Batch([[.25f], [.5f]]);
        Assert.Equal(2, first.LastMisses);
        listener.Asked.Clear();
        clips = [[.5f], [.75f], [.25f], [.75f], [.125f], [.5f], [.125f]];
    }

    [When("local recognition runs")]
    public void Listen() => answers = new Recognition(listener, cache).Batch(clips);

    [Then("distinct misses are answered in first occurrence order and all results return in request order")]
    public void InOrder()
    {
        Assert.Equal(new[] { .75f, .125f }, listener.Asked);
        Assert.Equal(clips.Select(x => x[0].ToString("R", CultureInfo.InvariantCulture)), answers.Select(x => x.Text));
        Assert.All(answers, answer => Assert.Equal(new HeardWord(answer.Text, .1, .22), Assert.Single(answer.Words)));
    }

    [Then("alignment identity includes the trimmed samples and caption even when two WAV files would quantize alike")]
    public void Exact()
    {
        float[] a = [.25f, .75f], b = [.250001f, .75f];
        Assert.Equal(Recognition.Quantize(a, 32000), Recognition.Quantize(b, 32000));
        string key = Recognition.AlignmentKey(a, "Wait");
        Assert.Equal(key, Recognition.AlignmentKey((float[])a.Clone(), "Wait"));
        Assert.NotEqual(key, Recognition.AlignmentKey(b, "Wait"));
        Assert.NotEqual(key, Recognition.AlignmentKey(a, "Wait!"));
    }

    [Then("a fresh soundtrack check ignores saved answers")]
    public void Fresh()
    {
        listener.Asked.Clear();
        var checker = new Recognition(listener, cache);
        checker.Batch(clips, fresh: true);
        Assert.Equal(new[] { .5f, .75f, .25f, .125f }, listener.Asked);
        listener.Asked.Clear();
        checker.Batch(clips);
        Assert.Empty(listener.Asked);
        using var changed = new TestListener(identity: "v2");
        new Recognition(changed, cache).Batch(clips);
        Assert.Equal(new[] { .5f, .75f, .25f, .125f }, changed.Asked);
    }

    public void Dispose()
    {
        listener.Dispose();
        Directory.Delete(cache, true);
    }
}
