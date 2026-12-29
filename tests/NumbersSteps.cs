using System.Globalization;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Read private video numbers and retry unfinished channels")]
public sealed class NumbersSteps : IDisposable
{
    readonly NumbersFixture fixture=new();
    Result result=null!;
    string initial="",saved="",history="",firstPath="",secondPath="",firstText="",secondText="";
    NumbersRoutes? route;
    string Latest => fixture.Store.Runs().First();
    string Folder(string site) => NumbersStore.Site(fixture.Store.Root,Latest,site);
    static string Text(Result result) => (string)result.Data["text"]!;
    public void Dispose() => fixture.Dispose();

    [Given("two channels succeeded and the first Instagram attempt failed")]
    public void Incomplete()
    {
        fixture.FirstFailure="instagram";
        Assert.Equal(1,fixture.Run().Code);
        initial=Latest;
        Assert.Equal("incomplete",NumbersStore.State(initial).O("instagram").S("status"));
    }

    [When("the owner asks twice more for today's numbers")]
    public void Retry()
    {
        fixture.Desktop.Advance();
        Assert.Equal(0,fixture.Run().Code);
        fixture.Desktop.Advance();
        result=fixture.Run();
        Assert.Equal(0,result.Code);
        Assert.Contains("Already captured",Text(result));
    }

    [Then("only Instagram is checked again")]
    public void OnlyOne() => Assert.Equal(["youtube","instagram","tiktok","instagram"],fixture.Calls);

    [Then("the earlier YouTube and TikTok tables stay in place")]
    public void Reused()
    {
        Assert.NotEqual(initial,Latest);
        foreach (string site in new[]{"youtube","tiktok"})
            Assert.Equal(fixture.Store.At(initial,site),Folder(site));
    }

    [Then("the latest report shows all three channels")]
    public void All()
    {
        Assert.All(NumbersStore.Sites,site=>Assert.Equal("ok",NumbersStore.State(Latest).O(site).S("status")));
        Assert.Contains("1 likely cross-posts",Text(result));
        Assert.True(File.Exists(fixture.Store.At(Latest,"matched_posts.csv")));
    }

    [Given("the Instagram dashboard needs the owner to sign in")]
    public void SignedOut()
    {
        fixture.OnRead=site=>
        {
            if (site=="instagram") throw new DashboardSignIn("Sign in to continue");
        };
    }

    [When("the simulated collector starts a day")]
    public void Start() => result=fixture.Run();

    [Then("the partial report keeps YouTube and records why Instagram stopped")]
    public void Partial()
    {
        Assert.Equal(1,result.Code);
        string report=NumbersStore.Read(fixture.Store.At("LATEST.md"));
        Assert.Contains("| YouTube |",report);
        Assert.Contains("Instagram · incomplete",report);
        Assert.Contains("Sign in to continue",report);
    }

    [Then("the TikTok dashboard stays closed")]
    public void Stopped() => Assert.Equal(["youtube","instagram"],fixture.Calls);

    [Given("an original baseline and a later complete capture")]
    public void Original()
    {
        fixture.Store.Write(fixture.Store.At("ANALYSIS.md"),"First review\n");
        Assert.Equal(0,fixture.Run().Code);
    }

    [When("the owner looks up both dates and their history")]
    public void LookUp()
    {
        string earlier=NumbersStore.Baseline,later=NumbersStore.Date(fixture.Store.Today);
        history=Text(fixture.Run("history"));
        firstPath=Text(fixture.Run("path","--date",earlier)).TrimEnd();
        secondPath=Text(fixture.Run("path","--date",later)).TrimEnd();
        firstText=Text(fixture.Run("report","--date",earlier));
        secondText=Text(fixture.Run("report","--date",later));
    }

    [Then("each date leads to the correct private report and folder")]
    public void Dated()
    {
        Assert.Contains("original baseline",history);
        Assert.Contains("Instagram 30d, 1 saves missing",history);
        Assert.Equal(fixture.Store.Root,firstPath);
        Assert.Equal(Latest,secondPath);
        Assert.Equal("First review\n\n",firstText);
        Assert.Equal(NumbersStore.Read(fixture.Store.At(Latest,"REPORT.md"))+"\n",secondText);
    }

    [Then("those lookups make no dashboard requests")]
    public void Offline()
    {
        Assert.Equal(0,fixture.Desktop.Checks);
        Assert.Equal(3,fixture.Calls.Count);
    }

    [Given("two simulated uploads with only one ID in the Studio export")]
    [Given("a simulated Instagram account confirms only thirty days")]
    [Given("a simulated TikTok profile with a Studio panel and four downloads")]
    public void Dashboard() => route=new(fixture);

    void Read(string site)
    {
        result=route!.Run(site);
        Assert.True(result.Code==0,Text(result));
    }

    [When("YouTube supplies the saved tables")]
    public void YouTube() => Read("youtube");

    [Then("both uploads remain and only the matching ID receives analytics")]
    public void Joined()
    {
        var uploads=NumbersCsv.Read(Folder("youtube"),"posts_90d.csv");
        var joined=NumbersCsv.Read(Folder("youtube"),"recent_video_analytics.csv").Single();
        Assert.Equal([NumbersRoutes.Short,NumbersRoutes.Upload],uploads.Select(r=>r["video_id"]));
        Assert.Equal(uploads[0]["url"],joined["url"]);
        Assert.Equal("1010",uploads[0]["views"]);
        Assert.Equal("7",joined["Views"]);
        Assert.Contains("1 of 2 displayed uploads",Text(result));
    }

    [When("Instagram supplies the account and post grids")]
    public void Instagram() => Read("instagram");

    [Then("the account report says thirty days and the inventory spans ninety days")]
    public void Ranges()
    {
        var window=NumbersCsv.Read(Folder("instagram"),"inventory_window.csv").Single();
        Assert.Equal(90*86400,long.Parse(window["end"],CultureInfo.InvariantCulture)-long.Parse(window["start"],CultureInfo.InvariantCulture));
        Assert.Contains("verified 30-day report",Text(result));
        Assert.Equal(4,fixture.Desktop.Clicks);
    }

    [Then("a known zero shares and an unavailable saves count stay distinct")]
    public void Attempts()
    {
        var reel=NumbersCsv.Read(Folder("instagram"),"reels_90d.csv").Single();
        Assert.Equal("0",reel["shares"]);
        Assert.Equal("",reel["saves"]);
    }

    [When("TikTok supplies the profile and panel")]
    public void TikTok() => Read("tiktok");

    [Then("the report uses the whole ID and keeps the displayed traffic threshold")]
    public void Sources()
    {
        var report=NumbersCsv.Read(Folder("tiktok"),"video_insights.csv").Single();
        Assert.Equal(NumbersRoutes.Video,report["video_id"]);
        Assert.Contains("Search <0.1%",report["traffic_sources_display"]);
    }

    [Then("the ninety daily rows determine the account totals")]
    public void Totals()
    {
        var account=NumbersCsv.Read(Folder("tiktok"),"account_90d.csv").Single();
        Assert.Equal("90",account["video_views"]);
        Assert.Equal("-90",account["net_followers"]);
        Assert.Equal(4,Directory.GetFiles(Folder("tiktok"),"*.zip").Length);
    }

    [Given("someone replaces the simulated clipboard before the console can read it")]
    public void Replace()
    {
        fixture.Configure();
        fixture.Desktop.Swap=true;
    }

    [When("the collector tries to read the dashboard title")]
    public void Title()
    {
        var error=Assert.Throws<CaptureProblem>(()=>FirefoxPage.Visit(fixture.Store,"https://www.tiktok.com/",p=>p.Read("document.title")));
        Assert.Contains("Clipboard changed",error.Message);
    }

    [Then("the collector stops before submitting a command or clearing the new clipboard")]
    public void NoEnter()
    {
        Assert.Equal("someone else's clipboard",fixture.Desktop.Held);
        Assert.False(fixture.Desktop.Clear);
        Assert.Equal(0,fixture.Desktop.Returns);
    }

    [Given("a complete private review with a damaged numbers index")]
    public void Damage()
    {
        Assert.Equal(0,fixture.Run().Code);
        saved=Text(fixture.Run("report"));
        fixture.Store.Write(fixture.Store.At("numbers.sqlite"),"broken");
        Assert.Equal(saved,Text(fixture.Run("report")));
    }

    [When("the owner rebuilds the numbers index offline")]
    public void Fill() => result=fixture.Run("reindex");

    [Then("all three post readings are indexed again and the saved review is unchanged")]
    public void Refreshed()
    {
        Assert.Equal(0,result.Code);
        Assert.Equal(3,result.Data["posts"]);
        Assert.Equal(saved,Text(fixture.Run("report")));
        Assert.Equal(0,fixture.Desktop.Checks);
    }
}
