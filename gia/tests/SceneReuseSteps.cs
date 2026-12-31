using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Demonstrate that checks belong to this episode and this movie")]
public sealed class SceneReuseSteps : IDisposable
{
    readonly JobProject p=new();
    Context Context=>p.Context();
    string PathTo(string file)=>p.FileAt(33,"out/"+file);
    readonly JsonObject cues=Data.Object(new {cameras=new {wide=new[]{1,1,2,0,1,0,47}},beat="word.say.1"});
    readonly JsonObject line=Data.Object(new {id="say",text="A gift.",words=new[]{.1,.3}});
    readonly JsonObject inputs=new() { ["app/Picture/Movie.cs"]="engine",["sound.lua"]="original",["script.md"]="caption" };
    readonly JsonObject outputs=new() { ["animation.json"]="gestures",["candidate.srt"]="gift",["cameras.json"]="wide" };
    JsonObject initial=[],next=[],index=[];
    Retained keep=new();
    string evidence=>Verification.Receipt(Context,false);
    string mesh=>PathTo("checks/poses/pose.glb");
    public void Dispose()=>p.Dispose();

    JsonObject Keys(string card="GPU")
    {
        Files.Save(PathTo("cues.json"),cues);
        Files.Save(PathTo("performance.json"),new[]{line});
        inputs["scene.lua"]=Files.Sha(PathTo("cues.json"));
        outputs["cues.json"]=inputs.S("scene.lua");
        outputs["performance.json"]=Files.Sha(PathTo("performance.json"));
        Files.Save(PathTo("direction.json"),new {version=2,actors=new[]{"M"},operations=new JsonArray(),beats=new JsonObject(),
            tooling=new JsonObject(),inputs,outputs});
        return SceneReuse.Keys(Context,Verification.Plan(Context,Verification.Before),Data.Object(new {card}));
    }

    void Save()
    {
        initial=Keys();
        Assert.Equal(3,initial.Count);
        Files.Write(mesh,"geometry");
        Files.Save(PathTo("checks/poses/source.json"),new[]{new { name="pose.glb",sha256=Files.Sha(mesh) }});
        Files.Save(PathTo("checks/poses/blender.json"),new {count=1});
        Files.Save(PathTo("checks/poses/validation.json"),new {poses=1});
        Files.Save(PathTo("checks/clearance.json"),new {pass=true});
        var files=Directory.EnumerateFiles(PathTo("checks"),"*",SearchOption.AllDirectories);
        var hashes=files.ToDictionary(path=>Path.GetRelativePath(Context.Root,path),Files.Sha);
        var proof=Data.Object(new {episode=33,sha256=(string?)null,passed=Verification.Standard,evidence=hashes});
        index=SceneReuse.Seal(proof,initial);
        Assert.Equal(new Retained(),SceneReuse.Matches(Context,initial));
        Files.Save(evidence,index);
    }

    [Given("an unchanged performance with a revised subtitle")]
    public void Spelling()
    {
        Save();
        line["text"]="A gift!";
        inputs["script.md"]="revised";
        outputs["candidate.srt"]="gift!";
        next=Keys();
    }

    [When("the build verifies the next cut")]
    [When("the build checks the cut again")]
    public void Match()=>keep=SceneReuse.Matches(Context,next);

    [Then("it can keep the clearance and posed models from the last complete scene pass")]
    public void Clearance()
    {
        Assert.Equal(Files.Sha(PathTo("checks/clearance.json")),keep.Clearance);
        Assert.Equal(Files.Sha(PathTo("checks/poses/validation.json")),keep.Poses);
        Assert.True(keep.Timing);
        Assert.Equal(initial.S("staging"),next.S("staging"));
    }

    [Then("it checks the new lettering, coverage, script and soundtrack")]
    public void Captions()
    {
        Assert.False(keep.Picture);
        Assert.NotEqual(initial.S("picture"),next.S("picture"));
        var plan=Verification.Plan(Context,Verification.Before);
        var calls=new HashSet<string>();
        var round=new CheckRound(Context,plan,false,false);
        round.Evaluate(null,new HashSet<string>(),keep,step=>
        {
            calls.Add(step.Step.S("name"));
            Assert.False(step.Prior.Picture);
            step.Log("PASS films/33 checked");
        },()=>throw new InvalidOperationException());
        Assert.Equal(6,round.Report.I("passed"));
        Assert.True(calls.SetEquals(Verification.Standard));
        line["text"]="A car!";
        Assert.NotEqual(next.S("timing"),Keys().S("timing"));
        line["text"]="A gift!";
        line.A("words")[1]=.4;
        Assert.NotEqual(next.S("staging"),Keys().S("staging"));
        line.A("words")[1]=.3;
        inputs["sound.lua"]="quieter";
        Assert.True(JsonNode.DeepEquals(next,Keys()));
        inputs["library/music/score.wav"]="new mix";
        Assert.True(JsonNode.DeepEquals(next,Keys()));
        inputs["library/cast/marv.npz"]="other";
        Assert.NotEqual(next.S("picture"),Keys().S("picture"));
        inputs.Remove("library/cast/marv.npz");
        Assert.NotEqual(next.S("picture"),Keys("different chip").S("picture"));
    }

    [Then("a changed pose file or damaged verification record prevents reuse")]
    public void Tamper()
    {
        Files.Write(mesh,"other geometry");
        Assert.Equal(new Retained(),SceneReuse.Matches(Context,next));
        Files.Write(mesh,"geometry");
        Assert.Equal(keep,SceneReuse.Matches(Context,next));
        index.A("passed").RemoveAt(0);
        Files.Save(evidence,index);
        Assert.Equal(new Retained(),SceneReuse.Matches(Context,next));
        File.Delete(evidence);
        Assert.Equal(new Retained(),SceneReuse.Matches(Context,next));
    }

    [Given("that only a static camera changed")]
    public void Lens()
    {
        Save();
        cues.O("cameras").A("wide")[6]=48;
        outputs["cameras.json"]="wider";
        next=Keys();
    }

    [Then("the generated timing trials can stand while the live scene and audio are checked again")]
    public void Timing()
    {
        Assert.Equal(new Retained(Timing:true),keep);
        Assert.Equal(new[]{"timing"},initial.Keys().Where(key=>initial.S(key)==next.S(key)));
        using var film=new SceneTrialFilm();
        var checks=film.Probe();
        film.Timeline.Generated(checks,keep.Timing);
        Assert.Contains("retimed=retained",film.Timeline.Summary());
        Wave.WriteFloat(film.Mix,new float[32]);
        Assert.Contains("48 kHz stereo",Assert.Throws<Failure>(()=>film.Timeline.Playback(checks,film.Play,null)).Message);
    }

    [Then("saved counterexamples still run and a changed camera move needs new timing trials")]
    public void Replay()
    {
        using var film=new SceneTrialFilm();
        film.Probe().Save("direct.duration",Data.Object(new {line="say",delta=1}));
        var replay=film.Probe(replay:true);
        film.Timeline.Generated(replay,keep.Timing);
        replay.Complete();
        Assert.Equal(1,film.Timeline.Variations);
        cues.O("cameras")["wide"]=Data.Object(new {at=2,until=14});
        Assert.NotEqual(next.S("timing"),Keys().S("timing"));
        Assert.Equal(new Retained(),SceneReuse.Matches(Context,Keys()));
    }
}
