using System.Globalization;
using System.Text.Json.Nodes;

namespace Gia.Tests;

internal sealed class NumbersRoutes(NumbersFixture fixture)
{
    static readonly CultureInfo Invariant=CultureInfo.InvariantCulture;
    readonly DateOnly day=fixture.Store.Today;
    readonly NumbersScreen screen=fixture.Desktop;
    string grid="";
    bool video;
    int exported;
    public const string Short="SampleID001",Upload="SampleID002",Code="Sample_001";
    public static readonly string Video=new('5',20);
    public const string Panel="1/2/2027\n100\n2\n3\n4\n5\nVideo views\n100\nTotal play time\n0h:10m:00s\nAverage watch time\n6s\nWatched full video\n1.7%\nNew followers\n0\n";
    public const string Source="For You\n99.9%\nSearch\n<0.1%\n";
    public const string Account="Last 30 days\nViews\n1,000\nViews\nFollowers\n3%\nOthers\n97%\nInteractions\n12\nInteractions\nFollowers\n33%\nOthers\n67%\nExternal link taps\n2";
    public bool BadDates,MissingShares,UnavailablePanel;

    string FileName() => Path.Combine(screen.Downloads,NumbersStore.Handle+"-"+(++exported)+".zip");

    public static string Days(DateOnly day,bool wrong=false)
    {
        return "Date\n"+string.Concat(Enumerable.Range(-90,90).Select(i=>NumbersStore.Date(day.AddDays(wrong && i==-2 ? -3 : i))+"\n"));
    }

    public static string Table(string metric="Engaged views") =>
        "Content,Video title,Duration,Views,Subscribers,Watch time (hours),"+metric+",Subscribers gained,Subscribers lost,Average percentage viewed (%)\r\n"+
        "Total,,,10,2,4,5,3,1,60\r\n "+Short+" ,\"First, line\r\nSecond \"\"line\"\"\",59,7,1,2,3,1,0,62\r\n";

    object YouTube(string code)
    {
        if (code.Contains("Current subscribers")) return "1,234";
        if (code.Contains("Comma-separated values (.csv)"))
        {
            string file=FileName();
            if (exported is 1 or 5) NumbersFixture.Zip(file,("Totals.csv",Days(day,BadDates)),("Table data.csv",Table()));
            else NumbersFixture.Zip(file,("Table data.csv","Date,Views\n2027-01-03,1\n2027-01-04,3\n"));
        }
        if (code.Contains("/videos/upload") || screen.Addresses.Last().Contains("/videos/upload")) video=true;
        if (code.Contains("const rows=[...document.querySelectorAll('ytcp-video-row')"))
        {
            string[] text=["0:59","Public","Jan 3, 2027","Published","1,010","1,020"];
            return new object[]{new[]{new object[]{video ? Upload : Short,"An original sketch",text}},false};
        }
        return true;
    }

    object TikTok(string code)
    {
        if (code.Contains("data:(document.body.innerText.includes('Something went wrong')")) return false;
        if (code.Contains("window.__reelRead?.done")) return new object?[]{true,null,1};
        if (code.Contains("Object.values(window.__reelRead.rows)"))
            return new object[][]{["/@"+NumbersStore.Handle+"/video/"+Video,Video,Epoch(),"An original sketch","Video",70,3,2,1,4,59]};
        if (code.Contains("data:(window.__reelRead.counts)")) return new[]{"20","3","92"};
        if (code.Contains(@"innerText.split('\n')[0]")) return "Last 30 days";
        if (code.Contains("data:(window.__reelCalendar)")) return "ok";
        if (code.Contains("innerText===\"Download\""))
        {
            string name=FileName();
            string Dates(string readings) => string.Concat(Enumerable.Range(-90,90).Select(i=>
                day.AddDays(i).ToString("MMMM d",Invariant)+","+readings+"\n"));
            (string,string) table=exported switch
            {
                1=>("Overview.csv","Date,Video Views,Profile Views,Likes,Comments,Shares\n"+Dates("1,2,3,4,5")),
                2=>("FollowerHistory.csv","Date,Followers,Difference in followers from previous day\n"+Dates("2,-1")),
                3=>("Viewers.csv","Date,Viewers\nnow,1"),
                4=>("Content.csv","Date,Content\nnow,1"),
                _=>throw new InvalidOperationException()
            };
            NumbersFixture.Zip(name,table);
        }
        if (code.Contains("const a=window.__reelPanels")) return new object?[]{true,null,UnavailablePanel ? new[]{Video} : Array.Empty<string>(),1};
        if (code.Contains("data:(window.__reelPanels.rows)"))
            return UnavailablePanel ? new JsonObject() : new JsonObject { [Video]=new JsonArray(Panel,null,Source) };
        return true;
    }

    long Epoch() => BatchStore.Chicago(day.AddDays(-2).ToDateTime(new TimeOnly(12,0))).ToUnixTimeSeconds();

    object Instagram(string code)
    {
        long now=Epoch();
        if (code.Contains("slice(0,260)")) return NumbersStore.Handle+"\n1,234 followers\n50 posts\n10 following";
        if (code.Contains("data:(location.pathname)")) return "/"+NumbersStore.Handle+"/";
        if (code.Contains("business_manager") && code.Contains("External link taps"))
            return new object[]{now-30*86400,now,30,Account};
        if (code.Contains("match(/Last (?:7|14|30|90)")) return "Last 30 days";
        if (code.Contains("document.elementFromPoint")) return new[]{12,34};
        if (code.Contains("window.__reelRead?.done")) return new object?[]{true,null,grid=="profile" ? 2 : 1};
        if (code.Contains("data:(window.__reelRead.more)")) return false;
        if (code.Contains("Object.values(window.__reelRead.rows)"))
        {
            return grid switch
            {
                "profile"=>new object[][]{[Code,"100",now,"clips","An original sketch",7,3],["OldClip01","99",now-100*86400,"clips","Older",5,2]},
                "reels"=>new object[][]{[Code,110,4,5,now,"100","backup"]},
                "shares"=>new object?[][]{[Code,MissingShares ? null : 0,now,"100"]},
                "saves"=>new object?[][]{[Code,null,now,"100"]},
                _=>throw new InvalidOperationException()
            };
        }
        if (code.Contains("match(/\\n(Views|Shares|Saves|Plays|Accounts engaged)")) return "Views";
        if (code.Contains("\"mode\":\"profile\"")) grid="profile";
        if (code.Contains("\"mode\":\"reels\"")) grid="reels";
        if (code.Contains("\"metric\":\"shares\"")) grid="shares";
        if (code.Contains("\"metric\":\"saves\"")) grid="saves";
        return true;
    }

    public Result Run(string site)
    {
        fixture.Configure();
        Directory.CreateDirectory(screen.Downloads);
        screen.Reply=code=>
        {
            object answer=site switch
            {
                "youtube"=>YouTube(code),"instagram"=>Instagram(code),"tiktok"=>TikTok(code),
                _=>throw new InvalidOperationException()
            };
            return Data.Object(new {data=answer});
        };
        return NumbersCommand.Run(fixture.Context("pull","--platform",site),screen,Parts.VideoPlatforms);
    }
}
