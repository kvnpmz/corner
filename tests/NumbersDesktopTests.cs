using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class NumbersDesktopTests
{
    static JsonNode? Probe(NumbersFixture f) => FirefoxPage.Visit(f.Store,"https://www.instagram.com/",page=>page.Read("document.title"));

    [Fact]
    public void ASeparateConsoleIsClosedOnlyAfterAnAcknowledgedRead()
    {
        using var f=new NumbersFixture();
        f.Configure();
        var s=f.Desktop;
        s.Reply=script=>
        {
            Assert.Contains("location.origin!==\"https://www.instagram.com\"",script);
            Assert.Contains("document.title",script);
            return Data.Object(new {data="Café 🎥"});
        };
        Assert.Equal("Café 🎥",Probe(f).Str());
        Assert.Equal(1,s.Returns);
        Assert.True(s.Clear);
        Assert.Equal("",s.Held);
        Assert.True(s.Close);
        Assert.Equal("terminal",s.Current);
    }

    [Fact]
    public void MissingRoutingAndUnapprovedPagesDoNotStartAnyHelper()
    {
        using var f=new NumbersFixture();
        Assert.Contains("desktop.json",Assert.Throws<Failure>(()=>Probe(f)).Message);
        f.Configure();
        foreach (string url in new[]{"https://www.instagram.com.example/","http://www.tiktok.com/","https://www.tiktok.com:8443/","https://bad@studio.youtube.com/"})
            Assert.Throws<CaptureProblem>(()=>FirefoxPage.Visit(f.Store,url,_=>false));
        Assert.Equal(0,f.Desktop.Checks);
        f.Desktop.Missing="wtype";
        Assert.Contains("wtype",Assert.Throws<CaptureProblem>(()=>Probe(f)).Message);
        Assert.Equal(0,f.Desktop.Starts);
    }

    [Theory]
    [InlineData("focus")]
    [InlineData("host")]
    [InlineData("clipboard")]
    public void StopBeforeReturnIfAnotherWindowTabOrClipboardTakesOver(string issue)
    {
        using var f=new NumbersFixture();
        f.Configure();
        f.Desktop.BeforePaste=s=>
        {
            if (issue=="focus") s.Current="terminal";
            if (issue=="host") s.Host="www.instagram.com.invalid";
            if (issue=="clipboard") s.Swap=true;
        };
        var error=Assert.Throws<CaptureProblem>(()=>Probe(f));
        Assert.Contains(issue switch {"focus"=>"focus","host"=>"console",_=>"Clipboard"},error.Message);
        Assert.Equal(0,f.Desktop.Returns);
        Assert.False(f.Desktop.Close);
        Assert.False(f.Desktop.Clear);
        if (issue=="clipboard") Assert.Equal("someone else's clipboard",f.Desktop.Held);
    }

    [Fact]
    public void LaterClipboardContentsBelongToTheUser()
    {
        using var f=new NumbersFixture();
        f.Configure();
        f.Desktop.AfterAnswer=s=>s.Held="new text";
        Assert.True(Probe(f).Bool());
        Assert.False(f.Desktop.Clear);
        Assert.Equal("new text",f.Desktop.Held);
    }

    [Fact]
    public void SignedOutOrInterruptedPagesAreLeftOpen()
    {
        using var f=new NumbersFixture();
        f.Configure();
        f.Desktop.Title="Sign in";
        Assert.Throws<DashboardSignIn>(()=>Probe(f));
        Assert.False(f.Desktop.Close);
        Assert.Equal(0,f.Desktop.Returns);
        using var moved=new NumbersFixture();
        moved.Configure();
        moved.Desktop.Reply=_=>Data.Object(new {error="signin"});
        Assert.Throws<DashboardSignIn>(()=>Probe(moved));
        Assert.False(moved.Desktop.Close);
        Assert.True(moved.Desktop.Clear);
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
        string Name(string suffix) => Path.Combine(downloads,NumbersStore.Handle+suffix+".zip");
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
