using Reqnroll;
using System.Text.Json.Nodes;

namespace Gia.Tests;

public abstract class VideoFixture : IDisposable
{
    protected readonly string root = Directory.CreateTempSubdirectory("video-").FullName;
    protected readonly Context ctx;
    protected readonly JsonArray events = Data.Array(new[]
    {
        new { id="a", start=0, end=4, startSample=21, endSample=6360, samples=6339 },
        new { id="b", start=6, end=10, startSample=9600, endSample=15999, samples=6399 }
    });
    protected readonly JsonObject board;
    protected string PathFor(string name) => Files.Inside(VideoCheck.Folder(ctx),name+".json");
    protected ProbeCases Probes(bool deep=false,bool replay=false) => new(PathFor("failures"),deep,replay);
    protected Constraints Rules(bool deep=false,bool replay=false) => new(Probes(deep,replay),board,events);

    protected VideoFixture()
    {
        ctx = new Context(Program.Home,["--project",root]) { Episode=34 };
        board = Compose(events);
    }

    protected static JsonObject Compose(JsonArray rows,int fps=30,int rate=48000)
    {
        int split=rows[1].Obj().I("start"), n=rows[1].Obj().I("end")+3;
        return Data.Object(new { frames=n,fps,rate,shots=new[]
        {
            new { id="one",start=0,end=split,lines=new[]{"a"} },
            new { id="two",start=split,end=n,lines=new[]{"b"} }
        }});
    }

    public void Dispose() => Directory.Delete(root,true);
}

[Binding]
[Scope(Feature="Check the real edit, invented variations and authored constraints")]
public sealed class VideoSteps : VideoFixture
{
    string fault="",rule="",expected="",key="";
    string[] gpu=["Maker","Device","Version"];
    Failure? problem;

    [Given(@"^the real scene has (.*)$")]
    public void Damage(string what)
    {
        VideoCheck.Match(board,events,board,events);
        fault = what;
    }

    [When("scene checking runs")]
    public void Compare()
    {
        JsonObject live = board.DeepClone().Obj();
        JsonArray current = events.DeepClone().Arr();
        switch (fault)
        {
            case "a gap in the shot list": live.A("shots")[1]!["start"]=7; expected="expected_start"; break;
            case "a rendered edit that disagrees with the saved one":
                live.A("shots")[0]!["end"]=5; live.A("shots")[1]!["start"]=5; expected="prepared edit"; break;
            case "duplicate line identifiers":
                current[1]!["id"]="a"; live.A("shots")[1]!["lines"]=new JsonArray("a"); expected="duplicate performance"; break;
            case "sample boundaries incompatible with frame timing":
                current[0]!["endSample"]=6401; current[0]!["samples"]=6380; expected="sample clock"; break;
            default: throw new ArgumentException(fault);
        }
        problem = Assert.Throws<Failure>(() => VideoCheck.Match(live,current,board,events));
    }

    [Then("it fails even if generated examples all work")]
    public void Rejected() => Assert.Contains(expected,problem!.Message);

    [Given(@"^an episode supplies a named (.*) on real scene observations$")]
    [Given(@"^a required (foley|dialogue) constraint$")]
    public void Named(string kind)
    {
        VideoCheck.ValidateBoard(board,events);
        rule = kind;
    }

    [When(@"^the checker encounters (.*) on a required frame$")]
    [When(@"^(no sound onset is found for the requested frame|a required timing change leaves stale shot membership)$")]
    public void BreakRule(string defect)
    {
        Action<Constraints> run;
        switch ((rule,defect))
        {
            case ("contact","a gap beyond tolerance"):
                run=c=>c.Contact("cup",(0,13),f=>(Vec.Zero,new Vec(0,0,f>=7 ? .011 : .01)),.01);
                expected="frame=7 distance=0.011"; break;
            case ("clearance","a signed distance below the minimum"):
                run=c=>c.Clearance("cup",(0,5),f=>f==4 ? -.001 : .01,0);
                expected="clearance=-0.001"; break;
            case ("ownership","no owner at the point of handoff"):
                run=c=>c.Ownership("cup",[(1,7,"table"),(7,11,"M")],f=>f==7 ? null : f<7 ? "table" : "M");
                expected="frame=7 owner=none"; break;
            case ("eyeline","a gaze outside the allowed angle"):
                run=c=>c.Eyeline("cup",(3,5),_ => (Vec.Zero,-Vec.UnitZ,Vec.UnitZ),10);
                expected="angle=180"; break;
            case ("continuity","a jump above the limit across a designated cut"):
                run=c=>c.Continuity("cup",f=>new JsonArray(0,0,f),[6],.5);
                expected="frames=5,6: jump=1"; break;
            case ("foley","no sound onset is found for the requested frame"):
                board["rate"]=44100; board["fps"]=24;
                run=c=>c.Foley("cup",1,()=>null,10,-15);
                expected="invalid onset"; break;
            case ("dialogue","a required timing change leaves stale shot membership"):
                run=c=>c.Dialogue("cup",_=>board,(-2,0),["a"]);
                expected="stale lines"; break;
            default: throw new ArgumentException(defect);
        }
        problem = Assert.Throws<FailedCase>(() => run(Rules()));
        var retry = Assert.Throws<FailedCase>(() => run(Rules(replay:true)));
        Assert.True(JsonNode.DeepEquals(((FailedCase)problem).Value,retry.Value));
    }

    [Then("the named rule fails")]
    [Then("the constraint fails instead of discarding the case")]
    public void Failed()
    {
        var failure = Assert.IsType<FailedCase>(problem);
        Assert.Equal(rule+".cup",failure.Property);
        Assert.Contains(expected,failure.Message);
        Assert.True(JsonNode.DeepEquals(Files.Load(PathFor("failures"))[failure.Property],failure.Value));
    }

    string CurrentKey() => VideoCheck.Fingerprint(ctx,new(),VideoCheck.Dependencies(ctx));

    [Given("a passing check is cached")]
    public void Passed()
    {
        Files.Write(Files.Inside(ctx.Film,"checks.lua"),"return { inputs = { 'tap.wav' } }");
        Files.Write(Files.Inside(ctx.Film,"tap.wav"),"impact 14");
        key = CurrentKey();
        VideoCheck.Remember(PathFor("pass"),key,VideoCheck.Dependencies(ctx),gpu,"shots=4 examples=40");
        Assert.Equal("shots=4 examples=40",VideoCheck.Cached(new(),PathFor("pass"),key,()=>gpu));
    }

    [When("the graphics identity changes")]
    public void Graphics() => gpu[1]="Different";

    [When("a declared sound input changes")]
    public void Sound()
    {
        Files.Write(Files.Inside(ctx.Film,"tap.wav"),"impact 17");
        var changed = CurrentKey();
        Assert.NotEqual(key,changed);
        key = changed;
    }

    [When("the saved result is corrupted")]
    public void Corrupt()
    {
        var record = Files.Load(PathFor("pass")).Obj();
        record["summary"]="shots=5";
        Files.Save(PathFor("pass"),record);
    }

    [Then("the earlier pass cannot substitute for the new check")]
    public void Miss() => Assert.Null(VideoCheck.Cached(new(),PathFor("pass"),key,()=>gpu));

}

public sealed class VideoTests : VideoFixture
{
    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void ReviewNotesDoNotChangeTheSceneUnlessDeclaredAsAnInput(bool deep)
    {
        var options=new VideoOptions(Deep:deep);
        string PathOf(string name) => Files.Inside(ctx.Film,name);
        string Key() => VideoCheck.Fingerprint(ctx,options,VideoCheck.Dependencies(ctx));
        Files.Write(PathOf("checks.lua"),"return {}");
        string[] device=["Maker","Graphics","Version"];
        string key=Key();
        VideoCheck.Remember(PathFor("pass"),key,VideoCheck.Dependencies(ctx),device,"shots=2 examples=12");
        Files.Write(PathOf("notes.md"),"The grip changed.\n");
        Assert.Equal(key,Key());
        File.AppendAllText(PathOf("notes.md"),"I checked the gesture again.\n");
        Assert.Equal("shots=2 examples=12",VideoCheck.Cached(options,PathFor("pass"),Key(),()=>device));
        foreach (var name in new[] {"script.md","brief.md","card.md","scene.lua","out/cameras.json"})
        {
            Files.Write(PathOf(name),"new");
            Assert.NotEqual(key,Key());
            Assert.Null(VideoCheck.Cached(options,PathFor("pass"),Key(),()=>device));
            File.Delete(PathOf(name));
            Assert.Equal(key,Key());
        }
        Files.Write(PathOf("checks.lua"),"return {inputs={'notes.md'}}");
        string declared=Key();
        File.AppendAllText(PathOf("notes.md"),"The last angle is clear.\n");
        Assert.NotEqual(declared,Key());
    }

    [Fact]
    public void FractionalClockRoundsForwardAndRespectsTheSignedOffset()
    {
        board["fps"]=24; board["rate"]=44100;
        Assert.Equal(1838,VideoCheck.Window(1,24,44100,true).Low);
        foreach (int sample in new[] {1813,1833}) Rules().Foley("tap",1,()=>sample,10,-15);
        foreach (int sample in new[] {1812,1834})
            Assert.Contains($"delta={sample-1823}",Assert.Throws<FailedCase>(()=>Rules().Foley("tap",1,()=>sample,10,-15)).Message);
        events[0]!["startSample"]=1; events[0]!["endSample"]=7350; events[0]!["samples"]=7349;
        events[1]!["startSample"]=11025; events[1]!["endSample"]=18375; events[1]!["samples"]=7350;
        void Resize() => Rules().Dialogue("fraction",a=>Compose(a,24,44100),(-3,3));
        foreach (var e in events.Select(Data.Obj))
        {
            Resize();
            e.Remove("startSample");
            e.Remove("endSample");
        }
        Resize();
    }

    [Fact]
    public void RetimingIsPrivateKeepsTheGapsAndRequiresBothEdges()
    {
        events[0]!["meta"] = new JsonObject { ["x"]=1 };
        string before = events.ToJsonString();
        var seen = new HashSet<(int,int)>();
        Rules().Dialogue("takes",a=> { a[0]!["meta"]!["x"]=0; return Compose(a); },(-2,3),check:(edit,shifted) =>
        {
            var a=shifted[0].Obj(); var b=shifted[1].Obj();
            Assert.Equal(1,a.O("meta").I("x"));
            Assert.Equal(21,a.I("startSample"));
            Assert.Equal(1600*a.I("end")-40,a.I("endSample"));
            Assert.Equal(3240,b.I("startSample")-a.I("endSample"));
            Assert.Equal(1600*b.I("end")-1,b.I("endSample"));
            Assert.Equal(b.I("end")+3,edit.I("frames"));
            seen.Add((a.I("end"),b.I("end")));
        });
        Assert.True(seen.IsSupersetOf([(2,8),(7,13),(4,8),(4,13)]));
        Assert.Equal(before,events.ToJsonString());
    }

    [Fact]
    public void ARequiredSingleFailureBetweenTheGeneratedExamplesMustBeFound()
    {
        board["frames"]=2000;
        foreach (bool deep in new[] {false,true})
        {
            var seen = new HashSet<int>();
            Rules(deep).Clearance("floor",(0,2000),f=> { seen.Add(f); return 1; },0);
            Assert.True(seen.IsSupersetOf([0,5,6,1000,1999]));
            int planned=deep ? 128 : 32;
            Assert.InRange(seen.Count,planned,planned+5);
        }
        var result=Assert.Throws<FailedCase>(()=>Rules().Clearance("needle",(0,2000),f=> f==1135 ? -1 : 0,0,true));
        Assert.Equal(1135,result.Value.Int());
    }

    [Fact]
    public void SavedFramesAreRetriedInIsolationAtTheNewBoundary()
    {
        var probes=Probes();
        var failure=Assert.Throws<FailedCase>(()=>probes.Frames("scene.frame",0,100,f=> { if(f>=17) throw new Failure("motion"); }));
        Assert.Equal(17,failure.Value.Int());
        probes.Save("direct.readback",33);
        var replay=Probes(replay:true);
        replay.FitFrames(12);
        var seen = new List<int>();
        replay.Frames("scene.frame",0,11,seen.Add);
        replay.Frames("direct.readback",0,8,seen.Add);
        replay.Frames("unused",0,10,seen.Add);
        replay.Complete();
        Assert.Equal(new[] {11,8},seen);
        Assert.Equal(17,Probes().Saved.I("scene.frame"));
        ctx.Episode=35;
        Assert.Throws<Failure>(()=>Probes(replay:true));
        Assert.Empty(Probes().Saved);
    }

    [Fact]
    public void ReservedDuplicateMissingAndFlakyPropertiesFail()
    {
        var probes=Probes();
        probes.Frames("unique",0,0,_=>{});
        Assert.Throws<Failure>(()=>probes.Frames("unique",0,0,_=>{}));
        Assert.Throws<Failure>(()=>probes.Frames("render",0,0,_=>{}));
        bool first=true;
        var flaky=Assert.Throws<Failure>(()=>probes.Frames("flaky",0,0,_=>
        {
            if (first) { first=false; throw new Failure("once"); }
        }));
        Assert.Contains("Unsteady",flaky.Message);
        Assert.Empty(probes.Saved);
        probes.Save("missing",6);
        Assert.Contains("missing",Assert.Throws<Failure>(()=>Probes(replay:true).Complete()).Message);
    }

    [Fact]
    public void CompareSubframesAndClockSettings()
    {
        var shifted=events.DeepClone().Arr();
        shifted[0]!["startSample"]=20;
        shifted[0]!["samples"]=6340;
        Assert.Contains("performances",Assert.Throws<Failure>(()=>VideoCheck.Match(board,shifted,board,events)).Message);
        var one=Data.Object(new {frames=12,shots=new[]{new {id="cut",start=0,end=12}}});
        var other=one.DeepClone().Obj();
        other["fps"]=24;
        Assert.Contains("prepared fps",Assert.Throws<Failure>(()=>VideoCheck.Match(other,[],one,[])).Message);
    }

    [Fact]
    public void RejectDegenerateSightlinesAndInvalidConstraints()
    {
        Assert.Throws<FailedCase>(()=>Rules().Eyeline("eye",(3,5),_ => (Vec.Zero,Vec.Zero,Vec.UnitX),10));
        Assert.Throws<FailedCase>(()=>Rules().Contact("bad",(0,1),_ => (Vec.Zero,new Vec(double.NaN)),1));
        Assert.Throws<Failure>(()=>Rules().Ownership("paper",[(0,7,"G"),(8,11,"M")],_=>"G"));
        Assert.Throws<Failure>(()=>Rules().Clearance("cup",(1,2),_=>1,double.NaN));
        Assert.Throws<Failure>(()=>Rules().Continuity("bad",_=>null,[0]));
    }
}
