using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature = "Lock dialogue and turn a scene into a timed performance")]
public sealed class WordsSteps
{
    const string Text = "Well, that is all that I did.";
    float[] recording = [];
    double[]? aligned;

    [Given("a known script and a trimmed take with a pause")]
    public void Recording()
    {
        var rng = new Rng(1);
        recording = [.. rng.Normal(0, .1, 24000).Select(x => (float)x), .. new float[19200],
            .. rng.Normal(0, .1, 72000).Select(x => (float)x)];
    }

    [When("most heard words match but an interior word is misheard")]
    public void Misheard() =>
        aligned = Words.Align(Text, [
            new("Well", 0, .45), new("that", .62, 1.1), new("is", 1.1, 1.3), new("oil", 1.3, 1.5),
            new("that", 1.5, 1.7), new("I", 1.7, 1.9), new("did", 1.9, 2.1)
        ]);

    [Then("its start can be interpolated between matched words")]
    public void Interpolated()
    {
        Assert.NotNull(aligned);
        Assert.Equal([0d, .62, 1.1, 1.5, 1.9], new[] { aligned[0], aligned[1], aligned[2], aligned[4], aligned[6] });
        Assert.True(1.1 < aligned[3] && aligned[3] < 1.5);
    }

    [Then("a start heard inside the pause can move to resumed speech")]
    public void Settled()
    {
        var adjusted = Words.Settle(recording, Text, aligned!);
        Assert.InRange(adjusted[1], .87, .93);
        Assert.Equal(.62, aligned![1]);
    }

    [When("the alignment is unusable or the word model directory is absent")]
    public void Unusable()
    {
        aligned = Words.Align(Text, [new("Nothing", 0, .4), new("fits", .4, .8)]);
        Assert.Null(aligned);
        Assert.Null(Words.Align(Text, []));
    }

    [Then("the scene can estimate starts from the recording and written words")]
    public void Estimated()
    {
        var line = new JsonObject { ["id"] = "all", ["text"] = Text, ["words"] = Data.Node(aligned) };
        var times = Words.Starts(line, _ => recording);
        Assert.Equal(7, times.Length);
        Assert.True(times.Zip(times.Skip(1)).All(p => p.First < p.Second));
        Assert.InRange(times[1], .85, .95);
        line["words"] = Data.Node(times);
        Assert.Equal(times, Words.Starts(line, _ => throw new InvalidOperationException("A saved onset should skip estimation")));
    }
}
