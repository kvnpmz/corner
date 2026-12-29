using System.Globalization;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.BatchMath;
using static Gia.BatchStore;

namespace Gia;

public sealed record BatchCapture(string Site,string Folder,string Name,DateTimeOffset Observed,string Through);

/// Assemble one post's dated readings from verified exports.
public static class BatchPosts
{
    public static readonly string[] Sites=["youtube","tiktok","instagram"];
    public static string Label(string site) => site switch
    {
        "youtube"=>"YouTube","tiktok"=>"TikTok","instagram"=>"Instagram",
        _=>throw new Failure($"Unknown platform {site}. Use one of {string.Join(", ",Sites)}.")
    };

    static readonly Dictionary<string,string> Baseline=new()
    {
        ["youtube"]="13:21",["instagram"]="16:50",["tiktok"]="17:14"
    };
    const string FirstExport="2026-12-27";

    public static string Id(string url) => url.Split(['?','#'],2)[0].TrimEnd('/').Split('/')[^1];
    public static double? Number(JsonNode? value)
    {
        var text=value?.ToString().Replace(",","").Trim();
        if (text?.StartsWith('<')==true) return 0;
        return double.TryParse(text,NumberStyles.Float,CultureInfo.InvariantCulture,out double n) && double.IsFinite(n) ? n : null;
    }

    public static IEnumerable<string> StatusFiles(BatchStore store)
    {
        string top=Files.Inside(store.Analytics,"snapshots");
        if (!Directory.Exists(top)) yield break;
        foreach (string day in Directory.EnumerateDirectories(top).Order(StringComparer.Ordinal))
        {
            if (!Regex.IsMatch(Path.GetFileName(day),@"^\d{4}-\d{2}-\d{2}$")) continue;
            foreach (string run in Directory.EnumerateDirectories(Files.Inside(top,day)).Order(StringComparer.Ordinal))
                if (Existing(Files.Inside(top,run,"status.json")) is string path) yield return path;
        }
    }

    public static BatchCapture[] Captures(BatchStore store,DateTimeOffset? asOf=null)
    {
        List<BatchCapture> found=[];
        foreach (string site in Sites)
        {
            var folder=Files.Inside(store.Analytics,site);
            if (Existing(Files.Inside(folder,SavedNumbers.Raw[site]))!=null)
                found.Add(new(site,folder,FirstExport+" export",When(FirstExport+"T"+Baseline[site]),SavedNumbers.Through(folder)));
        }
        HashSet<string> seen=[];
        foreach (string status in StatusFiles(store))
        {
            var state=Read(status).Obj();
            string run=Path.GetDirectoryName(status)!;
            string day=Path.GetFileName(Path.GetDirectoryName(run))!;
            foreach (string site in Sites)
            {
                var info=state.O(site);
                if (info.S("status")!="ok") continue;
                string folder=NumbersStore.Site(store.Analytics,run,site);
                if (Existing(Files.Inside(folder,SavedNumbers.Raw[site]))==null || !seen.Add(folder)) continue;
                string stamp=info.S("profile_observed");
                if (stamp=="") stamp=info.S("verified");
                found.Add(new(site,folder,day+"/"+Path.GetFileName(run),When(stamp=="" ? day+"T12:00" : stamp),SavedNumbers.Through(folder)));
            }
        }
        return found.Where(c=>asOf==null || c.Observed<=asOf).OrderBy(c=>c.Observed).ThenBy(c=>c.Site,StringComparer.Ordinal).ToArray();
    }

    static DateTimeOffset Through(BatchCapture c)
    {
        if (c.Site!="youtube") return c.Observed;
        var end=Chicago(DateTime.ParseExact(c.Through,"yyyy-MM-dd",CultureInfo.InvariantCulture).AddHours(26));
        return end<c.Observed ? end : c.Observed;
    }

    public static JsonObject Numbers(string site,JsonObject row)
    {
        var views=Number(row["views"]);
        var counted=site switch
        {
            "youtube"=>Number(row["period_views"]),"tiktok"=>Number(row["studio_views"]),_=>views
        };
        JsonObject result=new() { ["views"]=views,["counted_views"]=counted };
        if (site=="youtube")
        {
            result["stayed"]=Number(row["stayed"]);
            result["viewed"]=Number(row["viewed"]);
        }
        if (site=="tiktok")
        {
            result["completion"]=Number(row["completion"]);
            result["watch"]=Number(row["watch"]);
        }
        result["followers"]=Number(row["follows"]);
        result["shares"]=Number(row["shares"]);
        if (site!="youtube") result["saves"]=Number(row["saves"]);
        result["likes"]=Number(row["likes"]);
        foreach (string key in new[]{"share","save","follow"})
            if (counted is not null and not 0 && result[key=="follow" ? "followers" : key+"s"] is JsonNode part)
                result[key+"_rate"]=Rounded(part.Num()*1000/counted.Value,2);
        foreach (var key in result.Where(k=>k.Value==null).Select(k=>k.Key).ToArray()) result.Remove(key);
        return result;
    }

    public static Dictionary<(string Site,string Id),JsonObject> Collect(IEnumerable<BatchCapture> captures)
    {
        Dictionary<(string,string),JsonObject> collected=[];
        foreach (var capture in captures)
        {
            string site=capture.Site;
            var rows=SavedNumbers.Read(Files.Inside(capture.Folder,SavedNumbers.Raw[site]));
            var report=SavedNumbers.Posts(capture.Folder,rows);
            foreach (var source in rows)
            {
                string url=source["url"];
                var row=report[url];
                string id=Id(url);
                var exact=source.GetValueOrDefault("published_chicago");
                if (!collected.TryGetValue((site,id),out var post))
                    collected[(site,id)]=post=Data.Object(new {platform=site,id,url,seen=new JsonArray()});
                post["caption"]=row["title"]!.DeepClone();
                post["full_caption"]=source.GetValueOrDefault("title") is {Length:>0} title ? title :
                    source.GetValueOrDefault("caption") ?? "";
                post["published"]=string.IsNullOrEmpty(exact) ? row.S("date") : exact;
                post["exact_time"]=!string.IsNullOrEmpty(exact);
                if (row["duration"]?.Num() is double seconds && seconds!=0) post["shown_seconds"]=(int)seconds;
                post.A("seen").Add(Data.Object(new
                {
                    capture=capture.Name,observed=Iso(capture.Observed),through=Iso(Through(capture))
                }).Merge(Numbers(site,row)));
            }
        }
        return collected;
    }

    public static DateTimeOffset Published(JsonObject post) =>
        When(post.S("published")+(post.B("exact_time") ? "" : "T12:00"));
}
