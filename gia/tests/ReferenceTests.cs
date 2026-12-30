using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class ReferenceTests
{
    [Fact]
    public void MultiLineDesignsAndApproximateSearch()
    {
        using var project = new PlanningProject();
        foreach (int n in new[] { 26,28 })
        {
            Files.Write(project.Ctx.PathTo("masters",$"part{n}.md"),$"“No plans today” in {(n == 26 ? "striped" : "plain")} shirts\n");
            Files.Write(project.Ctx.PathTo("films",n.ToString(),"costumes.lua"),"return 'NO PLANS\\nTODAY'\n");
        }
        Result Find(params string[] query) => project.Ok(["reference","find",..query]);
        var multiple = Find("no plans today");
        var rows = Data.Array(multiple.Data["matches"]!);
        Assert.Contains("Multiple films match",multiple.Summary.First());
        Assert.Equal(new[] { 28,26 },rows.Select(row => row.Obj().I("part")));
        Assert.Equal("films/26/costumes.lua:1",Assert.Single(rows[1].Obj().A("sources").Strings()));
        Files.Write(project.Ctx.PathTo("masters","part26.md"),"Worth copying • wanted poster, flyer (paper.lua wanted); shooting range, grass (grounds.lua outdoors)\n");
        Files.Write(project.Ctx.PathTo("masters","part27.md"),"Story • Marv finds a wanted poster of himself at the range\n");
        var poster = Find("wanted","poster");
        Assert.Equal(new[] { 26,27 },Data.Array(poster.Data["matches"]!).Select(row => row.Obj().I("part")));
        Assert.Contains("masters/part26.md • wanted poster, flyer • films/26/paper.lua wanted",poster.Summary);
        Assert.DoesNotContain("shooting",string.Join(" ",poster.Summary));
        var flyers = Find("flyers");
        Assert.Contains("paper.lua wanted",string.Join(" ",flyers.Summary));
        Assert.DoesNotContain("Close matches",flyers.Summary.First());
        var shooter = Find("shooter");
        Assert.Contains("Close matches",shooter.Summary.First());
        Assert.Contains("grounds.lua outdoors",string.Join(" ",shooter.Summary));
        foreach (var text in new[] { "outdoors","poster grass" })
            Assert.Contains("no matching film card",Assert.Single(project.Run("reference","find",text).Errors));
        Assert.Equal(3,project.Run("reference","accept","--style","26").Code);
        Assert.Equal(3,project.Run("reference","render").Code);
    }

    [Fact]
    public void CheckApprovalBeforeDecodingAndBindTheSheetToItsBytes()
    {
        using var project = new PlanningProject(26);
        var ctx = project.Ctx;
        var master = ctx.PathTo("masters","part26.mp4");
        Directory.CreateDirectory(Path.GetDirectoryName(master)!);
        ProcessTool.Run("ffmpeg",["-loglevel","error","-f","lavfi","-i","color=c=green:s=108x192:r=30",
            "-frames:v","4","-an","-c:v","libx264","-threads","1","-pix_fmt","yuv420p",master],project.Root).Require("ffmpeg");
        string sha = Files.Sha(master);
        Files.Save(ctx.PathTo("masters","part26.checks.json"),new
        {
            schema=2,contract=Contracts.Identity(26),episode=26,
            approval=new { episode=26,approved_sha256=sha },
            verified=new { status="ok",master_sha256=sha }
        });
        var sheet = project.Ok("reference","frames","26","2,0,2");
        Assert.Equal(sha,sheet.Data["sha256"]);
        Assert.Equal(new[] { 0,2 },Assert.IsType<int[]>(sheet.Data["frames"]));
        string path = Assert.IsType<string>(sheet.Artifacts["sheet"]);
        Assert.True(Files.Singular(path));
        Assert.Equal($"part26-{Files.Sha(path)[..16]}.png",Path.GetFileName(path));
        Assert.Equal(path,project.Ok("reference","frames","26","0,2").Artifacts["sheet"]);
        Assert.Equal(2,project.Run("reference","frames","26","1,").Code);
        Assert.Equal(2,project.Run("reference","frames","26",string.Join(',',Enumerable.Range(0,Selections.Most+1))).Code);
        Files.Write(master,"changed");
        var refused = project.Run("reference","frames","26","1");
        Assert.Equal(3,refused.Code);
        Assert.Contains("does not match its approval",Assert.Single(refused.Errors));
    }

    [Fact]
    public void PreserveHistoricalFingerprintsOnlyForTheHistoricalFilm()
    {
        using var project = new PlanningProject(17);
        var old = project.Ctx.PathTo("previous");
        File.AppendAllText(project.Ctx.PathTo("gia.toml"),$"[paths]\ncorner = \"{old}\"\n");
        var ctx = new Context(Program.Home,["--project",project.Root]);
        string movie = Path.Combine(old,"films","part17.mp4");
        Files.Write(movie,"first release");
        Files.Save(Path.Combine(old,"history","index.json"),new
        {
            parts=new[] { new { part=17,master=new { sha256=Files.Sha(movie) },layout="older" } }
        });
        Assert.Equal("older",Contracts.Released(ctx,17));
        Files.Write(movie,"changed release");
        Assert.Equal(3,Assert.Throws<Failure>(() => Contracts.Released(ctx,17)).Code);
        Files.Write(ctx.PathTo("masters","part17.mp4"),"remake");
        Assert.NotEqual(movie,Contracts.Master(ctx,17));
        Assert.Equal(3,Assert.Throws<Failure>(() => Contracts.Released(ctx,17)).Code);
    }
}
