using System.Text;
using System.Text.Json.Nodes;
using static Gia.NumbersStore;

namespace Gia;

public static partial class NumbersReport
{
    static readonly Dictionary<string,string> Counts=new()
    {
        ["youtube"]="youtube_views_90d",["instagram"]="instagram_plays_snapshot",["tiktok"]="tiktok_studio_views"
    };
    static string Fold(string title) => title.ToLowerInvariant().Replace("ß","ss").Replace("ς","σ").Replace("İ","i\u0307")
        .Replace("ﬀ","ff").Replace("ﬁ","fi").Replace("ﬂ","fl").Replace("ﬃ","ffi").Replace("ﬄ","ffl");

    /// Match a title only once per site, with equal dates and at most a second between measured durations.
    public static JsonObject[] Matches(Dictionary<string,Dictionary<string,JsonObject>> data,string end)
    {
        var index=new Dictionary<string,Dictionary<string,JsonObject>>();
        foreach (string site in Sites)
        {
            if (!data.TryGetValue(site,out var source)) return [];
            index[site]=source.Values.GroupBy(row=>Fold(row.S("title")))
                .Where(g=>g.Count()==1 && g.First().S("title").EnumerateRunes().Count()>=10 &&
                    string.CompareOrdinal(g.First().S("date"),end)<=0).ToDictionary(g=>g.Key,g=>g.First());
        }
        List<JsonObject> rows=[];
        foreach (var (key,y) in index["youtube"])
        {
            if (!index["instagram"].TryGetValue(key,out var i) || !index["tiktok"].TryGetValue(key,out var t)) continue;
            int a=Count(y,"duration") ?? 0,b=Count(t,"duration") ?? 0;
            if (y.S("date")!=i.S("date") || i.S("date")!=t.S("date") || a==0 || b==0 || Math.Abs((long)a-b)>1) continue;
            rows.Add(Data.Object(new
            {
                post_date=y["date"],title_before_hashtags=y["title"],youtube_url=y["url"],
                youtube_views_90d=y["period_views"],youtube_rank_among_matches=(int?)null,youtube_duration_sec=a,
                youtube_avg_pct_viewed=y["viewed"],youtube_subscribers_gained=y["follows"],
                instagram_url=i["url"],instagram_plays_snapshot=i["views"],instagram_rank_among_matches=(int?)null,
                instagram_likes=i["likes"],instagram_shares=i["shares"],instagram_saves=i["saves"],
                tiktok_url=t["url"],tiktok_studio_views=t["studio_views"],tiktok_rank_among_matches=(int?)null,
                tiktok_duration_sec=b,tiktok_avg_watch_sec=t["watch"],
                tiktok_full_video_pct=t["completion"],tiktok_new_followers=t["follows"]
            }));
        }
        foreach (var (site,column) in Counts)
        {
            var ranks=new Dictionary<int,int>();
            int rank=0;
            foreach (var row in rows.Where(r=>r[column]!=null).OrderByDescending(r=>r.I(column)))
            {
                int n=row.I(column);
                ranks.TryAdd(n,++rank);
                row[site+"_rank_among_matches"]=ranks[n];
            }
        }
        return [..rows.OrderBy(r=>Count(r,"youtube_rank_among_matches") ?? 999999)
            .ThenBy(r=>r.S("title_before_hashtags"),StringComparer.Ordinal)];
    }

    static string[] Leaders(JsonObject[] rows)
    {
        int[] Ranks(JsonObject r) => [..Sites.Select(site=>Count(r,site+"_rank_among_matches") ?? 0)];
        var best=rows.Where(r=>Ranks(r).All(n=>n>0)).OrderBy(r=>Ranks(r).Max()).ThenBy(r=>Ranks(r).Sum())
            .ThenBy(r=>r.S("title_before_hashtags"),StringComparer.Ordinal).Take(3).ToArray();
        if (best.Length<3) return [];
        List<string> lines=["","## Sketches to revisit","",
            "Sorted by the lowest placement each post earned across all three channels. Each cell shows views or plays and the rank within that platform’s matched posts.",
            "","| Post | YouTube | Instagram | TikTok |","|---|---:|---:|---:|"];
        foreach (var row in best)
        {
            var cells=Sites.Select(site=>$"[{Format(Count(row,Counts[site]))} (#{row.I(site+"_rank_among_matches")})]({row.S(site+"_url")})");
            lines.Add("| "+Safe(Head(row.S("title_before_hashtags"),86))+" | "+string.Join(" | ",cells)+" |");
        }
        return [..lines];
    }
}
