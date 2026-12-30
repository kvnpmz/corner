using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class FilmIndexTests
{
    [Fact]
    public void BadInputNeverBecomesAQueryOrOverwritesOtherFiles()
    {
        using var scenario=new FilmIndexSteps();
        var project=scenario.Project;
        scenario.Released();
        Assert.Equal(3,project.Run("index","status").Code);
        scenario.Fill();
        foreach (var bad in new[]{"'","*,[]","a["+new string('z',201),string.Join(" ",Enumerable.Range(1,33))})
            Assert.Equal(2,project.Run("index","find",bad).Code);
        Assert.Equal("title",scenario.One("Going","home","--episode","7").S("kind"));
        Assert.Equal("card",scenario.One("RAIN").S("kind"));
        Assert.Empty(Assert.IsType<JsonArray>(project.Ok("index","find","' OR 1=1 --").Data["matches"]));
        Assert.Empty(Assert.IsType<JsonArray>(project.Ok("index","find","rain","--episode","6").Data["matches"]));
        Assert.Equal(2,project.Run("index","refill","--episode","7").Code);
        Assert.Equal(2,project.Run("index","film","7","--episode","7").Code);
        Assert.Equal(2,project.Run("index","refill","--local").Code);
        Assert.Equal(2,project.Run("index","status","extra").Code);
        Assert.Equal(2,project.Run("index","find").Code);
        Assert.Equal(2,project.Run("index","nothing").Code);
        var marker=project.Ctx.PathTo(".build/history/current");
        string keep=File.ReadAllText(marker);
        string script=Files.Sha(scenario.Script);
        File.Delete(marker);
        File.CreateSymbolicLink(marker,scenario.Script);
        Assert.Equal(3,project.Run("index","refill").Code);
        Assert.Equal(3,project.Run("index","status").Code);
        Assert.Equal(script,Files.Sha(scenario.Script));
        File.Delete(marker);
        Files.Write(marker,keep);
        Assert.Equal(1,project.Ok("index").Data["films"]);
    }

    [Fact]
    public void AChangedDatabaseCannotOfferAResultAndStaleEntriesDoNotSurviveRefill()
    {
        using var scenario=new FilmIndexSteps();
        var project=scenario.Project;
        scenario.Released();
        scenario.Fill();
        Files.Write(scenario.Index,"other answers");
        scenario.Stale();
        scenario.Restored();
        File.Delete(scenario.Movie);
        scenario.Stale();
        Assert.Equal(0,project.Ok("index","refill").Data["history"]);
        Assert.Empty(Assert.IsType<JsonArray>(project.Ok("index","find","rain").Data["matches"]));
        Assert.Equal(3,project.Run("index","film","7").Code);
    }

    [Fact]
    public void NoPublishedIndexFromBrokenSourceMaterial()
    {
        using var scenario=new FilmIndexSteps();
        scenario.Released();
        scenario.Fill();
        string shots=scenario.Source("shots.json");
        string original=File.ReadAllText(shots);
        Files.Save(shots,new { frames=6,shots=new[] { new { start=0,end=5 } } });
        Assert.Equal(3,scenario.Project.Run("index","refill").Code);
        scenario.StillHere();
        Files.Write(shots,original);
        var times=scenario.Source("performance.json");
        Files.Save(times,new[] { new { id="late",start=3,end=7 } });
        Assert.Equal(3,scenario.Project.Run("index","refill").Code);
        scenario.StillHere();
        File.Delete(times);
        File.CreateSymbolicLink(times,shots);
        Assert.Equal(3,scenario.Project.Run("index","refill").Code);
        scenario.StillHere();
    }

    [Fact]
    public void TheEarlierMovieAndALocalReleaseKeepSeparateRecordsForTheSamePart()
    {
        using var project=new ReleaseProject();
        var temp=project.At(".build","old-movie.mp4");
        Directory.CreateDirectory(Path.GetDirectoryName(temp)!);
        ProcessTool.Run("ffmpeg",["-loglevel","error","-f","lavfi","-i","color=c=blue:s=720x1280:r=30:d=0.1",
            "-f","lavfi","-i","anullsrc=r=48000:cl=stereo","-t","0.1","-c:v","libx264","-threads","1",
            "-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",
            "-movflags","+faststart","-c:a","aac",temp],project.Root).Require("movie");
        string sha=Files.Sha(temp);
        var release=project.Ready(16,c=>Files.Write(Path.Combine(c.Film,"notes.md"),
            $"## Candidate {sha}\nThe bounce lands on the beat.\n"),File.ReadAllBytes(temp));
        Assert.Equal(0,DeliveryTests.Run(release,sha:sha).Execute().Code);
        string old=project.At(".build","former"),path=Path.Combine(old,"films","part16.mp4");
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        ProcessTool.Run("ffmpeg",["-v","error","-f","lavfi","-i","color=c=red:s=108x192:r=30:d=0.2",
            "-an","-c:v","libx264","-threads","1","-pix_fmt","yuv420p",path],project.Root).Require("old movie");
        Files.Write(Path.ChangeExtension(path,".md"),"# Part 16 • In the pond\nStory • A fish and a frog.\n");
        Files.Save(Path.Combine(old,"history","index.json"),new { parts=new[] { new { part=16,layout="early-shared",
            master=new { sha256=Files.Sha(path) } } } });
        File.AppendAllText(project.At("gia.toml"),$"[paths]\ncorner = \"{old}\"\n");
        var git=project.Git("rev-parse","HEAD");
        Result Command(params string[] args) => IndexCommand.Run(new Context(project.Root,["index",..args]));
        var write=Command("refill");
        Assert.Equal(1,write.Data["history"]);
        Assert.Equal(1,write.Data["local"]);
        Assert.Equal(2,Assert.IsType<JsonArray>(Command("find","frog").Data["matches"]).Count);
        Assert.Single(Assert.IsType<JsonArray>(Command("find","frog","--local").Data["matches"]));
        var earlier=Assert.IsType<JsonObject>(Command("film","16").Data["film"]);
        var later=Assert.IsType<JsonObject>(Command("film","16","--local").Data["film"]);
        Assert.Equal(6,earlier.I("frames"));
        Assert.Equal(3,later.I("frames"));
        Assert.Equal("In the pond",earlier.S("title"));
        Assert.Equal("Rubber stamp",later.S("title"));
        Assert.Equal(Files.Sha(path),Command("frames","16","0,5").Data["sha256"]);
        Assert.Equal(sha,Command("frames","16","0,2","--local").Data["sha256"]);
        Assert.Equal(git,project.Git("rev-parse","HEAD"));
        Assert.Equal(sha,Files.Sha(project.At("masters","part16.mp4")));
    }

    [ArchiveFact]
    public void EveryOriginalReleaseIsIdentifiedAndHasItsOwnCard()
    {
        using var project=new PlanningProject();
        var settings=new Context(Program.Home,["index"]);
        File.AppendAllText(project.Ctx.PathTo("gia.toml"),
            $"[paths]\ncorner = \"{settings.Settings.Text("paths.corner")}\"\narchive = \"{settings.Settings.Text("paths.archive")}\"\n");
        var result=project.Ok("index","refill");
        Assert.Equal(56,result.Data["history"]);
        Assert.Equal(0,result.Data["local"]);
        Assert.Equal(94150L,result.Data["frames"]);
        Assert.Equal(1601,result.Data["shots"]);
        Assert.Equal(1100,result.Data["lines"]);
        var cards=Assert.IsType<JsonArray>(project.Ok("index","find","part").Data["matches"]);
        Assert.Equal(Enumerable.Range(1,56),cards.Select(x=>x.Obj().I("part")).Order());
        foreach (int n in new[]{1,2,3,7,10,11,16,17,18,19,29,34,43,44,49,52,56})
        {
            var row=Assert.IsType<JsonObject>(project.Ok("index","film",n.ToString()).Data["film"]);
            Assert.Equal(n,row.I("part"));
            string card=Path.Combine(settings.Settings.Text("paths.corner"),"films",$"part{n}.md");
            Assert.Equal(File.ReadAllText(card),row.S("card"));
            Assert.Equal(Files.Sha(Path.ChangeExtension(card,".mp4")),row.S("sha256"));
            Assert.Equal(n>1,row["script"]!=null);
            Assert.Equal(n>=3,row.A("shots").Count>0);
            Assert.Equal(n>=5,row.A("lines").Count>0);
            if (n<29) continue;
            var script=Files.Load(Path.Combine(settings.Settings.Text("paths.archive"),$"part{n}","performance.json")).Arr();
            Assert.Equal(script.Count,row.A("lines").Count);
            for (int i=0;i<script.Count;i++)
            {
                var expected=script[i].Obj();
                var actual=row.A("lines")[i].Obj();
                Assert.Equal(expected.I("start"),actual.I("start"));
                Assert.Equal(expected.I("end"),actual.I("end"));
                Assert.Equal(expected.S("id"),actual.S("id"));
                Assert.True(JsonNode.DeepEquals(expected["words"],actual["words"]));
            }
        }
        Assert.Equal(56,Assert.Single(Assert.IsType<JsonArray>(project.Ok("index","find","fern","--episode","56").Data["matches"])).Obj().I("part"));
    }
}
