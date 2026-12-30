using System.Globalization;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.FirefoxPage;
using static Gia.NumbersStore;

namespace Gia;

public sealed class TikTokPlatform : IVideoPlatform
{
    const string Home="https://www.tiktok.com";
    static readonly CultureInfo English=CultureInfo.InvariantCulture;

    public static JsonObject[] Profile(NumbersStore store,string folder,DateOnly day,JsonArray raw,JsonArray counts)
    {
        string first=Date(day.AddDays(-90));
        store.Table(folder,"profile.csv",[Data.Object(new {account="@"+Handle,observed_chicago=store.Stamp,
            followers=counts[0],following=counts[1],likes=counts[2]})]);
        List<JsonObject> rows=[];
        foreach (var item in raw.Select(Data.Arr))
        {
            if (item.Count!=11) throw new CaptureProblem("Unexpected TikTok profile grid");
            long epoch=long.Parse(NumbersCsv.Field(item[2]),English);
            string local=Local(epoch),date=local[..10];
            if (string.CompareOrdinal(date,first)<0) continue;
            string path=item[0].Str(),id=item[1].Str();
            if (!Regex.IsMatch(path,@"\A/@realkevbase/(video|photo)/[0-9]+\z") || !path.EndsWith("/"+id,StringComparison.Ordinal))
                throw new CaptureProblem("Unexpected TikTok ID");
            rows.Add(Data.Object(new {url=Home+path,date,caption=item[3],format=item[4],views=item[5],likes=item[6],
                comments=item[7],shares=item[8],saves=item[9],duration_seconds=item[10],published_chicago=local,
                published_utc=Utc(epoch),video_id=id}));
        }
        if (rows.Count==0 || rows.Select(r=>r.S("video_id")).Distinct().Count()!=rows.Count)
            throw new CaptureProblem("Incomplete TikTok inventory");
        var ordered=rows.OrderByDescending(r=>r.S("published_utc"),StringComparer.Ordinal).ToArray();
        store.Table(folder,"video_metrics_90d.csv",ordered);
        store.Inventory(folder,ordered);
        return ordered;
    }

    static bool Click(FirefoxPage page,string label)
    {
        if (!Truth(page.Read($$"""
            (()=>{if(!location.pathname.startsWith('/tiktokstudio/analytics'))return false;
            const e=[...document.querySelectorAll('body *')].findLast(e=>e.innerText==={{Quote(label)}}
            &&e.offsetWidth);if(!e)return false;e.click();return true})()
            """))) throw new CaptureProblem("TikTok control missing: "+label);
        page.Pause(.55);
        return true;
    }

    static void CollectZip(FirefoxPage page,NumbersStore store,string folder,DateOnly day,string tab,string member)
    {
        int length=tab is "Followers" or "Overview" ? 90 : 60;
        string file=tab.ToLowerInvariant()+"_"+length+"d.zip";
        if (Has(store.At(folder,file))) return;
        if (tab!="Overview")
        {
            Click(page,tab);
            page.Pause(1);
        }
        string current=page.Read(@"document.body.innerText.split('\n')[0]").Str();
        if (current!=$"Last {length} days")
        {
            if (!Regex.IsMatch(current,@"\ALast [0-9]+ days\z")) throw new CaptureProblem("Unexpected TikTok range selector");
            Click(page,current);
            if (length==60) Click(page,"Last 60 days");
            else
            {
                Click(page,"Custom");
                var dates=new[]{day.AddDays(-length),day.AddDays(-1)};
                if (!page.Script("calendar",dates.Select(d=>new object[]{d.ToString("MMMM yyyy",English),d.Day}).ToArray()))
                    throw new CaptureProblem("TikTok calendar missing");
                page.Pause(5);
                if (NumbersCsv.Field(page.Read("window.__reelCalendar"))!="ok")
                    throw new CaptureProblem("TikTok did not accept the requested dates");
            }
            page.Pause(1.5);
        }
        page.Download(folder,file,member,()=>
        {
            Click(page,"Download data");
            page.Wait("document.body.innerText.includes('Download "+tab+" data')",10,"Wrong TikTok download panel");
            Click(page,"CSV");
            return Click(page,"Download");
        });
    }

    public static List<Dictionary<string,string>> LoadDays(string folder,string file,string member,DateOnly day,int count)
    {
        var rows=NumbersCsv.Native(Files.Inside(folder,file),member);
        if (rows.Count!=count || rows.Where((r,i)=>r.GetValueOrDefault("Date")!=day.AddDays(i-count).ToString("MMMM d",English)).Any())
            throw new CaptureProblem("Check dates in "+file);
        return rows;
    }

    public static void Totals(NumbersStore store,string folder,DateOnly day)
    {
        var overview=LoadDays(folder,"overview_90d.zip","Overview.csv",day,90);
        var followers=LoadDays(folder,"followers_90d.zip","FollowerHistory.csv",day,90);
        var profile=NumbersCsv.Read(folder,"profile.csv").First();
        var row=Data.Object(new {start=Date(day.AddDays(-90)),end=Date(day.AddDays(-1))});
        foreach (string key in new[]{"Video Views","Profile Views","Likes","Comments","Shares"})
            row[key.ToLowerInvariant().Replace(' ','_')]=overview.Sum(item=>long.Parse(item[key],English));
        row["net_followers"]=followers.Sum(r=>long.Parse(r["Difference in followers from previous day"],English));
        row["followers_at_end"]=followers[^1]["Followers"];
        row["followers_current"]=profile["followers"];
        row["current_observed_chicago"]=profile["observed_chicago"];
        store.Table(folder,"account_90d.csv",[row]);
    }

    /// Keep displayed traffic shares verbatim and leave unavailable watch metrics empty.
    public static (JsonObject Row,JsonObject[] Sources) ParsePanel(JsonObject post,JsonArray detail)
    {
        if (detail.Count!=3) throw new CaptureProblem("Unexpected panel format");
        string[] lines=detail[0].Str().ReplaceLineEndings("\n").Split('\n',StringSplitOptions.TrimEntries | StringSplitOptions.RemoveEmptyEntries);
        if (lines.Length==0 || !Regex.IsMatch(lines[0],@"\A\d{1,2}/\d{1,2}/\d{4}\z")) throw new CaptureProblem("Missing post date");
        if (Array.IndexOf(lines,"Video views")!=6) throw new CaptureProblem("Unexpected panel format");
        string Metric(string key)
        {
            int i=Array.IndexOf(lines,key);
            if (i<0 || i+1>=lines.Length) throw new CaptureProblem("Unexpected panel format");
            return lines[i+1];
        }
        static string Count(string value) => Regex.IsMatch(value,@"\A[\d,]+\z") ? value.Replace(",","") : "";
        static string Numeric(string value,char suffix)
        {
            if (value.EndsWith(suffix)) value=value[..^1];
            return Regex.IsMatch(value,@"\A\d+(?:\.\d+)?\z") ? value : "";
        }
        string url=post["url"].Str(),video_id=post["video_id"].Str();
        var sources=Regex.Matches(detail[2]?.Str() ?? "",@"(?m)^([A-Za-z ]+)\n(<?\d+(?:\.\d+)?%)$")
            .Select(m=>Data.Object(new {video_id,url,source=m.Groups[1].Value,share_display=m.Groups[2].Value})).ToArray();
        var row=Data.Object(new {url,video_id,profile_date_chicago=post["date"].Str(),studio_posted_on=lines[0],
            studio_updated_on=detail[1],caption=post["caption"].Str(),format=post["format"].Str(),duration_seconds=post["duration_seconds"],
            video_views=Count(Metric("Video views")),likes=Count(lines[2]),comments=Count(lines[3]),shares=Count(lines[4]),
            saves=Count(lines[5]),total_play_time=Metric("Total play time"),average_watch_time_seconds=Numeric(Metric("Average watch time"),'s'),
            watched_full_video_pct=Numeric(Metric("Watched full video"),'%'),new_followers=Count(Metric("New followers")),
            traffic_sources_display=string.Join(" | ",sources.Select(s=>s.S("source")+" "+s.S("share_display")))});
        return (row,sources);
    }

    public static List<string> SavePanels(NumbersStore store,string folder,JsonObject details)
    {
        var posts=NumbersCsv.Read(folder,"video_metrics_90d.csv").ToDictionary(r=>r["video_id"],NumbersCsv.Row);
        List<JsonObject> seen=[],traffic=[];
        List<string> skipped=[];
        foreach (var (id,item) in details)
        {
            try
            {
                var (row,sources)=ParsePanel(posts[id],item.Arr());
                seen.Add(row);
                traffic.AddRange(sources);
            }
            catch (Exception error) when (error is KeyNotFoundException or CaptureProblem or Failure) { skipped.Add(id); }
        }
        if (seen.Count>0)
        {
            store.Table(folder,"video_insights.csv",seen);
            store.Table(folder,"traffic_sources.csv",traffic,["video_id","url","source","share_display"]);
        }
        return skipped;
    }

    static string Panels(FirefoxPage page,NumbersStore store,string folder,JsonObject[] rows)
    {
        static long Views(JsonObject row) => Truth(row["views"]) ? long.Parse(NumbersCsv.Field(row["views"]),English) : 0;
        string[] ids=[..rows.Where(r=>r.S("format")=="Video").OrderByDescending(Views).Select(r=>r.S("video_id"))];
        if (ids.Length==0 || !page.Script("panels",ids)) throw new CaptureProblem("Cannot start watch-time collection");

        double start=page.Seconds;
        while (true)
        {
            page.Pause(12);
            var status=page.Read("(()=>{const a=window.__reelPanels;return [a.done,a.error,a.failed,Object.keys(a.rows).length]})()").Arr();
            if (status[1]?.ToString()=="signin") throw new DashboardSignIn("TikTok needs verification in Firefox.");
            bool error=Truth(status[1]),stop=Truth(status[0]) || error;
            int n=status[3].Int();
            if (stop || n%10<5)
            {
                var skipped=SavePanels(store,folder,page.Read("window.__reelPanels.rows").Obj());
                store.Progress($"TikTok watch-time panels: {n}");
                if (stop)
                {
                    var failed=status[2].Strings();
                    var unavailable=skipped.Union(failed).ToHashSet();
                    if (error || rows.Any(r=>unavailable.Contains(r.S("video_id")) && Views(r)>0))
                        throw new CaptureProblem($"TikTok could not read {skipped.Count+failed.Length} watch-time panels. Check video_insights.csv.");
                    return $"{n-skipped.Count} individual Studio panels. Unavailable watch metrics stay blank.";
                }
            }
            if (page.Seconds-start>Math.Max(600,rows.Length*15)) throw new CaptureProblem("TikTok watch-time collection timed out");

        }
    }

    public string Collect(NumbersStore store,string folder,DateOnly day)
    {
        try { return Attempt(store,folder,day); }
        catch (CaptureProblem e) when (e is not DashboardSignIn && !Directory.EnumerateFileSystemEntries(folder).Any())
        {
            return Attempt(store,folder,day);
        }
    }

    static string Attempt(NumbersStore store,string folder,DateOnly day) => Visit(store,Home+"/@"+Handle,page=>
    {
        for (int attempt=0;;attempt++)
        {
            page.Wait("document.body.innerText.includes('Edit profile') && location.pathname==='/@realkevbase'",
                message:"Open the signed-in TikTok @realkevbase profile");
            if (!Truth(page.Read("document.body.innerText.includes('Something went wrong')"))) break;
            if (attempt!=0) throw new CaptureProblem("TikTok profile did not load");
            page.Go("/@"+Handle);
        }
        if (!page.Script("tiktok",BatchStore.Chicago(day.AddDays(-90).ToDateTime(TimeOnly.MinValue)).ToUnixTimeSeconds()))
            throw new CaptureProblem("Wrong TikTok profile");
        var rows=Profile(store,folder,day,page.Grid(),page.Read("window.__reelRead.counts").Arr());
        page.Go("/tiktokstudio/analytics");
        page.Wait("document.body.innerText.includes('Download data')");
        CollectZip(page,store,folder,day,"Overview","Overview.csv");
        CollectZip(page,store,folder,day,"Followers","FollowerHistory.csv");
        Totals(store,folder,day);
        CollectZip(page,store,folder,day,"Viewers","Viewers.csv");
        CollectZip(page,store,folder,day,"Content","Content.csv");
        return Panels(page,store,folder,rows);
    });
}
