using System.Globalization;
using System.Text;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.NumbersStore;

namespace Gia;

/// Keep live counts separate from the platforms' rolling windows and watch reports.
public static partial class NumbersReport
{
    const string Missing="—";
    static readonly CultureInfo Invariant=CultureInfo.InvariantCulture;
    static string PathAt(string folder,string file) => Files.Inside(folder,file);
    static bool Short(string folder) => Path.GetFileName(folder)=="instagram" && !Has(PathAt(folder,"account_90d.csv"));
    static int? Count(JsonObject row,string key) => row[key]?.Int();
    static string Text(JsonObject row,string key) => row[key]?.ToString() ?? "";
    static string Head(string text,int n) => string.Concat(text.EnumerateRunes().Take(n).Select(r=>r.ToString()));
    static string Safe(string text)
    {
        var clean=new StringBuilder();
        foreach (var c in BatchMath.Space(text).EnumerateRunes())
        {
            var kind=Rune.GetUnicodeCategory(c);
            if (c.Value!=32 && kind is UnicodeCategory.Control or UnicodeCategory.Format or UnicodeCategory.OtherNotAssigned
                or UnicodeCategory.PrivateUse or UnicodeCategory.SpaceSeparator or UnicodeCategory.LineSeparator or UnicodeCategory.ParagraphSeparator) continue;
            if (c.IsAscii && @"\[]<>|*_".Contains((char)c.Value)) clean.Append('\\');
            clean.Append(c);
        }
        return clean.ToString();
    }

    static string Format(double? value,bool delta=false)
    {
        if (value is not double x) return Missing;
        return (delta && x>=0 ? "+" : "")+x.ToString(x==Math.Truncate(x) ? "N0" : "N1",Invariant);
    }

    static double Median(IEnumerable<double> numbers)
    {
        var rows=numbers.Order().ToArray();
        return (rows[rows.Length/2]+rows[(rows.Length-1)/2])/2;
    }

    public static (int? Views,int? Followers,string Through) Account(string folder)
    {
        List<Dictionary<string,string>> Read(string file) => NumbersCsv.Read(folder,file);
        int? Field(Dictionary<string,string> row,string name) => SavedNumbers.Integer(row.GetValueOrDefault(name));
        string through=SavedNumbers.Through(folder);
        if (Path.GetFileName(folder)=="youtube")
        {
            var item=Read("account.csv").First(r=>r["period"]=="90d");
            return (Field(item,"Views"),Has(PathAt(folder,"profile.csv")) ? Field(Read("profile.csv")[0],"subscribers") : null,through);
        }
        var row=Read(Short(folder) ? "account_30d.csv" : "account_90d.csv")[0];
        return Path.GetFileName(folder)=="tiktok" ? (Field(row,"video_views"),Field(row,"followers_current"),through)
            : (Field(row,"views"),Field(row,"total_followers"),through);
    }

    public static JsonObject Verify(string folder,string now)
    {
        var (views,followers,end)=Account(folder);
        var posts=SavedNumbers.Posts(folder);
        if (views==null || followers==null || posts.Count==0) throw new CaptureProblem("Missing totals or posts");
        Day(end);
        int missing=posts.Values.Count(r=>r["views"]==null);
        if (missing>0) throw new CaptureProblem($"Missing snapshot views on {missing} posts");
        string? stamp=Has(PathAt(folder,"profile.csv")) ? NumbersCsv.Read(folder,"profile.csv")[0].GetValueOrDefault("observed_chicago") : null;
        var state=Data.Object(new {status="ok",reported_through=end,profile_observed=stamp,verified=now,posts=posts.Count});
        if (Path.GetFileName(folder)=="instagram")
        {
            state["missing_saves"]=posts.Values.Count(r=>r["saves"]==null);
            state["account_days"]=Short(folder) ? 30 : 90;
        }
        return state;
    }

    public static JsonObject[] Changed(Dictionary<string,JsonObject> before,Dictionary<string,JsonObject> after)
    {
        var rows=new List<JsonObject>();
        foreach (var (url,item) in after)
        {
            var old=before.GetValueOrDefault(url);
            int? prior=old?["views"]?.Int();
            var row=item.DeepClone().AsObject();
            row["first_seen"]=old==null;
            row["prior_views"]=prior;
            row["change"]=Count(item,"views")-prior;
            rows.Add(row);
        }
        return [..rows.OrderByDescending(r=>r["change"]!=null).ThenByDescending(r=>Count(r,"change") ?? 0)
            .ThenByDescending(r=>Count(r,"views") ?? 0)];
    }

    static double? PerThousand(JsonObject row) =>
        Count(row,"views") is int v && v!=0 ? Count(row,"shares")*1000d/v : null;

    static string Indicator(JsonObject row,string site)
    {
        string Value(string field,string suffix="") => Text(row,field) is {Length:>0} s ? s+suffix : Missing;
        var follows=Format(Count(row,"follows"));
        return site switch
        {
            "youtube"=>$"{Value("viewed","%")} viewed · {Value("stayed","%")} stayed · {follows} subs gained",
            "tiktok"=>$"{Value("completion","%")} finished · {Value("watch")} s watched · {follows} follows",
            _=>$"{Format(PerThousand(row))} shares per 1k · {Format(Count(row,"saves"))} saves"
        };
    }

    static string Daily(string folder)
    {
        List<(string Day,string Value)> rows=[];
        switch (Path.GetFileName(folder))
        {
            case "youtube":
                string path=PathAt(folder,"daily_90d.zip");
                if (!Has(path)) return "";
                foreach (var row in NumbersCsv.Native(path))
                    if (Regex.IsMatch(row["Date"],@"^\d{4}-\d\d-\d\d$") && row["Views"]!="") rows.Add((row["Date"],row["Views"]));
                break;
            case "tiktok":
                var list=NumbersCsv.Native(PathAt(folder,"overview_90d.zip"),"Overview.csv");
                var last=Day(Account(folder).Through);
                for (int i=0;i<list.Count;i++) rows.Add((Date(last.AddDays(i+1-list.Count)),list[i]["Video Views"]));
                break;
            default: return "";
        }
        if (rows.Count<2) return "";
        var ordered=rows.OrderBy(r=>r.Day,StringComparer.Ordinal).TakeLast(8).ToArray();
        double median=Median(ordered[..^1].Select(r=>(double)(SavedNumbers.Integer(r.Value) ?? throw new CaptureProblem("Missing daily views"))));
        return $"{ordered[^1].Day} had **{Format(SavedNumbers.Integer(ordered[^1].Value))} views**. "+
            $"The preceding {ordered.Length-1} reported days had a median of {Format(median)}.";
    }

    static string Label(JsonObject row,int width)
    {
        string title=Safe(Head(row.S("title"),width));
        return $"[{(title.Length>0 ? title : "untitled")}]({row.S("url")})";
    }

    static string Learning(JsonObject[] rows,string site,DateOnly end)
    {
        bool reels=site=="instagram";
        string key=site=="youtube" ? "viewed" : "completion";
        double? Metric(JsonObject r) => reels ? PerThousand(r) :
            Text(r,key) is {Length:>0} text ? double.Parse(text,Invariant) : null;
        var pool=rows.Where(r=>Day(r.S("date")) is var d && d>=end.AddDays(-13) && d<=end &&
            Count(r,"views")>=100 && (reels || Count(r,"duration") is >=50 and <=61) && Metric(r)!=null).ToArray();
        if (pool.Length<3) return "";
        var winner=pool.MaxBy(Metric)!;
        string sample=reels ? "Reels" : "50–61 second videos",unit=reels ? "" : "%";
        string measure=reels ? "shares per 1,000 plays" : site=="youtube" ? "average percentage viewed" : "completion";
        return $"Review {Label(winner,80)} for {measure}. It reached **{Format(Metric(winner))}{unit}** "+
            $"against a median of {Format(Median(pool.Select(r=>Metric(r)!.Value)))}{unit} across {pool.Length} {sample} "+
            "with at least 100 snapshot views in the last 14 publication days.";
    }

    static (string? Day,string? Folder) Prior(NumbersStore store,string day,string site)
    {
        foreach (string run in store.Runs())
        {
            if (string.CompareOrdinal(DayOf(run),day)>=0) continue;
            if (State(run).O(site).S("status")=="ok") return (DayOf(run),Site(store.Root,run,site));
        }
        return string.CompareOrdinal(day,Baseline)>0 && Has(store.At(site,"posts_90d.csv")) ?
            (Baseline,store.At(site)) : (null,null);
    }

    /// A retry can point to a verified earlier capture. Never rewrite that capture's comparison.
    public static string Review(NumbersStore store,string run,JsonObject state)
    {
        string day=DayOf(run);
        var end=Day(day).AddDays(-1);
        List<string> lines=[
            $"# @{Handle} · {day}", "",
            "Chicago time. Post changes compare snapshots taken at different times. First observations have no change. Each account has its own rolling window.", "",
            "| Channel | Window | Views | Through | Followers or subs | Change | Posts | Prior snapshot |",
            "|---|---|---:|---|---:|---:|---:|---|"
        ];
        List<string> details=[];
        var all=new Dictionary<string,Dictionary<string,JsonObject>>();
        foreach (var site in Sites)
        {
            var info=state.O(site);
            string label=BatchPosts.Label(site);
            if (info.S("status")!="ok")
            {
                details.AddRange(["",$"## {label} · incomplete","",Safe(info.S("reason","No new capture."))]);
                continue;
            }
            string folder=Site(store.Root,run,site);
            var (views,followers,through)=Account(folder);
            var (date,previous)=Prior(store,day,site);
            var old=previous!=null ? SavedNumbers.Posts(previous) : [];
            int? prior=previous==null ? null : Account(previous).Followers;
            all[site]=SavedNumbers.Posts(folder);
            var rows=Changed(old,all[site]);
            if (Path.GetDirectoryName(folder)==run) store.Table(folder,"changes.csv",rows);
            lines.Add($"| {label} | {(Short(folder)?30:90)} days | {Format(views)} | {through} | {Format(followers)} | "+
                $"{Format(followers-prior,true)} | {rows.Length} | {date ?? Missing} |");
            var overlap=rows.Where(r=>r["change"]!=null).ToArray();
            var first=rows.Where(r=>r.B("first_seen")).ToArray();
            details.AddRange(["",$"## {label}"]);
            if (Daily(folder) is {Length:>0} recent) details.AddRange(["",recent]);
            details.AddRange(["",$"{overlap.Length} comparable posts · {first.Length} first seen · "+
                $"{old.Keys.Except(all[site].Keys).Count()} previous posts outside this capture."]);
            if (info.S("notes") is {Length:>0} notes) details.AddRange(["",Safe(notes)]);
            void Group(string title,JsonObject[] group)
            {
                if (group.Length==0) return;
                details.AddRange(["","### "+title,"","| Post | Published | Snapshot views | Change | Owner metrics |",
                    "|---|---|---:|---:|---|"]);
                foreach (var r in group) details.Add($"| {Label(r,76)} | {r.S("date")} | {Format(Count(r,"views"))} | "+
                    $"{Format(Count(r,"change"),true)} | {Indicator(r,site)} |");
            }
            Group("Largest gains",[..overlap.Where(r=>Count(r,"change")>0).Take(5)]);
            Group("First seen",[..first.Take(10)]);
            details.AddRange(["",Learning(rows,site,end)]);
        }
        var matched=Matches(all,Date(end));
        if (matched.Length>0)
        {
            store.Table(run,"matched_posts.csv",matched);
            lines.AddRange(["",$"**{matched.Length} likely cross-posts** through {Date(end)}. Same day, unique caption before hashtags, "+
                "YouTube and TikTok durations within one second. Edits may differ."]);
            lines.AddRange(Leaders(matched));
        }
        lines.AddRange(details);
        lines.AddRange(["","## Next shoot","",
            "Watch the first three seconds of each highlighted post and note when the audience learns what is at stake. "+
            "Test one change on two comparable sketches. Check the same post ages before deciding which version to repeat.","",
            "YouTube shows period metrics beside live counts. TikTok completion comes from Studio panels. "+
            "Instagram share rates use shares per 1,000 snapshot plays. A dash means unavailable."]);
        string result=string.Join('\n',lines)+"\n";
        store.Write(store.At(run,"REPORT.md"),result);
        return result;
    }
}
