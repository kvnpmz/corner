using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature = "Produce and inspect a cut without losing previous work")]
public sealed class CutCheckSteps : IDisposable
{
    readonly DirectoryInfo folder = Directory.CreateTempSubdirectory("cut-");
    readonly JsonObject[] shots =
    [
        Data.Object(new {id="first",start=0,end=4,visible=new[] {"G"}}),
        Data.Object(new {id="other",start=4,end=6,visible=new[] {"M"}}),
        Data.Object(new {id="last",start=6,end=10,visible=new[] {"G","M"}}),
        Data.Object(new {id="insert",start=10,end=20,visible=new[] {"G"}})
    ];
    JsonObject[] Cut() => shots.SelectMany(s => Enumerable.Repeat(s,s.I("end")-s.I("start"))).ToArray();
    JsonArray events = [];
    Failure? shortMouth, jump;
    Context ctx = null!;
    Performance show = null!;
    JsonObject comparison = null!;
    string[] changes = [];
    int advanced;
    public void Dispose() => folder.Delete(true);

    Screening.Mouths Mouths(bool covered = false) =>
        new(events,Cut(),new HashSet<string> {"insert"},(_,_) => (100,100,.3),
            (f,box) => covered && f == 6 && box == new SubtitleBox(38,69,162,131));

    [Given("a speaker with seven visible frames across two shots and a hidden insert")]
    public void Speaker()
    {
        events = Data.Array(new[]
        {
            new {id="line",speaker="G",start=0,end=9},
            new {id="away",speaker="X",start=0,end=20}
        });
    }

    [When("a workprint or candidate build applies the standard mouth check")]
    public void Count() => shortMouth = Assert.Throws<Failure>(Mouths().Check);

    [Then("it stops before drawing the movie and names the line, shots and count")]
    public void Short() => Assert.Equal("line: mouth in first, last visible for 7 frames, need 8",shortMouth?.Message);

    [Then("the early and decoded counts use the same speaker, hidden shot and subtitle rules")]
    public void Decoded()
    {
        var full = Mouths();
        Assert.Equal(7,Enumerable.Range(0,20).SelectMany(full.At).Count(r => r.Key == "line"));
        Assert.Equal(["line"],full.Measured());
        Assert.Equal(shortMouth?.Message,Assert.Throws<Failure>(() => full.CheckLength("line")).Message);
        events[0]!["end"] = 20;
        var covered = Mouths(true);
        Assert.Equal(7,Enumerable.Range(0,20).SelectMany(covered.At).Count());
        Assert.Equal(["line"],covered.Covered().ToArray());
        Assert.Empty(covered.Measured());
        Mouths(true).Check();
    }

    [Then("an eighth visible frame satisfies only the length requirement")]
    public void Eight()
    {
        events[0]!["end"] = 20;
        Mouths().Check();
        var decoded = Mouths();
        Assert.Equal(8,Enumerable.Range(0,20).SelectMany(decoded.At).Count());
        decoded.CheckLength("line");
    }

    [Given("an earlier picture passed and a later failed attempt left it as the comparison")]
    public void Earlier()
    {
        ctx = new Context(Program.Home,["--project",folder.FullName]) { Episode = 56 };
        var cut = Gia.Cut.At(ctx,"candidate");
        Directory.CreateDirectory(cut.Destination);
        var board = Data.Object(new {shots,frames=20});
        SceneSetup setup = new(new JsonObject { ["actors"]=new JsonObject() },new());
        ScenePlan plan = new(setup,[],board,[],[],["jaw"]);
        Animation animation = new(["jaw"],new() { ["M"] = Animation.Rows(20,1) },[]);
        show = new(plan,animation,[],Cut().Select(s => new CameraRow(s.S("id"),new(0,1,4),new(0,1,0),40)).ToArray(),[]);
        Files.Save(Path.Combine(ctx.Out,"direction.json"),Data.Object(new {inputs=new {set="set-v1"}}));
        Files.Save(Path.Combine(ctx.Out,"shots.json"),board);
        Files.Write(Path.Combine(ctx.Out,"candidate.srt"),"");
        var first = CutChecks.Plan(ctx,show);
        Assert.Empty(first.Shots!);
        comparison = first.Now;
        string last = Path.Combine(ctx.Out,"work","last-picture.json");
        foreach (string status in new[] {"fail","pass","fail"})
        {
            Files.Write(cut.MoviePath,status);
            string sha = Files.Sha(cut.MoviePath);
            var record = comparison.DeepClone().AsObject();
            if (status == "fail") record["direction"] = "changed";
            Files.Save(cut.FileAt("render.json"),new {movie=sha,direction=record.S("direction")});
            Files.Save(cut.FileAt("checks.json"),new {status,full_decode="pass",sha256=sha});
            CutChecks.Remember(ctx,record,cut.Destination,cut.MoviePath);
            if (status == "pass") advanced++;
            Assert.Equal(advanced != 0,File.Exists(last));
        }
        Assert.True(JsonNode.DeepEquals(comparison,Files.Load(last)));
        if (!Kept.Fresh) Assert.Null(CutChecks.Plan(ctx,show).Shots);
        Files.Write(cut.MoviePath,"replaced");
        Files.Save(cut.FileAt("render.json"),new {movie=Files.Digest("pass"),direction=comparison.S("direction")});
        Files.Save(cut.FileAt("checks.json"),new {status="pass",full_decode="pass",sha256=Files.Digest("pass")});
        var change = comparison.Merge(Data.Object(new {marked=true}));
        CutChecks.Remember(ctx,change,cut.Destination,cut.MoviePath);
        Assert.True(JsonNode.DeepEquals(comparison,Files.Load(last)));
    }

    void Motion(int level)
    {
        var cut = Cut();
        var plain = new byte[180*320*3];
        var light = Enumerable.Repeat((byte)255,plain.Length).ToArray();
        var lettered = light.ToArray();
        for (int y=0;y<320;y++) lettered.AsSpan(y*180*3,90*3).Clear();
        var flash = Enumerable.Repeat((byte)level,plain.Length).ToArray();
        byte[] Image(int f) => f switch { <10 => plain, 270 => flash, 275 => lettered, _ => light };
        bool[] Mask(int f)
        {
            bool[] mask = new bool[180*320];
            if (f == 275) for (int y=0;y<320;y++) mask.AsSpan(y*180,90).Fill(true);
            return mask;
        }
        CutChecks.Jumps(56,cut,Enumerable.Range(6,294).Select(f => (f,Image(f))),180,320,Mask);
    }

    [When("the build scans the changed shots alongside the first checks")]
    public void Scan()
    {
        var receipt = Files.Load(Path.Combine(ctx.Out,"direction.json")).Obj();
        var track = new SubtitleTrack([],show.Plan.Board.A("shots"));
        string[] Changed() => CutChecks.Changed(comparison,CutChecks.Fingerprint(ctx,show,receipt,track));
        Assert.Empty(Changed());
        receipt.O("inputs")["script.md"] = "changed";
        receipt.O("inputs")["sound.lua"] = "changed";
        Assert.Empty(Changed());
        show.Cameras[5] = show.Cameras[5] with {Fov = 55};
        Assert.Equal(["other"],Changed());
        show.Plan.Beats["nod"] = Data.Object(new {start=4,end=7});
        Assert.Equal(["other","last"],Changed());
        show.Animation.Actors["M"][9][0] = .2;
        track = new SubtitleTrack([Data.Object(new {text="Run.",start=10,end=14})],show.Plan.Board.A("shots"));
        Assert.Equal(["other","last","insert"],Changed());
        receipt.O("inputs")["set"] = "new";
        changes = Changed();
        shots[^1]["end"] = 300;
        Motion(255);
        Motion(230);
        using var ready = new ManualResetEventSlim(false);
        bool stopped = false;
        jump = Assert.Throws<Failure>(() => RenderCut.RunChecks(token =>
        {
            ready.Set();
            stopped = token.WaitHandle.WaitOne(TimeSpan.FromSeconds(10));
            token.ThrowIfCancellationRequested();
        },_ =>
        {
            Assert.True(ready.Wait(TimeSpan.FromSeconds(10)));
            Motion(229);
        }));
        Assert.True(stopped);
    }

    [Then("it ignores cuts and the subtitle areas on both pictures")]
    public void MotionScanned() => Assert.Equal(["other","last","insert","first"],changes);

    [Then("excessive change stops the build and identifies the shot and frames")]
    public void MotionStopped()
    {
        Assert.Contains("large_changes insert",jump?.Message);
        Assert.Contains("frames 270 to 271",jump?.Message);
    }

    [Then("a first workprint needs no comparison")]
    public void First()
    {
        Assert.Empty(CutChecks.Changed(null,comparison));
        var last = Path.Combine(ctx.Out,"work","last-picture.json");
        Files.Write(last,"{");
        Assert.Empty(CutChecks.Plan(ctx,show).Shots!);
        var work = Gia.Cut.At(ctx,"workprint");
        Files.Save(work.FileAt("checks/checks.json"),new {status="pass",full_decode="pass"});
        Assert.Equal(shots.Select(s => s.S("id")),CutChecks.Plan(ctx,show).Shots);
    }
}
