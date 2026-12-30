using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class NumbersDesktopTests
{
    static JsonNode? Probe(NumbersFixture f) => FirefoxPage.Visit(f.Store,"https://www.instagram.com/",page=>page.Read("document.title"));

    [Fact]
    public void TheSessionChecksTheDashboardAndClosesAfterAnAcknowledgedRead()
    {
        using var f=new NumbersFixture();
        f.Configure();
        f.Desktop.Reply=script=>
        {
            Assert.Contains("location.origin!==\"https://www.instagram.com\"",script);
            Assert.Contains("document.title",script);
            Assert.Contains("input[type=password]",script);
            return Data.Object(new {data="Café 🎥"});
        };
        Assert.Equal("Café 🎥",Probe(f).Str());
        Assert.Equal(2,f.Desktop.Reads);
        Assert.Equal(1,f.Desktop.Closed);
        Assert.Equal(["https://www.instagram.com/"],f.Desktop.Addresses);
    }

    [Theory]
    [InlineData("firefox")]
    [InlineData("geckodriver")]
    public void MissingRoutingAndUnapprovedPagesDoNotStartAnyHelper(string program)
    {
        using var f=new NumbersFixture();
        Assert.Contains("desktop.json",Assert.Throws<Failure>(()=>Probe(f)).Message);
        f.Configure();
        foreach (string url in new[]{"https://www.instagram.com.example/","http://www.tiktok.com/","https://www.tiktok.com:8443/","https://bad@studio.youtube.com/"})
            Assert.Throws<CaptureProblem>(()=>FirefoxPage.Visit(f.Store,url,_=>false));
        Assert.Equal(0,f.Desktop.Checks);
        f.Desktop.Missing=program;
        Assert.Contains(program,Assert.Throws<CaptureProblem>(()=>Probe(f)).Message);
        Assert.Equal(0,f.Desktop.Starts);
    }

    [Theory]
    [InlineData("origin")]
    [InlineData("secret data from site")]
    [InlineData("")]
    public void StopBeforeReadingIfNavigationFailsOrTheReplyIsMalformed(string reason)
    {
        using var f=new NumbersFixture();
        f.Configure();
        f.Desktop.Reply=_=>Data.Object(new {error=reason});
        var error=Assert.Throws<CaptureProblem>(()=>Probe(f));
        Assert.DoesNotContain("secret",error.Message);
        Assert.Equal(1,f.Desktop.Reads);
        Assert.Equal(1,f.Desktop.Closed);
        Assert.Equal(0,f.Desktop.Clicks);
    }

    [Fact]
    public void NoNavigationOutsideTheSignedInSite()
    {
        using var f=new NumbersFixture();
        f.Configure();
        FirefoxPage.Visit(f.Store,"https://www.tiktok.com/",page=>
        {
            foreach (string path in new[]{"//bad/","/\\bad","https://bad/","/\n/"})
                Assert.Throws<CaptureProblem>(()=>page.Go(path));
            Assert.Single(f.Desktop.Addresses);
            page.Go("/@realkevbase");
            Assert.Equal("https://www.tiktok.com/@realkevbase",f.Desktop.Addresses.Last());
            return true;
        });
    }

    [Theory]
    [InlineData(1)]
    [InlineData(2)]
    public void SignInChallengesStopTheReadAndCloseTheSession(int at)
    {
        using var f=new NumbersFixture();
        f.Configure();
        f.Desktop.Reply=_=>f.Desktop.Reads==at ? Data.Object(new {error="signin"}) : Data.Object(new {data=true});
        Assert.Throws<DashboardSignIn>(()=>Probe(f));
        Assert.Equal(at,f.Desktop.Reads);
        Assert.Equal(1,f.Desktop.Closed);
    }

    [Theory]
    [InlineData("signin",1)]
    [InlineData("origin",2)]
    public void TikTokOnlyRetriesAnEmptyAttemptWithoutASignInChallenge(string reason,int expected)
    {
        using var f=new NumbersFixture();
        f.Configure();
        f.Desktop.Reply=_=>Data.Object(new {error=reason});
        Assert.ThrowsAny<CaptureProblem>(()=>new TikTokPlatform().Collect(f.Store,f.Folder("tiktok"),f.Store.Today));
        Assert.Equal(expected,f.Desktop.Starts);
        Assert.Equal(expected,f.Desktop.Closed);
    }

    [Fact]
    public void GridsAreReadInChunksAndChangedResultsAreRefused()
    {
        using var f=new NumbersFixture();
        f.Configure();
        int size=181;
        f.Desktop.Reply=code=>
        {
            if (code.Contains("?.done")) return Data.Object(new {data=new object?[]{true,null,size}});
            return Data.Object(new {data=code.Contains("slice(0,180)") ? Enumerable.Range(1,180).ToArray() : [181]});
        };
        JsonArray Read() => FirefoxPage.Visit(f.Store,"https://www.tiktok.com/",p=>p.Grid());
        Assert.Equal(181,Read().Count);
        size++;
        Assert.Contains("changed",Assert.Throws<CaptureProblem>(()=>Read()).Message);
    }

    [Fact]
    public void OnlyANewCompleteVerifiedDownloadMayMoveIntoTheRun()
    {
        using var f=new NumbersFixture();
        f.Configure();
        string folder=f.Folder("youtube"),downloads=f.Desktop.Downloads;
        Directory.CreateDirectory(downloads);
        string Name(string suffix) => Path.Combine(downloads,"export-"+suffix+".zip");
        const string csv="Table data.csv";
        NumbersFixture.Zip(Name("earlier"),(csv,"title\nbefore"));
        FirefoxPage.Visit(f.Store,"https://studio.youtube.com/",page=>
        {
            page.Download(folder,"ok.zip",csv,()=>
            {
                File.WriteAllText(Name("broken"),"broken");
                NumbersFixture.Zip(Name("incomplete"),(csv,"title\nlater"));
                File.WriteAllText(Name("incomplete")+".part","pending");
                NumbersFixture.Zip(Name("valid"),(csv,"title\nfresh"));
                return true;
            });
            Assert.True(File.Exists(Name("earlier")));
            Assert.True(File.Exists(Name("incomplete")));
            Assert.False(File.Exists(Name("valid")));
            Assert.Equal("fresh",NumbersCsv.Native(f.Store.At(folder,"ok.zip")).Single()["title"]);
            Assert.Throws<CaptureProblem>(()=>page.Download(folder,"ok.zip",csv,()=>
            {
                NumbersFixture.Zip(Name("late"),(csv,"title\nother"));
                return true;
            }));
            Assert.True(File.Exists(Name("late")));
            return true;
        });
    }
}
