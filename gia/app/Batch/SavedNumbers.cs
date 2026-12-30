using System.Globalization;
using System.Text;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

/// Read the exported tables without connecting to any video service.
public static class SavedNumbers
{
    public static readonly IReadOnlyDictionary<string,string> Raw=new Dictionary<string,string>
    {
        ["youtube"]="posts_90d.csv",["tiktok"]="video_metrics_90d.csv",["instagram"]="reels_90d.csv"
    };

    public static List<Dictionary<string,string>> Read(string path)
    {
        if (BatchStore.Existing(path)==null) throw new Failure("A saved capture is missing "+Path.GetFileName(path)+".");
        using var input=new StreamReader(path,new UTF8Encoding(false,true),true);
        return Read(input);
    }

    /// Keep embedded newlines, doubled quotes, empty cells and the original heading order.
    public static List<Dictionary<string,string>> Read(TextReader input)
    {
        IEnumerable<string[]> Rows()
        {
            var row=new List<string>();
            var cell=new StringBuilder();
            bool quoted=false,started=false;
            while (input.Read() is int point && point>=0)
            {
                char c=(char)point;
                if (quoted)
                {
                    if (c!='"') cell.Append(c);
                    else if (input.Peek()=='"') { input.Read(); cell.Append('"'); }
                    else quoted=false;
                }
                else if (c=='"' && !started) quoted=started=true;
                else if (c==',')
                {
                    row.Add(cell.ToString());
                    cell.Clear();
                    started=false;
                }
                else if (c=='\n' || c=='\r')
                {
                    if (c=='\r' && input.Peek()=='\n') input.Read();
                    if (started || row.Count!=0)
                    {
                        row.Add(cell.ToString());
                        yield return row.ToArray();
                    }
                    row.Clear();
                    cell.Clear();
                    started=false;
                }
                else { started=true; cell.Append(c); }
            }
            if (started || row.Count!=0)
            {
                row.Add(cell.ToString());
                yield return row.ToArray();
            }
        }
        List<Dictionary<string,string>> rows=[];
        string[]? fields=null;
        foreach (var values in Rows())
        {
            if (fields==null) { fields=values; continue; }
            var entry=new Dictionary<string,string>();
            for (int i=0;i<fields.Length;++i) entry[fields[i]]=i<values.Length ? values[i] : "";
            rows.Add(entry);
        }
        return rows;
    }

    public static int? Integer(string? value) =>
        int.TryParse(value?.Replace(",",""),NumberStyles.Integer,CultureInfo.InvariantCulture,out int n) ? n : null;

    public static string Through(string folder)
    {
        string site=Path.GetFileName(folder);
        string path=Files.Inside(folder,site=="youtube" ? "account.csv" : "account_90d.csv");
        if (site=="instagram" && BatchStore.Existing(path)==null) path=Files.Inside(folder,"account_30d.csv");
        var rows=Read(path);
        return site switch
        {
            "youtube"=>rows.First(row=>row["period"]=="90d")["end_date"],
            "tiktok"=>rows.First()["end"],
            "instagram"=>BatchStore.Local(BatchStore.When(rows.First()["end_utc"])).ToString("yyyy-MM-dd",CultureInfo.InvariantCulture),
            _=>throw new Failure("Unknown video service.")
        };
    }

    public static Dictionary<string,JsonObject> Posts(string folder) =>
        Posts(folder,Read(Files.Inside(folder,Raw[Path.GetFileName(folder)])));

    internal static string? Panel(string site) => site switch
    {
        "youtube"=>"recent_video_analytics.csv","tiktok"=>"video_insights.csv",_=>null
    };

    internal static Dictionary<string,JsonObject> Posts(string folder,List<Dictionary<string,string>> raw)
    {
        string site=Path.GetFileName(folder);
        string? panels=Panel(site);
        var extra=new Dictionary<string,Dictionary<string,string>>();
        if (panels!=null && BatchStore.Existing(Files.Inside(folder,panels)) is string path)
            foreach (var panel in Read(path)) extra[panel["url"]]=panel;
        var result=new Dictionary<string,JsonObject>();
        var valid=new Regex(@"\Ahttps://www\."+Regex.Escape(site)+@"\.com/[@a-zA-Z0-9_/?=\-]+\z");
        foreach (var row in raw)
        {
            string url=row["url"];
            if (!valid.IsMatch(url) || result.ContainsKey(url))
                throw new Failure("Unexpected URL or duplicate in "+Path.GetFileNameWithoutExtension(Raw[site]));
            var details=extra.GetValueOrDefault(url);
            string? Cell(string key) => details?.GetValueOrDefault(key);
            var title=BatchMath.Space((row.GetValueOrDefault("title") ?? row.GetValueOrDefault("caption") ?? "").Split('#',2)[0]);
            var entry=Data.Object(new {url,date=row["date"],title,views=Integer(row["views"])});
            if (site=="youtube")
            {
                int? seconds=Integer(Cell("Duration"));
                if (seconds==null && row.GetValueOrDefault("duration") is { Length:>0 } duration)
                    seconds=duration.Split(':').Aggregate(0,(s,item)=>checked(s*60+int.Parse(item,CultureInfo.InvariantCulture)));
                entry["duration"]=seconds;
                entry["period_views"]=Integer(Cell("Views"));
                entry["viewed"]=Cell("Average percentage viewed (%)");
                entry["stayed"]=Cell("Stayed to watch (%)");
                entry["follows"]=Integer(Cell("Subscribers gained"));
                entry["likes"]=Integer(Cell("Likes"));
                entry["shares"]=Integer(Cell("Shares"));
            }
            else
            {
                if (site=="tiktok")
                {
                    entry["duration"]=Integer(row.GetValueOrDefault("duration_seconds"));
                    entry["studio_views"]=Integer(Cell("video_views"));
                    entry["completion"]=Cell("watched_full_video_pct");
                    entry["watch"]=Cell("average_watch_time_seconds");
                    entry["follows"]=Integer(Cell("new_followers"));
                }
                foreach (var field in new[]{"likes","shares","saves","follows"})
                    if (!entry.ContainsKey(field)) entry[field]=Integer(row.GetValueOrDefault(field));
            }
            result[url]=entry;
        }
        return result;
    }
}
