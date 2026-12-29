using System.Globalization;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.FirefoxPage;

namespace Gia;

/// Check the channel, export Studio tables and join uploads by video ID.
public sealed class YouTubePlatform : IVideoPlatform
{
    const string Home="https://studio.youtube.com";
    const string Advanced="document.querySelector('yta-explore-app')";
    const string Pickers="[...document.querySelectorAll('yta-explore-app #column-picker-trigger')].filter(e=>e.offsetWidth)";
    const string Metrics="""
        (()=>{
        const wanted=['Average view duration','Average percentage viewed','Subscribers gained','Subscribers lost','Likes','Comments added','Shares','Unique viewers','Returning viewers','New viewers','Engaged views','Stayed to watch','Views','Watch time (hours)','Subscribers','Thumbnail impressions','Thumbnail click-through rate'];
        let all=[...document.querySelectorAll('form [role=checkbox][aria-label]')].filter(e=>e.offsetWidth);
        for(let name of wanted){const e=all.find(v=>v.ariaLabel===name);if(e?.getAttribute('aria-checked')==='false'&&e.getAttribute('aria-disabled')!=='true')e.click()}
        return all.filter(e=>e.getAttribute('aria-checked')==='true').map(e=>e.ariaLabel)})()
        """;
    const string Rows="""
        (()=>{const rows=[...document.querySelectorAll('ytcp-video-row')];
        if(!rows.length || !document.body.innerText.includes('realkevbase'))return false;
        return [rows.map(e=>[e.querySelector('a[href*="/video/"]')?.pathname.split('/')[2],
        e.querySelector('#video-title')?.innerText.trim(),e.innerText.split('\n')]),
        document.querySelector('#navigate-after')?.getAttribute('aria-disabled')==='false']})()
        """;

    /// Both sets of totals must be contiguous, even when the account exceeds ninety days.
    public static DateOnly Accounts(NumbersStore store,string folder)
    {
        List<JsonObject> rows=[];
        foreach (string period in new[]{"90d","lifetime"})
        {
            string file="content_"+period+".zip",path=store.At(folder,file);
            if (!NumbersStore.Has(path)) continue;
            var dates=NumbersCsv.Native(path,"Totals.csv").Select(r=>NumbersStore.Day(r["Date"])).Order().ToArray();
            if (dates.Length==0 || period=="90d" && dates.Length!=90 ||
                dates.Skip(1).Where((d,i)=>d.DayNumber!=dates[i].DayNumber+1).Any())
                throw new CaptureProblem("Check YouTube export dates");
            var total=NumbersCsv.Native(path).FirstOrDefault();
            List<string> fields=["Views","Subscribers","Watch time (hours)"];
            if (period=="90d") fields.AddRange(["Engaged views","Subscribers gained","Subscribers lost","Average percentage viewed (%)"]);
            if (total?.GetValueOrDefault("Content")!="Total" || fields.Any(k=>!total.ContainsKey(k)))
                throw new CaptureProblem("Missing YouTube metrics in "+file);
            var row=Data.Object(new {period,start_date=NumbersStore.Date(dates[0]),end_date=NumbersStore.Date(dates[^1])});
            foreach (var (key,value) in total)
                if (key is not ("Content" or "Video title" or "Duration" or "Video publish time")) row[key]=value;
            rows.Add(row);
        }
        if (rows.Count==0) throw new CaptureProblem("Missing YouTube content exports");
        store.Table(folder,"account.csv",rows,[..rows.SelectMany(r=>r.Keys()).Distinct()]);
        return NumbersStore.Day(rows[0].S("start_date"));
    }

    public static int Recent(NumbersStore store,string folder,IReadOnlyList<JsonObject> posts)
    {
        var full=NumbersCsv.Native(store.At(folder,"content_90d.zip"));
        var byId=new Dictionary<string,JsonObject>();
        foreach (var row in full.Skip(1))
            if (!string.IsNullOrEmpty(row.GetValueOrDefault("Video title"))) byId[row["Content"].Trim()]=NumbersCsv.Row(row);
        store.Table(folder,"all_video_analytics_90d.csv",byId.Values);
        if (posts.Count==0 || posts.Select(p=>p.S("video_id")).Distinct().Count()!=posts.Count)
            throw new CaptureProblem("Missing or duplicate YouTube inventory");
        store.Table(folder,"posts_90d.csv",posts);
        List<JsonObject> rows=[];
        foreach (var post in posts)
            if (byId.TryGetValue(post.S("video_id"),out var item))
                rows.Add(Data.Object(new {url=post.S("url"),format=post.S("format"),content_list_date=post.S("date")}).Merge(item));
        if (rows.Count==0) throw new CaptureProblem("No recent YouTube IDs in the report");
        store.Table(folder,"recent_video_analytics.csv",rows);
        return rows.Count;
    }

    sealed class Studio(FirefoxPage page,string channel,string folder)
    {
        bool Text(string label)
        {
            page.Wait($$"""
                (()=>{if(!location.pathname.startsWith({{Quote(channel+"/analytics/")}}))return false;
                const e=[...document.querySelectorAll('body *')].findLast(e=>e.innerText?.trim()==={{Quote(label)}}&&e.offsetWidth);
                if(!e)return false;e.click();return true})()
                """,10,"Missing YouTube control: "+label);
            page.Pause(.7);
            return true;
        }

        void Trigger(string selector)
        {
            if (!Truth(page.Read("(()=>{let t="+selector+";if(!t?.offsetWidth)return false;"+
                "(t.querySelector('.dropdown-trigger-text')||t).click();return true})()")))
                throw new CaptureProblem("YouTube picker not visible");
            page.Front(1);
        }

        void SelectRange(string name)
        {
            Trigger("document.querySelector('yta-explore-app #picker-trigger')");
            Text(name);
            page.Front(2);
            page.Wait(Advanced+"?.innerText.includes("+Quote(name)+")",message:"Wrong Studio date range");
        }

        void Export(string file) => page.Download(folder,file+".zip","Table data.csv",()=>
        {
            if (!Truth(page.Read("""
                (()=>{const app=document.querySelector('yta-explore-app');
                const e=app?.querySelector('#export-button[aria-label="Export current view"]');
                if(!app?.innerText.includes('realkevbase')||!e?.offsetWidth)return false;
                setTimeout(()=>e.querySelector('yt-icon')?.click(),950);return true})()
                """))) throw new CaptureProblem("Cannot verify YouTube export or channel");
            page.Front(2);
            return Text("Comma-separated values (.csv)");
        });

        void Breakdown(string label,string file)
        {
            Trigger(Pickers+"[0]");
            Text(label);
            page.Front(2.5);
            page.Wait(Pickers+"[0]?.innerText.trim()==="+Quote(label),message:"Wrong YouTube breakdown");
            Export(file);
        }

        public void Setup(NumbersStore store)
        {
            var subs=page.Wait($$"""
                location.pathname==={{Quote(channel)}} && document.body.innerText.includes('realkevbase') &&
                document.body.innerText.match(/Current subscribers\s+([0-9,]+)/)?.[1] || false
                """,message:"Select @realkevbase in YouTube Studio and retry.").Str();
            store.Table(folder,"profile.csv",[Data.Object(new {account="@"+NumbersStore.Handle,
                subscribers=subs.Replace(",",""),observed_chicago=store.Stamp})]);
            page.Go(channel+"/analytics/hub_overview");
            Text("Advanced mode");
            page.Front(4);
            page.Wait(Advanced+"?.innerText.includes('realkevbase') || false",message:"Expected @realkevbase Advanced mode");
            SelectRange("Last 90 days");
            Trigger(Pickers+"[1]");
            page.Wait("!!document.querySelector('form [role=checkbox][aria-label=\"Average percentage viewed\"]')");
            page.Read(Metrics);
            page.Pause(.8);
            Text("Apply");
            page.Front(3);
            Export("content_90d");
        }

        public void OtherReports()
        {
            Breakdown("Date","daily_90d");
            Breakdown("Traffic source","traffic_sources_90d");
            Breakdown("New and Returning Viewers","audience_90d");
            Trigger(Pickers+"[0]");
            Text("Content");
            page.Front(3);
            SelectRange("Lifetime");
            Export("content_lifetime");
        }

        public List<JsonObject> Listing(string format,DateOnly first)
        {
            string path=channel+(format=="Short" ? "/videos/short" : "/videos/upload");
            page.Go(path);
            var seen=new HashSet<string>();
            List<JsonObject> result=[];
            for (int i=0;i<50;i++)
            {
                page.Wait("location.pathname==="+Quote(path)+" && !!document.querySelector('ytcp-video-row')",40);
                var before=page.Wait(Rows,35).Arr()[0].Arr();
                page.Front(1);
                var data=page.Wait(Rows,35).Arr();
                static string Id(JsonNode? row) => NumbersCsv.Field(row.Arr()[0]);
                if (!before.Select(Id).ToHashSet().SetEquals(data[0].Arr().Select(Id)))
                {
                    page.Front(2);
                    data=page.Wait(Rows,35).Arr();
                }
                var rows=data[0].Arr();
                if (rows.Count==0 || seen.Contains(Id(rows[0]))) throw new CaptureProblem("YouTube did not advance the list");
                bool crossed=false;
                foreach (var row in rows.Select(Data.Arr))
                {
                    string key=Id(row),title=NumbersCsv.Field(row[1]);
                    string[] parts=[..row[2].Strings().Select(s=>s.Trim()).Where(s=>s!="")];
                    int idx=Array.IndexOf(parts,"Published");
                    if (idx<0) continue;
                    if (idx<2 || idx+2>=parts.Length ||
                        !DateOnly.TryParseExact(parts[idx-1],"MMM d, yyyy",CultureInfo.InvariantCulture,DateTimeStyles.None,out var published))
                        throw new CaptureProblem("Check YouTube upload list dates");
                    if (published<first) { crossed=true; continue; }
                    if (title=="" || !Regex.IsMatch(key,@"\A[A-Za-z0-9_-]{11}\z")) throw new CaptureProblem("YouTube row missing a video ID or title");
                    if (!seen.Add(key)) throw new CaptureProblem("Duplicate YouTube post");
                    string url="https://www.youtube.com/"+(format=="Short" ? "shorts/" : "watch?v=")+key;
                    result.Add(Data.Object(new {url,date=NumbersStore.Date(published),title,format,
                        views=long.Parse(parts[idx+1].Replace(",",""),CultureInfo.InvariantCulture),video_id=key,
                        comments=parts[idx+2].Replace(",",""),duration=parts[0],visibility=parts[idx-2]}));
                }
                if (!Truth(data[1]) || crossed) return result;
                if (!Truth(page.Read("""
                    (()=>{let b=document.querySelector('#navigate-after[aria-disabled=false]');
                    if(!b)return false;(b.querySelector('yt-icon')||b).click();return true})()
                    """))) throw new CaptureProblem("No next YouTube page");
                page.Front(2);
                page.Wait("document.querySelector('ytcp-video-row a[href*=\"/video/\"]')?.pathname.split('/')[2]!=="+Quote(Id(rows[0])),
                    message:"YouTube pagination stalled");
            }
            throw new CaptureProblem("YouTube inventory exceeded 50 pages");
        }
    }

    public string Collect(NumbersStore store,string folder,DateOnly day)
    {
        string channel="/channel/"+store.Routing("youtube_channel");
        return Visit(store,Home,page=>
        {
            var studio=new Studio(page,channel,folder);
            studio.Setup(store);
            Accounts(store,folder);
            studio.OtherReports();
            var start=Accounts(store,folder);
            var posts=studio.Listing("Short",start);
            posts.AddRange(studio.Listing("Video",start));
            int count=Recent(store,folder,posts);
            return $"{count} of {posts.Count} displayed uploads have period analytics. Live counts can update sooner.";
        });
    }
}
