using System.Text;
using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class NumbersPlatformTests
{
    [Theory]
    [InlineData("youtube","Check YouTube export dates")]
    [InlineData("instagram","Incomplete Instagram data")]
    [InlineData("tiktok","watch-time panels")]
    public void OneFailedExportProducesAnIncompleteReport(string site,string expected)
    {
        using var f=new NumbersFixture();
        var route=new NumbersRoutes(f) {BadDates=true,MissingShares=true,UnavailablePanel=true};
        var result=route.Run(site);
        Assert.Equal(1,result.Code);
        var state=NumbersStore.State(f.Store.Runs().Single()).O(site);
        Assert.Equal("incomplete",state.S("status"));
        Assert.Contains(expected,state.S("reason"));
        Assert.Contains("incomplete",(string)result.Data["text"]!);
        Assert.Equal(1,f.Desktop.Closed);
        Assert.Equal(1,f.Desktop.Starts);
    }

    [Theory]
    [InlineData("youtube")]
    [InlineData("instagram")]
    [InlineData("tiktok")]
    public void EachRegisteredPlatformCanReplayASimulatedDashboard(string site)
    {
        using var f=new NumbersFixture();
        var result=new NumbersRoutes(f).Run(site);
        Assert.True(result.Code==0,(string)result.Data["text"]!);
        var state=NumbersStore.State(f.Store.Runs().Single()).O(site);
        Assert.Equal("ok",state.S("status"));
        Assert.Equal(1,f.Desktop.Starts);
        Assert.Equal(1,f.Desktop.Closed);
        Assert.Equal(2,f.Desktop.Checks);
        Assert.Equal(0,f.Run("reindex").Code);
    }

    [Fact]
    public void InstagramRangeMustMatchBothThePanelAndTheElapsedTime()
    {
        using var f=new NumbersFixture();
        string folder=f.Folder("instagram");
        var info=Data.Object(new {total_followers="42"});
        long Save(int days,int period) => InstagramPlatform.SaveAccount(f.Store,folder,info,[0,days*86400,period,NumbersRoutes.Account]);
        Assert.Throws<CaptureProblem>(()=>Save(90,90));
        Assert.Throws<CaptureProblem>(()=>Save(90,30));
        Assert.Equal(-60*86400,Save(30,30));
        var account=NumbersReport.Account(folder);
        Assert.Equal(1000,account.Views);
        Assert.Equal(42,account.Followers);
        Assert.False(File.Exists(f.Store.At(folder,"account_90d.csv")));
    }

    [Fact]
    public void InstagramUsesPriorMetadataOnlyForPostsWithPlaysAndSharesAndPreservesBlankSaves()
    {
        using var f=new NumbersFixture();
        string first=f.Folder("instagram"),folder=f.Folder("new");
        f.Store.Table(first,"reels_90d.csv",[Data.Object(new {shortcode=NumbersRoutes.Code,caption="Earlier caption",published_utc=NumbersStore.Utc(1200)})]);
        f.Store.Table(folder,"inventory_window.csv",[Data.Object(new {start=1000,end=1500})]);
        JsonArray grid=[],plays=[],shares=[];
        for (int i=0;i<6;i++)
        {
            string code="Sample_A"+i;
            grid.Add(new JsonArray(code,i.ToString(),1000+i,"clips","Caption "+i,0,0));
            plays.Add(new JsonArray(code,i,8,1,1000+i,i.ToString(),"Other"));
            shares.Add(new JsonArray(code,1,1000+i,i.ToString()));
        }
        plays.Add(new JsonArray(NumbersRoutes.Code,9,1,1,null,"11",null));
        void Save(string name,JsonArray rows) => f.Store.Write(f.Store.At(folder,name+".json"),rows.ToJsonString());
        Save("grid",grid);
        Save("plays",plays);
        Save("shares",shares);
        Assert.Equal(6,InstagramPlatform.Assemble(f.Store,folder)["saves"]);
        shares.Add(new JsonArray(NumbersRoutes.Code,0,null,"11"));
        Save("shares",shares);
        var missing=InstagramPlatform.Assemble(f.Store,folder);
        Assert.Equal(7,missing["saves"]);
        Assert.Equal(0,missing["shares"]);
        var reels=NumbersCsv.Read(folder,"reels_90d.csv");
        Assert.Equal("Earlier caption",reels[0]["caption"]);
        Assert.Equal("prior caption and publication time",reels[0]["metadata_source"]);
        Assert.Equal("0",reels[1]["likes"]);
        Assert.Equal("",reels[^1]["plays_rank"]);
        Assert.Equal("False",reels[^1]["top_5_by_plays"]);
        var leaders=NumbersCsv.Read(folder,"top5_by_plays.csv");
        Assert.Equal(["9","5","4","3","2"],leaders.Select(r=>r["views"]));
        Assert.Equal(["1","2","3","4","5"],leaders.Select(r=>r["plays_rank"]));
    }

    [Fact]
    public void TikTokReadsAcrossTheTurnOfTheYearAndRefusesAnOlderExport()
    {
        using var f=new NumbersFixture();
        string folder=f.Folder("tiktok");
        NumbersFixture.Zip(f.Store.At(folder,"dates.zip"),("a.csv","Date\nDecember 31\nJanuary 1\n"));
        Assert.Equal(2,TikTokPlatform.LoadDays(folder,"dates.zip","a.csv",new(2027,1,2),2).Count);
        Assert.Throws<CaptureProblem>(()=>TikTokPlatform.LoadDays(folder,"dates.zip","a.csv",new(2027,1,1),2));
    }

    [Fact]
    public void TikTokKeepsLiteralSmallPercentagesAndDistinguishesUnavailableCounts()
    {
        var post=Data.Object(new {video_id=NumbersRoutes.Video,url="sample",caption="test",format="Video",duration_seconds=55,date="2027-01-02"});
        var (panel,sources)=TikTokPlatform.ParsePanel(post,[NumbersRoutes.Panel,null,NumbersRoutes.Source]);
        Assert.Equal("0",panel.S("new_followers"));
        Assert.Equal("1.7",panel.S("watched_full_video_pct"));
        Assert.Equal("<0.1%",sources[^1].S("share_display"));
        string hidden=NumbersRoutes.Panel.Replace("6s","—").Replace("1.7%","Unavailable").Replace("followers\n0","followers\n—");
        var other=TikTokPlatform.ParsePanel(post,[hidden,null,null]);
        Assert.Equal("",other.Row.S("average_watch_time_seconds"));
        Assert.Equal("",other.Row.S("watched_full_video_pct"));
        Assert.Equal("",other.Row.S("new_followers"));
        Assert.Empty(other.Sources);
        Assert.Throws<CaptureProblem>(()=>TikTokPlatform.ParsePanel(post,["invalid",null,null]));
    }

    [Fact]
    public void YouTubeRequiresTheMetricColumnsAndUniqueUploadIds()
    {
        using var f=new NumbersFixture();
        string folder=f.Folder("youtube");
        string path=f.Store.At(folder,"content_90d.zip");
        void Export(string data) => NumbersFixture.Zip(path,("Totals.csv",NumbersRoutes.Days(f.Store.Today)),("Table data.csv",data));
        Export(NumbersRoutes.Table("Unused"));
        Assert.Throws<CaptureProblem>(()=>YouTubePlatform.Accounts(f.Store,folder));
        File.Delete(path);
        Export(NumbersRoutes.Table());
        Assert.Equal(f.Store.Today.AddDays(-90),YouTubePlatform.Accounts(f.Store,folder));
        var post=Data.Object(new {video_id=NumbersRoutes.Short,url="example",format="Short",date="2027-01-03"});
        Assert.Throws<CaptureProblem>(()=>YouTubePlatform.Recent(f.Store,folder,[post,post]));
        Assert.Equal(1,YouTubePlatform.Recent(f.Store,folder,[post]));
        var row=NumbersCsv.Read(folder,"recent_video_analytics.csv").Single();
        Assert.Equal("First, line\r\nSecond \"line\"",row["Video title"]);
    }

    [Fact]
    public void ACorruptMemberInvalidatesTheWholeDownload()
    {
        using var f=new NumbersFixture();
        string folder=f.Folder("youtube");
        string path=f.Store.At(folder,"bad.zip");
        NumbersFixture.Zip(path,("Table data.csv","a\n1\n"),("Other.csv","column\noriginal\n"));
        Assert.Equal("1",NumbersCsv.Native(path).Single()["a"]);
        byte[] bytes=File.ReadAllBytes(path);
        int offset=bytes.AsSpan().IndexOf(Encoding.UTF8.GetBytes("original"));
        Assert.True(offset>=0);
        bytes[offset]^=1;
        File.WriteAllBytes(path,bytes);
        Assert.Throws<CaptureProblem>(()=>NumbersCsv.Native(path));
    }
}
