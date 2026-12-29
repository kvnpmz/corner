using System.Text.Json.Nodes;
using Microsoft.Data.Sqlite;

namespace Gia.Tests;

public sealed class NumbersTests
{
    [Fact]
    public void DailyRetriesOnlyMissingChannelsThenMovesToAnotherDay()
    {
        using var f=new NumbersFixture {FirstFailure="instagram"};
        Assert.Equal(1,f.Run().Code);
        string first=f.Store.Runs().Single();
        string path=f.Store.At(first,"youtube","changes.csv");
        using var held=File.Open(path,FileMode.Open,FileAccess.Read,FileShare.ReadWrite|FileShare.Delete);
        f.Desktop.Advance();
        var retry=f.Run();
        Assert.Equal(0,retry.Code);
        Assert.Equal(["youtube","instagram","tiktok","instagram"],f.Calls);
        string latest=f.Store.Runs().First();
        Assert.Equal(f.Store.At(first,"youtube"),NumbersStore.Site(f.Store.Root,latest,"youtube"));
        if (OperatingSystem.IsLinux()) Assert.True(Files.SameDescriptor(held.SafeFileHandle.DangerousGetHandle().ToInt32(),path));
        Assert.Equal(1,NumbersStore.State(latest).O("instagram").I("missing_saves"));
        Assert.True(File.Exists(f.Store.At(latest,"matched_posts.csv")));
        Assert.Equal(0,f.Run().Code);
        Assert.Equal(4,f.Calls.Count);
        f.Desktop.Advance();
        Assert.Equal(0,f.Run("pull","--platform","tiktok").Code);
        Assert.Equal(["tiktok"],f.Calls.Skip(4));
        Assert.Equal(f.Store.At(first,"youtube"),NumbersStore.Site(f.Store.Root,f.Store.Runs().First(),"youtube"));
        f.Desktop.Now=f.Desktop.Now.AddDays(1);
        Assert.Equal(0,f.Run("daily").Code);
        Assert.Equal(["youtube","instagram","tiktok"],f.Calls.Skip(5));
        Assert.Equal("0",SavedNumbers.Read(f.Store.At(f.Store.Runs().First(),"youtube","changes.csv")).Single()["change"]);
        Assert.Equal(0,f.Desktop.Checks);
    }

    [Fact]
    public void PriorMissingReadingsAndNewPostsAreDifferentFromRealZeroes()
    {
        static JsonObject Value(int? views) => Data.Object(new {views});
        var rows=NumbersReport.Changed(new() {["a"]=Value(3),["b"]=Value(0),["c"]=Value(null)},
            new() {["a"]=Value(0),["b"]=Value(8),["c"]=Value(7),["d"]=Value(777)});
        Assert.Equal(new int?[]{8,-3,null,null},rows.Select(r=>r["change"]?.Int()));
        Assert.True(rows[2].B("first_seen"));
        Assert.False(rows[3].B("first_seen"));
    }

    [Fact]
    public void AmbiguousCaptionsAndInconsistentDurationsAreExcluded()
    {
        var data=NumbersStore.Sites.ToDictionary(site=>site,site=>Enumerable.Range(1,3).ToDictionary(i=>i.ToString(),
            i=>Data.Object(new {url=site+i,title="Unique title "+i,date="2027-01-01",duration=60,
                views=i,period_views=i>1 ? 10 : 5,studio_views=i>1 ? i : (int?)null})));
        JsonObject[] Match() => NumbersReport.Matches(data,"2027-01-02");
        Assert.Equal([1,1,3],Match().Select(r=>r.I("youtube_rank_among_matches")));
        Assert.Null(Match()[2]["tiktok_rank_among_matches"]);
        var item=data["tiktok"]["2"];
        item["duration"]=75;
        Assert.Equal(2,Match().Length);
        item["duration"]=61;
        Assert.Equal(3,Match().Length);
        data["tiktok"]["duplicate"]=item;
        Assert.Equal(2,Match().Length);
        item["date"]="2027-01-04";
        data["tiktok"].Remove("duplicate");
        Assert.Equal(2,Match().Length);
    }

    [Fact]
    public void InterruptedRetryDoesNotResurrectAnEarlierCompleteAttempt()
    {
        using var f=new NumbersFixture();
        Assert.Equal(0,f.Run().Code);
        f.Desktop.Advance();
        f.OnRead=_=>throw new OperationCanceledException();
        Assert.Equal(1,f.Run("pull","--platform","youtube").Code);
        var state=NumbersStore.State(f.Store.Runs().First());
        Assert.Equal("KeyboardInterrupt",state.O("youtube").S("reason"));
        Assert.Equal("ok",state.O("tiktok").S("status"));
        f.OnRead=null;
        f.Desktop.Advance();
        Assert.Equal(0,f.Run().Code);
        Assert.Equal(["youtube","youtube"],f.Calls.Skip(3));
    }

    [Fact]
    public void CancellationStopsBeforeTheNextDashboardAndPreservesLastGoodReport()
    {
        using var f=new NumbersFixture();
        Assert.Equal(0,f.Run().Code);
        string latest=f.Store.At("LATEST.md"),before=Files.Sha(latest);
        using var source=new CancellationTokenSource();
        f.Desktop.Cancel=source.Token;
        f.OnRead=_=>source.Cancel();
        f.Desktop.Advance();
        var stopped=f.Run("pull");
        Assert.Equal(1,stopped.Code);
        Assert.Equal(["youtube"],f.Calls.Skip(3));
        Assert.Equal(before,Files.Sha(latest));
        Assert.Contains("KeyboardInterrupt",(string)stopped.Data["text"]!);
        Assert.Equal("incomplete",NumbersStore.State(f.Store.Runs().First()).O("youtube").S("status"));
    }

    [Fact]
    public void MidnightEndsThePriorDay()
    {
        using var f=new NumbersFixture();
        f.OnRead=_=>f.Desktop.Now=f.Desktop.Now.AddDays(1);
        var partial=f.Run();
        Assert.Equal(1,partial.Code);
        Assert.Contains("Date changed",(string)partial.Data["text"]!);
        Assert.Equal(["youtube"],f.Calls);
        f.OnRead=null;
        Assert.Equal(0,f.Run().Code);
        Assert.Equal(["youtube","instagram","tiktok"],f.Calls.Skip(1));
    }

    [Theory]
    [InlineData("../123456/youtube")]
    [InlineData("../110000/instagram")]
    [InlineData("../../2027-01-05/110000/youtube")]
    [InlineData("../110100/youtube")]
    [InlineData("../110000/youtube/")]
    [InlineData("../110000/../110000/youtube")]
    public void OnlyCanonicalVerifiedEarlierSitesCanBeReused(string invalid)
    {
        using var f=new NumbersFixture();
        Assert.Equal(0,f.Run().Code);
        string original=f.Store.Runs().Single();
        string retry=f.Store.Folder(f.Store.At(Path.GetDirectoryName(original)!,"110100"));
        string link=Path.Combine(retry,"youtube");
        Directory.CreateSymbolicLink(link,invalid);
        Assert.Throws<Failure>(()=>NumbersStore.Site(f.Store.Root,retry,"youtube"));
        File.Delete(link);
        Directory.CreateSymbolicLink(link,"../110000/youtube");
        Assert.Equal(Path.Combine(original,"youtube"),NumbersStore.Site(f.Store.Root,retry,"youtube"));
        f.Store.Write(f.Store.At(original,"status.json"),"""{"youtube":{"status":"incomplete"}}""");
        Assert.Throws<Failure>(()=>NumbersStore.Site(f.Store.Root,retry,"youtube"));
    }

    [Fact]
    public void AClosedLockAndLinkedFilesCannotOverwriteARecord()
    {
        using var f=new NumbersFixture();
        using (f.Store.Claim()) Assert.Throws<Failure>(()=>f.Run());
        Assert.Empty(f.Calls);
        string keep=f.Store.At("keep.txt"),pointer=f.Store.At("LATEST.md");
        f.Store.Write(keep,"retain");
        File.CreateSymbolicLink(pointer,keep);
        Assert.Throws<Failure>(()=>f.Store.Write(pointer,"replace"));
        Assert.Equal("retain",File.ReadAllText(keep));
        Assert.Throws<Failure>(()=>f.Store.Write(Files.Inside(f.Project,"outside.txt"),"forbidden"));
        if (OperatingSystem.IsLinux())
        {
            Assert.Equal(UnixFileMode.UserRead|UnixFileMode.UserWrite,File.GetUnixFileMode(keep));
            Assert.Equal(UnixFileMode.UserRead|UnixFileMode.UserWrite|UnixFileMode.UserExecute,File.GetUnixFileMode(f.Store.Root));
        }
    }

    [Fact]
    public void ReindexUsesCanonicalSourcesAndDoesNotTrustExistingDatabaseContents()
    {
        using var f=new NumbersFixture {FirstFailure="instagram"};
        Assert.Equal(1,f.Run().Code);
        f.Desktop.Advance();
        Assert.Equal(0,f.Run().Code);
        var index=f.Run("reindex");
        Assert.Equal(2,index.Data["runs"]);
        Assert.Equal(5,index.Data["channels"]);
        Assert.Equal(3,index.Data["posts"]);
        string report=(string)f.Run("report").Data["text"]!;
        string db=f.Store.At("numbers.sqlite");
        f.Store.Write(db,"damaged database");
        Assert.Equal(report,f.Run("report").Data["text"]);
        Assert.Equal(3,f.Run("reindex").Data["posts"]);
        using (var sqlite=new SqliteConnection(new SqliteConnectionStringBuilder {DataSource=db,Pooling=false,Mode=SqliteOpenMode.ReadOnly}.ToString()))
        {
            sqlite.Open();
            using var cmd=sqlite.CreateCommand();
            cmd.CommandText="SELECT count(distinct source) FROM posts WHERE site='youtube'";
            Assert.Equal(1L,cmd.ExecuteScalar());
            cmd.CommandText="SELECT count(*) FROM exports WHERE name='changes'";
            Assert.Equal(3L,cmd.ExecuteScalar());
        }
        string before=Files.Sha(db);
        string yt=NumbersStore.Site(f.Store.Root,f.Store.Runs().First(),"youtube");
        f.Store.Write(f.Store.At(yt,"posts_90d.csv"),"url,date,title\nbad,2027-01-03,post\n");
        Assert.Throws<Failure>(()=>f.Run("reindex"));
        Assert.Equal(before,Files.Sha(db));
        Assert.Equal(report,f.Run("report").Data["text"]);
    }

    [Theory]
    [InlineData("history","--date","2027-01-01")]
    [InlineData("daily","--platform","tiktok")]
    [InlineData("pull","--platform","unknown")]
    [InlineData("report","--date","2027-02-30")]
    [InlineData("path","--date","2027-01-01")]
    [InlineData("report","--platform","youtube")]
    public void MisplacedOptionsAndMissingRunsStayOffline(string action,string flag,string value)
    {
        using var f=new NumbersFixture();
        Assert.Equal(2,Assert.Throws<Failure>(()=>f.Run(action,flag,value)).Code);
        Assert.Empty(f.Calls);
        Assert.Empty(f.Store.Runs());
        Assert.Equal(0,f.Desktop.Checks);
    }
}
