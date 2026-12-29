using System.Globalization;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.FirefoxPage;
using static Gia.NumbersStore;

namespace Gia;

public sealed partial class InstagramPlatform : IVideoPlatform
{
    const string Home="https://www.instagram.com";
    const string ProfilePath="/"+Handle+"/";
    static long Epoch(JsonNode? value) => long.Parse(NumbersCsv.Field(value),CultureInfo.InvariantCulture);

    /// Use the verified account period, retaining a ninety-day inventory when only the shorter report loaded.
    public static long SaveAccount(NumbersStore store,string folder,JsonObject info,JsonArray data)
    {
        long start=Epoch(data[0]),end=Epoch(data[1]);
        int period=data[2].Int();
        string body=data[3].Str(),range=$"Last {period} days";
        string[] lines=body.ReplaceLineEndings("\n").Split('\n');
        if (period is not (30 or 90) || Math.Abs(end-start-period*86400)>3600 || !lines.Contains(range))
            throw new CaptureProblem("Unexpected Instagram range");
        string? After(string name,int delta=1)
        {
            int at=Array.IndexOf(lines,name);
            if (at<0) return null;
            int i=at+delta;
            if (i<0 || i>=lines.Length) throw new CaptureProblem("Incomplete Instagram insights");
            string text=lines[i].Replace(",","").TrimEnd('%');
            return Regex.IsMatch(text,@"\A[0-9]+(?:\.[0-9]+)?\z") ? text : null;
        }
        var row=Data.Object(new {range,start_utc=Utc(start),end_utc=Utc(end),views=After("Views"),
            views_followers_pct=After("Views",4),views_non_followers_pct=After("Views",6),
            viewers=After("Viewers"),interactions=After("Interactions"),interactions_followers_pct=After("Interactions",4),
            interactions_non_followers_pct=After("Interactions",6),accounts_engaged=After("Accounts engaged"),
            profile_activity=After("Profile activity",-1),profile_visits=After("Profile visits"),
            external_link_taps=After("External link taps")}).Merge(info);
        if (After("Total followers",-1) is string followers) row["total_followers"]=followers;
        if (row["views"]==null || row["interactions"]==null) throw new CaptureProblem("Incomplete Instagram insights");
        store.Write(store.At(folder,"account_panel.txt"),body);
        store.Table(folder,$"account_{period}d.csv",[row]);
        long cutoff=period==90 ? start : end-90*86400;
        store.Table(folder,"inventory_window.csv",[Data.Object(new {start=cutoff,end})]);
        return cutoff;
    }

    /// Join the four grids by shortcode. Only trust earlier captions and times for known plays with shares.
    public static Dictionary<string,int> Assemble(NumbersStore store,string folder)
    {
        Dictionary<string,JsonArray> Records(string name,int count)
        {
            string path=store.At(folder,name+".json");
            Dictionary<string,JsonArray> rows=[];
            if (Has(path))
                foreach (var item in Files.Load(path).Arr().Select(Data.Arr))
                {
                    if (item.Count!=count) throw new CaptureProblem("Unexpected Instagram "+name+" grid");
                    rows[item[0].Str()]=item;
                }
            return rows;
        }
        var grid=Records("grid",7);
        var plays=Records("plays",7);
        var shares=Records("shares",4);
        var saves=Records("saves",4);
        var summary=NumbersCsv.Read(folder,"inventory_window.csv")[0];
        long start=long.Parse(summary["start"],CultureInfo.InvariantCulture),end=long.Parse(summary["end"],CultureInfo.InvariantCulture);
        string baseline=store.At("instagram","reels_90d.csv");
        Dictionary<string,Dictionary<string,string>> previous=[];
        if (Has(baseline))
            foreach (var item in SavedNumbers.Read(baseline)) previous[item["shortcode"]]=item;
        List<JsonObject> found=[];
        foreach (string code in grid.Keys.Union(plays.Keys).Union(shares.Keys).Union(saves.Keys))
        {
            if (!Regex.IsMatch(code,@"\A[\w-]{8,14}\z")) throw new CaptureProblem("Bad Instagram ID");
            var profile=grid.GetValueOrDefault(code);
            var play=plays.GetValueOrDefault(code);
            var share=shares.GetValueOrDefault(code);
            var save=saves.GetValueOrDefault(code);
            var stat=share ?? save;
            var epoch=new[]{profile?[2],play?[4],stat?[2]}.FirstOrDefault(Truth);
            string meta="profile";
            JsonNode? caption=profile?[4];
            if (epoch==null && play!=null && share!=null && previous.TryGetValue(code,out var old))
            {
                epoch=BatchStore.When(old["published_utc"]).ToUnixTimeSeconds();
                caption=old["caption"];
                meta="prior caption and publication time";
            }
            if (!Truth(epoch)) continue;
            long time=Epoch(epoch);
            if (time<start || time>end) continue;
            string local=Local(time);
            var kind=profile?[3]?.Str();
            var id=Truth(profile?[1]) ? profile![1] : Truth(play?[5]) ? play![5] : stat?[3];
            found.Add(Data.Object(new {url=Home+ProfilePath+"reel/"+code+"/",date=local[..10],
                caption=Truth(caption) ? caption : play?[6],format=kind is null or "clips" ? "Reel" : kind,
                views=play?[1],likes=profile?[5] ?? play?[2],comments=profile?[6] ?? play?[3],
                shares=share?[1],saves=save?[1],published_chicago=local,published_utc=Utc(time),
                instagram_media_id=id,shortcode=code,metadata_source=meta}));
        }
        if (found.Count==0) throw new CaptureProblem("Instagram returned no recent posts");
        var posts=found.OrderByDescending(r=>r.S("published_utc"),StringComparer.Ordinal).ToArray();
        var leaders=posts.Where(r=>r["views"]!=null).OrderByDescending(r=>Epoch(r["views"])).Take(5).ToList();
        foreach (var post in posts)
        {
            int rank=leaders.IndexOf(post)+1;
            post["top_5_by_plays"]=rank>0;
            post["plays_rank"]=rank>0 ? rank : null;
        }
        store.Table(folder,"reels_90d.csv",posts);
        store.Inventory(folder,posts);
        if (leaders.Count!=0) store.Table(folder,"top5_by_plays.csv",leaders);
        var missing=new[]{"views","shares","saves","caption"}.ToDictionary(k=>k,k=>posts.Count(r=>r[k]==null));
        missing["incomplete"]=shares.Keys.Union(saves.Keys).Except(posts.Select(r=>r.S("shortcode"))).Count();
        return missing;
    }

    public static string Coverage(string folder,Dictionary<string,int> missing)
    {
        List<string> notes=["Shares and saves come from 90-day content reports."];
        if (!Has(Files.Inside(folder,"account_90d.csv")))
            notes.Add("Instagram did not confirm its 90-day total. The account row uses the verified 30-day report.");
        if (missing["saves"]>0) notes.Add(missing["saves"]+" posts lack saves. Those cells are blank.");
        int reused=NumbersCsv.Read(folder,"reels_90d.csv").Count(r=>r["metadata_source"].StartsWith("prior",StringComparison.Ordinal));
        if (reused>0) notes.Add($"An earlier caption and publication time supplied missing metadata for {reused} of these Reels.");
        return string.Join(' ',notes);
    }
}
