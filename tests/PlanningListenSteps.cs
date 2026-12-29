using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature="A second hearing can clear a line without rewriting the script")]
public sealed class PlanningListenSteps : IDisposable
{
    readonly ReviewProject project=new();
    readonly HearingDouble judge=new();
    readonly StringWriter notice=new();
    readonly ScratchListener listener=new();
    string name="",hash="";
    JsonObject reply=[];

    internal sealed class ScratchListener : IListener
    {
        public string Backend=>"example";
        internal float[]? Samples;
        internal int Calls;
        internal Action? After;
        public Transcript Hear(float[] mono48000)
        {
            Samples=mono48000;
            Calls++;
            After?.Invoke();
            return new("Right.",[new("Right.",.05,.40)]);
        }
        public void Dispose() {}
    }

    [Given("a short reading in a planning folder")]
    public void Recording()
    {
        name=project.Ctx.PathTo(".draft","scratch voice.wav");
        Directory.CreateDirectory(Path.GetDirectoryName(name)!);
        Wave.WriteMono(name,Enumerable.Range(0,48000).Select(i=>i<12000 || i>=36000 ? -.5f : i==12000 ? .5f : .25f).ToArray());
        hash=Files.Sha(name);
    }

    [When("I request a local transcript of the middle half")]
    public void Check()
    {
        var ctx=project.Command("listen",name+"@0.25:0.75","--local","--json");
        var answer=Listen.Run(ctx,judge.Open,notice,_=>listener);
        Assert.Equal(0,answer.Code);
        Assert.Null(ctx.Episode);
        reply=Data.Object(answer.Data);
    }

    [Then("the local listener receives that half once and reports times in the original recording")]
    public void Heard()
    {
        Assert.Equal(1,listener.Calls);
        var samples=Assert.IsType<float[]>(listener.Samples);
        Assert.Equal(24000,samples.Length);
        Assert.Equal(.5f,samples[0]);
        Assert.True(samples.AsSpan(1).IndexOfAnyExcept(.25f)<0);
        Assert.Equal(hash,Files.Sha(name));
        Assert.Equal("Right.",reply.S("heard"));
        Assert.Equal("example",reply.S("backend"));
        Assert.True(reply.B("local"));
        Assert.Equal(.5,reply.N("seconds"));
        Assert.Equal(.25,reply.N("start"));
        var word=Assert.Single(reply.A("words")).Obj();
        Assert.Equal("Right.",word.S("text"));
        Assert.Equal(.3,word.N("start"),7);
        Assert.Equal(.65,word.N("end"),7);
    }

    [Then("the hearing judge receives no question or sound")]
    public void Private()
    {
        Assert.Equal(0,judge.Started);
        Assert.Empty(judge.Heard);
        Assert.Empty(notice.ToString());
        Assert.Equal(0,reply.O("usage").I("asked"));
        Assert.Equal(0,reply.O("usage").I("tokens"));
        Assert.Equal("0.0s",reply.O("usage").S("sent"));
        Assert.False(Directory.Exists(project.Ctx.PathTo(".build","listening")));
    }

    public void Dispose()
    {
        notice.Dispose();
        project.Dispose();
    }
}

public sealed class PlanningListenTests
{
    [Theory]
    [InlineData("--ask","What happened?","--local")]
    [InlineData("--ask","--local")]
    [InlineData("--local","--ours")]
    [InlineData("--local","--fresh")]
    [InlineData("--local","--choices","one,two")]
    [InlineData("--local","second.wav")]
    [InlineData("--local","--wait","1")]
    public void AnAmbiguousQuestionNeverSendsAnything(params string[] tail)
    {
        using var project=new ReviewProject();
        var judge=new HearingDouble();
        using var ears=new PlanningListenSteps.ScratchListener();
        string file=project.Tone("library/vo/cache/line.wav");
        var ctx=project.Command(["listen",file,..tail]);
        Assert.Equal(2,Assert.Throws<Failure>(()=>Listen.Run(ctx,judge.Open,TextWriter.Null,_=>ears)).Code);
        Assert.Equal(0,ears.Calls);
        Assert.Equal(0,judge.Started);
    }

    [Fact]
    public void AChangedReadingDoesNotAcquireAnAnswer()
    {
        using var project=new ReviewProject();
        string file=project.Tone(".draft/line.wav");
        var judge=new HearingDouble();
        using var ears=new PlanningListenSteps.ScratchListener {After=()=>File.AppendAllText(file,"changed")};
        var ctx=project.Command("listen","--local",file);
        Assert.Equal(3,Assert.Throws<Failure>(()=>Listen.Run(ctx,judge.Open,TextWriter.Null,_=>ears)).Code);
        Assert.Equal(1,ears.Calls);
        Assert.Equal(0,judge.Started);
    }
}
