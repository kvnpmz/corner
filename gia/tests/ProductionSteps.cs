using Reqnroll;
using System.Text.Json.Nodes;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Produce and inspect a cut without losing previous work")]
public sealed class ProductionSteps : IDisposable
{
    readonly AuditionFilm film = new();
    Context Ctx => film.Context;
    string Input(string name) => Files.Inside(Ctx.Film,name);
    string Output(string name) => Files.Inside(Ctx.Out,name);
    readonly Dictionary<string,string> previous = [];
    Failure? error;

    public void Dispose() => film.Dispose();

    [Given("an existing compiled edit")]
    public void Valid()
    {
        film.Audition();
        film.Lock();
        var result = Directed.Compile(Ctx);
        Assert.Equal(1500,result.Plan.Frames);
        foreach (var name in Files.Load(Output("direction.json")).Obj().O("outputs").Keys().Append("direction.json"))
            previous[name] = Files.Sha(Output(name));
    }

    [When("a new edit is out of bounds or a handled error occurs replacing the edit bundle")]
    public void Invalid()
    {
        var scene = Input("scene.lua");
        File.WriteAllText(scene,File.ReadAllText(scene).Replace("1500","2500"));
        Assert.ThrowsAny<Failure>(()=>Directed.Compile(Ctx));
        Directory.CreateDirectory(Output("blocked"));
        var late = new Dictionary<string,byte[]> { ["animation.json"]=[0], ["shots.json"]=[1], ["blocked"]=[2] };
        Assert.ThrowsAny<IOException>(()=>Directed.Publish(Ctx.Out,late));
    }

    [Then("the previous compiled outputs survive")]
    public void Same()
    {
        Assert.True(previous.Count>5);
        foreach (var (name,digest) in previous) Assert.Equal(digest,Files.Sha(Output(name)));
    }

    [Then("the failed attempt is not a successful preparation")]
    public void Unprepared()
    {
        Assert.False(File.Exists(Output("prepared.json")));
        Assert.Contains("scene.lua",Assert.ThrowsAny<Failure>(()=>Directed.Prepared(Ctx)).Message);
    }

    [Given("a mastered mix that would fail encoded level checks")]
    public void BadLevels()
    {
        Files.Write(Input("card.md"),"# Part 33\n");
        Files.Write(Input("checks.lua"),"return {}");
        Files.Write(Input("sound.lua"),"""
            local function design(a)
                a.add("atmosphere", a.sin(a.clock(50) * 1721), {db=-10})
            end
            return {design=design}
            """);
        var scene=Input("scene.lua");
        File.WriteAllText(scene,File.ReadAllText(scene).Replace("actions=array{}","actions={{'greet','M','nod',20}}"));
        film.Audition();
        film.Lock();
        var preview=Directed.Prepare(Ctx,preview:true);
        Assert.Null(preview.Mix);
        Assert.False(preview.Reused);
        Assert.True(File.Exists(Output("audio/mix.wav")));
    }

    [When("preparation or a whole cut checks the mix")]
    public void Probe()
    {
        error = Assert.ThrowsAny<Failure>(()=>Directed.Prepare(Ctx));
        foreach (string mode in new[]{"workprint","look"})
            Assert.Equal(error.Message,Assert.ThrowsAny<Failure>(()=>RenderCut.Run(Ctx,mode)).Message);
    }

    [Then("applicable loudness, peak and speech separation failures are reported together")]
    public void Issues()
    {
        Assert.Contains("LUFS",error!.Message);
        Assert.Contains("speech versus pause",error.Message);
        var all=Assert.Throws<Failure>(()=>Mixer.CheckLevels(new(-13,-.7,-10,-20),[]));
        Assert.Contains("-13 LUFS",all.Message);
        Assert.Contains("-0.7 dBTP",all.Message);
        Assert.Contains("10.000 dB",all.Message);
        Assert.Equal(-13.8,Mixer.CheckLevels(new(-13.8,-1,-10,-21),[]).Loudness);
    }

    [Then("whole-cut verification and drawing need not start")]
    public void BeforeDrawing()
    {
        Assert.False(File.Exists(Output("checks/clearance.json")));
        Assert.False(File.Exists(Output("checks/pre-render.json")));
        foreach (string mode in new[]{"workprint","look","candidate"})
        {
            var cut = Cut.At(Ctx,mode);
            Assert.False(File.Exists(cut.MoviePath));
            Assert.False(File.Exists(cut.FileAt("render.json")));
        }
        Assert.Equal(2,film.Calls);
    }

    [Then("a beat remains available for diagnosis")]
    public void ShortBeat()
    {
        var current=Directed.Prepare(Ctx,preview:true);
        Assert.True(current.Reused);
        Assert.Null(current.Mix);
        var result=RenderCut.Preview(Ctx,"greet");
        Assert.True(File.Exists((string)result.Artifacts["movie"]!));
        Assert.True(File.Exists(Output("work/detail/greet.preview.png")));
    }

    [Then("a successful probe never substitutes for final movie decoding")]
    public void BadMovie()
    {
        Mixer.CheckLevels(new(-15,-2,null,-10),[]);
        var movie=Output("candidate.mp4");
        Files.Write(movie,"bad movie");
        int previousCalls=film.Calls;
        Assert.ThrowsAny<Failure>(()=>Production.Listen(Ctx,Directed.Prepared(Ctx),movie,Output("checks"),supplied:film));
        Assert.Equal(previousCalls,film.Calls);
        Assert.False(File.Exists(Output("checks/audio-review.json")));
    }
}
