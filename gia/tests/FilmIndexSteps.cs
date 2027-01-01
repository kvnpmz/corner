using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Read finished films from a disposable search index")]
public sealed class FilmIndexSteps : IDisposable
{
    internal readonly PlanningProject Project=new(7);
    internal string Movie => Project.Ctx.PathTo("prior/films/part7.mp4");
    internal string Script => Project.Ctx.PathTo("old/part7/part7/SCRIPT.md");
    internal string Source(string name) => Project.Ctx.PathTo("old/part7/part7",name);
    internal string Index="";
    string sha="";
    Dictionary<string,string> before=[];
    public void Dispose() => Project.Dispose();

    Dictionary<string,string> Inputs() => Project.Snapshot()
        .Where(e=>!e.Key.StartsWith(Project.Ctx.PathTo(".build")+"/",StringComparison.Ordinal))
        .ToDictionary(e=>e.Key,e=>e.Value);

    [Given("a released bus film and a new draft with the same number")]
    public void Released()
    {
        string prior=Project.Ctx.PathTo("prior");
        string archive=Project.Ctx.PathTo("old");
        File.AppendAllText(Project.Ctx.PathTo("gia.toml"),$"[paths]\ncorner = \"{prior}\"\narchive = \"{archive}\"\n");
        Directory.CreateDirectory(Path.GetDirectoryName(Movie)!);
        ProcessTool.Run("ffmpeg",["-v","error","-f","lavfi","-i","color=c=blue:s=108x192:r=30","-frames:v","6","-an",
            "-c:v","libx264","-threads","1","-pix_fmt","yuv420p",Movie],Project.Root).Require("ffmpeg");
        string card=Path.ChangeExtension(Movie,".md");
        Files.Write(card,"# Part 7 • Going home\nStory • The bus leaves before the rain starts.\n");
        Files.Save(Project.Ctx.PathTo("prior/history/index.json"),new { parts=new[] { new { part=7,
            layout="copied-core",master=new { sha256=Files.Sha(Movie) },card=new { sha256=Files.Sha(card) } } } });
        Files.Write(Script,"Gus • The traveller forgot the ticket.\n");
        Files.Save(Source("shots.json"),new { frames=6,shots=new[] { new { id="stop",start=0,end=6,location="Terminal",action="A bus rolls by." } } });
        Files.Save(Source("performance.json"),new[] { new { id=1,start=2,end=5,speaker="G",line="The traveller forgot the ticket.",words=new[]{0.0,0.02,0.04,0.05,0.08} } });
        Files.Write(Project.FileAt("card.md"),"# Part 7 • Earthquake\nNot yet released.");
        Files.Write(Project.FileAt("script.md"),"M • The sky is falling.\n");
        Files.Write(Project.FileAt("out/candidate_7.mp4"),"unreleased workprint");
        before=Inputs();
    }

    [When("the film index is refilled")]
    public void Fill()
    {
        var result=Project.Ok("index","refill");
        Assert.Equal(1,result.Data["history"]);
        Assert.Equal(0,result.Data["local"]);
        Assert.Equal(1,result.Data["shots"]);
        Assert.Equal(1,result.Data["lines"]);
        Assert.Equal(6L,result.Data["frames"]);
        Index=Assert.IsType<string>(result.Artifacts["index"]);
        sha=Files.Sha(Index);
    }

    internal JsonObject One(params string[] words) =>
        Assert.Single(Assert.IsType<JsonArray>(Project.Ok(["index","find",..words]).Data["matches"])).Obj();

    [Then("a search for the traveller gives the first frame of the line")]
    public void Match()
    {
        var row=One("traveller","ticket");
        Assert.Equal(7,row.I("part"));
        Assert.Equal("line",row.S("kind"));
        Assert.Equal("1",row.S("label"));
        Assert.Equal("history",row.S("source"));
        Assert.Equal(2,row.I("frame"));
        Assert.Equal(0,One("terminal").I("frame"));
    }

    [Then("the released story can be read without seeing the draft")]
    public void Original()
    {
        var doc=Assert.IsType<JsonObject>(Project.Ok("index","film","7").Data["film"]);
        Assert.Equal(Movie,doc.O("files").S("movie"));
        Assert.Equal(Files.Sha(Movie),doc.S("sha256"));
        Assert.Equal(Script,doc.O("files").S("script"));
        Assert.Equal(File.ReadAllText(Script),doc.S("script"));
        Assert.Equal("Going home",doc.S("title"));
        Assert.Equal("The traveller forgot the ticket.",doc.A("lines")[0].Obj().S("text"));
        Assert.Equal(5,doc.A("lines")[0].Obj().A("words").Count);
        Assert.DoesNotContain("Earthquake",doc.ToString());
        Assert.Empty(Assert.IsType<JsonArray>(Project.Ok("index","find","falling").Data["matches"]));
        Assert.Equal(3,Project.Run("index","film","7","--local").Code);
        Assert.Equal(before,Inputs());
    }

    [When("the archived script changes")]
    public void Change()
    {
        var time=File.GetLastWriteTimeUtc(Script);
        Files.Write(Script,File.ReadAllText(Script).Replace("ticket","parcel"));
        File.SetLastWriteTimeUtc(Script,time);
    }

    [Then("the stale search asks for a refill")]
    public void Stale()
    {
        var result=Project.Run("index","find","ticket");
        Assert.Equal(3,result.Code);
        Assert.Equal("gia index refill",Assert.Single(result.Next));
    }

    [Then("another refill finds the edited script")]
    public void Updated()
    {
        Fill();
        var row=One("parcel");
        Assert.Equal("script",row.S("kind"));
        Assert.Equal("1",row.S("label"));
    }

    [When("the search database is lost")]
    public void Lost()
    {
        File.Delete(Index);
        Stale();
    }

    [Then("the old movie still opens at the selected frames")]
    public void Sheet()
    {
        Result result=Project.Ok("index","frames","7","5,0,5");
        Assert.Equal([0,5],Assert.IsType<int[]>(result.Data["frames"]));
        Assert.Equal(Files.Sha(Movie),result.Data["sha256"]);
        Assert.True(Files.Singular(Assert.IsType<string>(result.Artifacts["sheet"])));
    }

    [Then("refilling restores the results without changing any part of the film")]
    public void Restored()
    {
        Fill();
        Match();
        Original();
    }

    [When("the original movie is replaced")]
    public void Replace() => Files.Write(Movie,"swapped bytes");

    [Then("the frame request and refill are refused")]
    public void Refused()
    {
        foreach (var result in new[]{Project.Run("index","frames","7","0"),Project.Run("index","refill")})
        {
            Assert.Equal(3,result.Code);
            Assert.Contains("Historical master changed",Assert.Single(result.Errors));
        }
    }

    [Then("the last successful index is still on disk")]
    public void StillHere()
    {
        Assert.Equal(sha,Files.Sha(Index));
        Assert.StartsWith(sha,File.ReadAllText(Project.Ctx.PathTo(".build/history/current")));
    }

    string privateIndex="",status="";
    Result combined=null!;

    [Given("a saved fictional day of viewing figures from three sites")]
    public void Saved()
    {
        using var sample=new NumbersFixture();
        Assert.Equal(0,sample.Run().Code);
        Assert.Equal(["youtube","instagram","tiktok"],sample.Calls);
        string root=Project.Ctx.PathTo("realkevbase_analytics");
        status=Files.Inside(root,Path.GetRelativePath(sample.Store.Root,sample.Store.Runs().Single()),"status.json");
        Directory.Move(sample.Store.Root,root);
        Assert.True(Files.Singular(status));
    }

    [When("both databases are rebuilt in one go")]
    public void Together()
    {
        combined=Project.Ok("index","refill","--json");
        Index=Assert.IsType<string>(combined.Artifacts["index"]);
        sha=Files.Sha(Index);
        privateIndex=Assert.IsType<string>(combined.Artifacts["numbers"]);
        Assert.True(Files.Singular(privateIndex));
    }

    [Then("the film and private readings can be found in their own databases")]
    public void Both()
    {
        Match();
        Assert.Equal(1,combined.Data["history"]);
        Assert.Equal(Project.Ctx.PathTo("realkevbase_analytics/numbers.sqlite"),privateIndex);
        if (OperatingSystem.IsLinux()) Assert.Equal(UnixFileMode.UserRead|UnixFileMode.UserWrite,File.GetUnixFileMode(privateIndex));
        var totals=Data.Node(combined.Data["numbers"]).Obj();
        Assert.Equal(1,totals.I("runs"));
        Assert.Equal(3,totals.I("channels"));
        Assert.Equal(3,totals.I("posts"));
        Assert.Empty(Assert.IsType<JsonArray>(Project.Ok("index","find","unique","caption").Data["matches"]));
        using var db=new Microsoft.Data.Sqlite.SqliteConnection($"Data Source={privateIndex};Mode=ReadOnly;Pooling=False");
        db.Open();
        using var cmd=db.CreateCommand();
        cmd.CommandText="SELECT count(DISTINCT site) FROM posts WHERE views=10";
        Assert.Equal(3L,cmd.ExecuteScalar());
    }

    [Then("a broken reading blocks a replacement and keeps both last good answers")]
    public void Preserve()
    {
        string first=Files.Sha(privateIndex);
        Files.Write(status,"{");
        var rejected=Project.Run("index","refill");
        Assert.NotEqual(0,rejected.Code);
        Assert.Contains("is not valid JSON",Assert.Single(rejected.Errors));
        StillHere();
        Assert.Equal(first,Files.Sha(privateIndex));
        Both();
    }
}
