using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Inspect a film and make the limits of review visible")]
public sealed class LookCommandInputsSteps : IDisposable
{
    readonly ReviewProject p=new();
    readonly string[] names=["app/Review/Viewing.cs","app/Review/ViewingServices.cs","app/Review/ViewingStudy.cs",
        "app/Review/ViewingRepair.cs","app/Commands/LookCommand.cs","guides/viewer.md"];
    readonly string[] batch=["house/batch-settings.lua","house/batch-questions.lua","house/batch-vocabulary.lua"];
    const string Shared="house/maths.lua";
    Context isolated=null!;
    string movie="";
    JsonObject tools=[],engine=[];
    readonly Performance show=new(MixFixture.Plan(),new Animation([],[],[]),[],[],[]);
    DateTime movieTime,renderTime;
    string receipt="";
    Cut Candidate => Cut.At(isolated,"candidate");
    public void Dispose()=>p.Dispose();

    [Given("a review movie that waits for the owner")]
    public void Waiting()
    {
        p.Prepare();
        movie=p.Sha;
        isolated=new Context(p.Ctx.Root,["gate","26"]) {Episode=26};
        foreach (string name in names.Concat(batch).Append(Shared))
        {
            string original=Files.Inside(Program.Home,name);
            Assert.True(File.Exists(original),name);
            Files.Write(isolated.PathTo(name),File.ReadAllText(original));
        }
        Files.Write(isolated.PathTo("app/Commands/Gate.cs"),"sealed class Gate {}");
        Files.Write(isolated.PathTo("app/Commands/ReviewCommand.cs"),"sealed class ReviewCommand {}");
        Files.Write(isolated.PathTo("library/cast/marv.npz"),"fixture cast");
        Files.Write(isolated.PathTo("shaders/light.glsl"),"fixture lighting");
        tools=Inputs.Tooling(isolated);
        engine=RenderCut.Hashes(isolated);
        Assert.Contains("app/Commands/Gate.cs",tools.Keys());
        Assert.Contains("app/Commands/ReviewCommand.cs",tools.Keys());
        foreach (string layer in Mixer.Layers) Files.Write(p.Local($"audio/{layer}.wav"),layer);
        Files.Write(p.Local("audio/sources.json"),"{}");
        var source=Directed.Binding(isolated);
        string path=p.Check("render.json");
        var report=Files.Load(path).Obj();
        report["mode"]="candidate";
        report["direction"]=source.S("direction");
        report["audio"]=source.S("mix");
        report["engine"]=engine.DeepClone();
        report["pipeline"]=Data.Object(new {renderer=Movie.Identity,meshWorkers=3,readbacks=3,encoderThread=true,encodedFrames=show.Plan.Frames});
        Files.Save(path,report);
        Files.Save(p.Check("candidate-engine.json"),engine);
        var before=DateTime.UtcNow.AddHours(-1);
        File.SetLastWriteTimeUtc(p.Movie,before);
        File.SetLastWriteTimeUtc(path,before);
        movieTime=File.GetLastWriteTimeUtc(p.Movie);
        renderTime=File.GetLastWriteTimeUtc(path);
        receipt=Files.Sha(path);
        Assert.True(Reusable());
    }

    bool Reusable() => RenderCut.Current(Candidate,Directed.Binding(isolated),RenderCut.Hashes(isolated),show.Plan.Frames);

    void ReuseWithoutRendering()
    {
        Assert.True(Reusable());
        var result=new Result();
        RenderCut.Render(Candidate,show,result);
        Assert.Equal("PASS reuse candidate "+p.Movie,Assert.Single(result.Summary));
        Assert.Equal(movie,p.Sha);
        Assert.Equal(movieTime,File.GetLastWriteTimeUtc(p.Movie));
        Assert.Equal(receipt,Files.Sha(p.Check("render.json")));
        Assert.Equal(renderTime,File.GetLastWriteTimeUtc(p.Check("render.json")));
        Assert.False(Directory.Exists(p.Local("versions")));
    }

    [When("the page or the program of the viewer changes")]
    public void Change()
    {
        foreach (var name in names)
        {
            Assert.True(Inputs.Telling(name));
            Assert.False(tools.ContainsKey(name));
            Assert.False(engine.ContainsKey(name));
            File.AppendAllText(isolated.PathTo(name),"\n\n");
        }
    }

    [When("the settings, the questions or the vocabulary of the batch change")]
    public void Settings()
    {
        Assert.Contains(Shared,engine.Keys());
        foreach (var name in batch)
        {
            Assert.True(Inputs.Telling(name));
            Assert.False(engine.ContainsKey(name));
            string path=isolated.PathTo(name);
            string text=File.ReadAllText(path);
            string changed=System.Text.RegularExpressions.Regex.Replace(text,"(\"(?:films_at_once|version)\",\\s*)([0-9]+)",
                m=>m.Groups[1].Value+(int.Parse(m.Groups[2].Value)+1)).Replace("\"ask\", \"","\"ask\", \"Test question. ");
            Assert.NotEqual(text,changed);
            File.WriteAllText(path,changed);
            ReuseWithoutRendering();
        }
    }

    [Then("the review movie stays valid and nothing is rendered again")]
    public void Current()
    {
        Assert.True(JsonNode.DeepEquals(tools,Inputs.Tooling(isolated)));
        Assert.True(JsonNode.DeepEquals(engine,RenderCut.Hashes(isolated)));
        Assert.Equal(movie,Ratchet.CandidateRecord(isolated,26).Checks.S("sha256"));
        ReuseWithoutRendering();
        string gate=isolated.PathTo("app/Commands/Gate.cs");
        string original=File.ReadAllText(gate);
        File.AppendAllText(gate,"\n");
        Assert.False(JsonNode.DeepEquals(tools,Inputs.Tooling(isolated)));
        Assert.False(JsonNode.DeepEquals(engine,RenderCut.Hashes(isolated)));
        Assert.False(Reusable());
        File.WriteAllText(gate,original);
        Assert.True(Reusable());
    }

    [Then("a change to a function that films share asks for a new movie")]
    public void SharedFunction()
    {
        foreach (string path in new[]{isolated.PathTo(Shared),isolated.PathTo("shaders/light.glsl"),
            isolated.PathTo("library/cast/marv.npz"),p.Local("audio/mix.wav"),p.Local("direction.json")})
        {
            var original=File.ReadAllBytes(path);
            File.AppendAllText(path,"\n");
            if (path==isolated.PathTo(Shared)) Assert.False(JsonNode.DeepEquals(engine,RenderCut.Hashes(isolated)));
            Assert.False(Reusable(),path);
            File.WriteAllBytes(path,original);
            Assert.True(Reusable(),path);
        }
    }
}
