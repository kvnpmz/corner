using System.Text.Json.Nodes;
using SkiaSharp;

namespace Gia.Tests;

public sealed class ReviewCommandTests : IDisposable
{
    readonly ReviewProject p=new();
    public void Dispose()=>p.Dispose();

    [Fact]
    public void SelectionUsesTheBoardAndPlansHaveNoPictureSideEffects()
    {
        p.Prepare(6,2);
        Files.Save(p.Local("shots.json"),new {frames=6,shots=new[] {new {id="arrival",start=0,end=2},new {id="turn",start=2,end=6}}});
        Files.Save(p.Local("events.json"),new {events=new[] {new {frame=1},new {frame=4}}});
        var checks=Files.Load(p.Check("checks.json")).Obj();
        checks["noncut_extrema_frame_value"]=Data.Object(new {motion=new[] {new[] {0,0},new[] {4,20}}});
        Files.Save(p.Check("checks.json"),checks);
        foreach (var (flags,expected) in new (string[],int[])[]
        {
            (["--shot","turn"],[2,4,5]),(["--overview"],[1,4]),(["--motion"],[0,1,3,4,5]),
            (["--frames","2,5,0"],[0,2,5]),(["--frames","0,turn"],[0,2,4,5]),
            (["--frames","1:5:2","--wide"],[1,3]),(["--contacts","--events","films/26/out/events.json"],[1,4])
        })
        {
            var plan=p.Review([..flags,"--sheet","--dry-run"]);
            Assert.Equal(expected,Data.Object(plan.Data).A("selected").Select(Data.Int).ToArray());
            Assert.False(File.Exists(p.Ctx.PathTo((string)plan.Artifacts["sheet"]!)));
        }
        foreach (string[] flags in new string[][] {["--frames","6"],["--shot","unknown"],["--line",", "],
            ["--line","song","--ask"," "],["--speech","--ask","What?"],["--events","bad"],["--shot","turn","--frame","1"]})
            Assert.Equal(2,Assert.Throws<Failure>(()=>p.Review(flags)).Code);
    }

    [Fact]
    public void ContactSheetsNeedTheFilmmakersListAndAnExplicitPathTakesPrecedence()
    {
        p.Prepare(6);
        int[] ContactFrames(params string[] options) =>
            Data.Object(p.Review(["--contacts","--sheet","--dry-run",..options]).Data).A("selected").Select(Data.Int).ToArray();
        var missing=Assert.Throws<Failure>(()=>ContactFrames());
        Assert.Equal(3,missing.Code);
        Assert.Contains(p.Local("contacts.json"),missing.Message);
        Files.Save(p.Local("contacts.json"),new[] {new {id="touch",frame=2}});
        Assert.Equal([2],ContactFrames());
        Files.Save(p.Local("events.json"),new {events=new[] {new {frame=1},new {frame=4}}});
        Assert.Equal([1,4],ContactFrames("--events","films/26/out/events.json"));
        Files.Save(p.Local("contacts.json"),new[] {new {frame="touch"}});
        Assert.Equal(2,Assert.Throws<Failure>(()=>ContactFrames()).Code);
        Assert.Equal([1,4],ContactFrames("--events","films/26/out/events.json"));
    }

    [Fact]
    public void SamplesLinkToTheRecordedPagesAndCropsRemainAtNativeResolution()
    {
        p.MovieFile(width:72,frames:30);
        Files.Write(p.Check("page.jpg"),"test");
        Files.Save(p.Check("pages.json"),new Dictionary<string,int[]> {["page.jpg"]=[4,5],["../outside.jpg"]=[4]});
        string[] request=["--frame","4","--crop","3,5,48,37"];
        var review=p.Review(request);
        Assert.Equal(["page.jpg"],Data.Object(review.Data).O("pages_for_frames").Keys());
        string path=p.Ctx.PathTo((string)review.Artifacts["frame"]!);
        using var frame=SKBitmap.Decode(path);
        Assert.Equal((48,37),(frame.Width,frame.Height));
        Assert.True(frame.GetPixel(0,0).Red>200);
        string before=Files.Sha(path);
        p.Review(request);
        Assert.Equal(before,Files.Sha(path));
        Files.Write(path,"different");
        Assert.Equal(3,Assert.Throws<Failure>(()=>p.Review(request)).Code);
        Assert.Equal("different",File.ReadAllText(path));
        var full=p.Review("--frame","15");
        using var image=SKBitmap.Decode(p.Ctx.PathTo((string)full.Artifacts["frame"]!));
        Assert.Equal((72,128),(image.Width,image.Height));
        Assert.Equal(2,Assert.Throws<Failure>(()=>p.Review("--crop","1,0,72,128")).Code);
    }

    [Fact]
    public void TheComparisonNamesDifferentShotsAndReusesFreshFrameHashes()
    {
        p.MovieFile(width:72,frames:30,sound:true);
        Directory.CreateDirectory(p.Local("versions"));
        File.Copy(p.Movie,p.Local("versions/before.mp4"));
        p.MovieFile("blue",72,30,true);
        var result=p.Review("--changes","--crop","0,0,48,48");
        Assert.True(File.Exists(p.Ctx.PathTo((string)result.Artifacts["sheet"]!)));
        var delta=Data.Object(result.Data).O("comparison");
        Assert.Equal(30,delta.I("changed_frames"));
        Assert.Equal(["wide"],delta.A("changed_shots").Strings());
        Assert.False(delta.B("audio_changed"));
        Assert.Equal(0,delta.I("hash_lists_reused"));
        Assert.Equal(2,Data.Object(p.Review("--changes").Data).O("comparison").I("hash_lists_reused"));
        Assert.Single(Data.Object(p.Review("--jitter").Data).A("jitter"));
    }

    [Fact]
    public void FailedWorkprintsProvideDiagnosticPicturesOnly()
    {
        p.MovieFile(width:72,frames:30);
        var work=Cut.At(p.Ctx,"workprint");
        Directory.CreateDirectory(Path.GetDirectoryName(work.MoviePath)!);
        File.Copy(p.Movie,work.MoviePath);
        string rel=Path.GetRelativePath(p.Ctx.Root,work.MoviePath);
        var bad=Files.Load(p.Check("checks.json")).Obj();
        bad["status"]="fail";
        bad["failures"]=new JsonArray("bad freeze");
        Files.Save(work.FileAt("checks.json"),bad);
        Assert.True(Data.Object(p.Review("--movie",rel,"--frame","2").Data).B("failed_preview"));
        Assert.Equal(3,Assert.Throws<Failure>(()=>p.Review("--movie",rel,"--overview")).Code);
        Assert.Equal(3,Assert.Throws<Failure>(()=>p.Review("--movie",rel,"--frame","2","--checks",work.FileAt("checks.json"))).Code);
        Files.Save(p.Check("checks.json"),bad);
        Assert.Equal(3,Assert.Throws<Failure>(()=>p.Review("--frame","2")).Code);
    }

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void ReviewingTheCandidateByEitherNameNeedsItsFingerprint(bool named)
    {
        p.Prepare();
        string[] flags=["--frames","4","--sheet","--dry-run"];
        if (named) flags=[..flags,"--movie",Path.GetRelativePath(p.Ctx.Root,p.Movie)];
        string side=p.Local("candidate.sha256");
        string recorded=File.ReadAllText(side);
        File.Delete(side);
        var missing=Assert.Throws<Failure>(()=>p.Review(flags));
        Assert.Equal(3,missing.Code);
        Assert.Contains("candidate.sha256",missing.Message);
        Assert.False(File.Exists(side));
        Files.Write(side,new string('1',64)+"  candidate.mp4\n");
        Assert.Equal(3,Assert.Throws<Failure>(()=>p.Review(flags)).Code);
        Files.Write(side,recorded);
        Assert.Equal(p.Sha,Data.Object(p.Review(flags).Data).S("sha256"));
    }

    [Fact]
    public void VoiceReportsRejectStaleHashesBadBoundsDuplicateRowsAndMissingFlags()
    {
        p.Prepare();
        var data=Files.Load(p.Check("audio-review.json")).Obj();
        foreach (var edit in new Action<JsonObject>[]
        {
            x=>x["sha256"]="different", x=>x.A("lines")[0]!["id"]="../elsewhere",
            x=>x.A("lines")[1]!["id"]="what", x=>x.A("lines")[2]!["startSample"]=true,
            x=>x.A("lines")[0]!["endSample"]=48001, x=>x.A("inspect").Add("notfound")
        })
        {
            var changed=data.DeepClone().AsObject();
            edit(changed);
            Files.Save(p.Check("audio-review.json"),changed);
            Assert.Equal(3,Assert.Throws<Failure>(()=>p.Review("--speech","--dry-run")).Code);
        }
    }
}
