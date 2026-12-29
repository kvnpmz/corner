using Microsoft.Data.Sqlite;
using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class BatchCaptureTests
{
    static string Repeat(BatchWorld sample,string target="../070000/youtube")
    {
        string retry=sample.Capture(sample.Now.AddHours(-1),sites:["instagram"]);
        string path=Files.Inside(retry,"status.json");
        var state=Files.Load(path).Obj();
        var previous=Files.Load(Files.Inside(sample.Root,Path.GetDirectoryName(retry)!,"070000","status.json")).Obj();
        state["youtube"]=previous.O("youtube").DeepClone();
        Files.Save(path,state);
        Directory.CreateSymbolicLink(Files.Inside(retry,"youtube"),target);
        return retry;
    }

    [Fact]
    public void TheBatchAndIndexCountEachObservationOnceAfterARetry()
    {
        using var sample=new BatchWorld();
        var studio=sample.Store;
        var initial=BatchResults.Load(studio);
        string run=Repeat(sample);
        var revised=BatchResults.Load(studio);
        Assert.Equal(3,initial.Captures.Length);
        Assert.Equal(4,revised.Captures.Length);
        Assert.Single(revised.Captures,c=>c.Site=="youtube");
        Assert.Equal(2,revised.Captures.Count(c=>c.Site=="instagram"));
        Assert.True(JsonNode.DeepEquals(initial.Posts[("youtube","yt0005")],revised.Posts[("youtube","yt0005")]));
        Assert.Equal(3,BatchResults.Load(studio,sample.Now.AddMinutes(-90)).Captures.Length);
        var result=NumbersIndex.Refill(studio.Context);
        Assert.Equal(2,result.Data["runs"]);
        Assert.Equal(5,result.Data["channels"]);
        Assert.Equal(8,result.Data["posts"]);
        var file=Files.Inside(studio.Analytics,"numbers.sqlite");
        using var conn=new SqliteConnection(new SqliteConnectionStringBuilder
            {DataSource=file,Pooling=false,Mode=SqliteOpenMode.ReadOnly}.ToString());
        conn.Open();
        using var read=conn.CreateCommand();
        read.CommandText="SELECT source FROM channels WHERE run=$retry AND site='youtube'";
        read.Parameters.AddWithValue("$retry",Path.GetRelativePath(studio.Analytics,run));
        Assert.Equal($"snapshots/{sample.Now:yyyy-MM-dd}/070000",read.ExecuteScalar());
        read.CommandText="SELECT COUNT(*) FROM posts WHERE site='youtube'";
        Assert.Equal(2L,read.ExecuteScalar());
    }

    [Theory]
    [InlineData("../070000/instagram")]
    [InlineData("../080000/youtube")]
    [InlineData("../090000/youtube")]
    [InlineData("../060000/youtube")]
    [InlineData("../../2026-12-17/070000/youtube")]
    public void BadReuseCannotAddEvidenceOrReplaceAValidIndex(string target)
    {
        using var sample=new BatchWorld();
        var studio=sample.Store;
        _=sample.Capture(sample.Now.AddDays(-1).AddHours(-2));
        _=sample.Capture(sample.Now,sites:["youtube"]);
        _=NumbersIndex.Refill(studio.Context);
        var file=Files.Inside(studio.Analytics,"numbers.sqlite");
        string prior=Files.Sha(file);
        Repeat(sample,target);
        Assert.Throws<Failure>(()=>BatchResults.Load(studio));
        Assert.Throws<Failure>(()=>NumbersIndex.Refill(studio.Context));
        Assert.Equal(prior,Files.Sha(file));
    }

    [Fact]
    public void AnUnverifiedOriginalIsNotEvidence()
    {
        using var sample=new BatchWorld();
        var studio=sample.Store;
        string run=Repeat(sample);
        string path=Files.Inside(sample.Root,Path.GetDirectoryName(run)!,"070000","status.json");
        var first=Files.Load(path).Obj();
        first.O("youtube")["status"]="incomplete";
        Files.Save(path,first);
        Assert.Throws<Failure>(()=>BatchPosts.Captures(studio));
        Assert.Throws<Failure>(()=>NumbersIndex.Refill(studio.Context));
        Assert.False(File.Exists(Files.Inside(studio.Analytics,"numbers.sqlite")));
    }

    [Fact]
    public void AllThreeVideoStrategiesAreNamedAndSwitchable()
    {
        Assert.Equal(["youtube","instagram","tiktok"],Parts.VideoPlatforms.Keys);
        Assert.IsType<YouTubePlatform>(Parts.VideoPlatforms["youtube"]);
        Assert.IsType<InstagramPlatform>(Parts.VideoPlatforms["instagram"]);
        Assert.IsType<TikTokPlatform>(Parts.VideoPlatforms["tiktok"]);
        Assert.Equal(Parts.VideoPlatforms.Keys,Parts.Strategies()["video_platform"]);
    }
}
