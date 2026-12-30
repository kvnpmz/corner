using System.Text.Json.Nodes;
using static Gia.BatchMath;
using static Gia.BatchStore;
using static Gia.BatchPosts;

namespace Gia;

public sealed record BatchData(BatchCapture[] Captures,Dictionary<(string Site,string Id),JsonObject> Posts,
    Dictionary<int,JsonObject> Matches,Dictionary<int,JsonObject> Table);

public sealed record BatchFigure(string Site,string Field,string Name,string Unit,int Enough);
public sealed record BatchMeasure(string Name,params BatchFigure[] Figures);
public sealed record BatchReading(double Value,double Age,DateTimeOffset Published,double? Views);

/// Compare each platform at the closest eligible reading to one week.
public static class BatchResults
{
    public const int ViewsFrom=18, RatesFrom=12, ShownAtAll=50;
    internal static readonly (string Name,int Target,int Low,int High,int Close)[] Checkpoints=
        [("24 h",24,14,36,3),("72 h",72,54,96,6),("7 days",168,132,216,12)];
    static readonly HashSet<string> WholeDays=["counted_views","stayed","viewed","followers","shares","likes","share_rate","follow_rate"];
    public static readonly Dictionary<string,BatchMeasure> Measures=new()
    {
        ["stay"]=new("people who stay instead of swiping",new BatchFigure("youtube","stayed","stayed to watch","%",100)),
        ["finish"]=new("how much of the film people watch",new("youtube","viewed","average percentage viewed","%",100),
            new("tiktok","completion","watched the full video","%",100)),
        ["reach"]=new("views and plays",new("youtube","views","views","",0),new("tiktok","views","views","",ShownAtAll),
            new("instagram","views","plays","",0)),
        ["share"]=new("shares",new("youtube","share_rate","shares per 1,000 views","",300),
            new("tiktok","share_rate","shares per 1,000 views","",200),new("instagram","share_rate","shares per 1,000 plays","",300)),
        ["save"]=new("saves",new("tiktok","save_rate","saves per 1,000 views","",200),
            new("instagram","save_rate","saves per 1,000 plays","",300)),
        ["follow"]=new("new followers",new("youtube","follow_rate","subscribers gained per 1,000 views","",300),
            new("tiktok","follow_rate","followers gained per 1,000 views","",200),new("instagram","follow_rate","follows per 1,000 plays","",300)),
        ["watch"]=new("seconds watched",new BatchFigure("tiktok","watch","average watch time"," s",100))
    };

    public static Dictionary<int,JsonObject> Assemble(Dictionary<(string Site,string Id),JsonObject> posts,Dictionary<int,JsonObject> matches)
    {
        Dictionary<int,JsonObject> table=[];
        foreach (var (n,slots) in matches)
        {
            JsonObject row=[];
            var siblings=slots.Select(k=>posts.GetValueOrDefault((k.Key,k.Value.Obj().S("id")))).OfType<JsonObject>().ToArray();
            foreach (var (site,item) in slots)
            {
                var slot=item.Obj();
                if (!posts.TryGetValue((site,slot.S("id")),out var post)) continue;
                var (published,exact)=BatchLinks.PostedTime(post,siblings);
                var seen=post.A("seen").Select(Data.Obj).Select(s=>s.Merge(Data.Object(new
                {
                    age=Rounded((When(s.S("observed"))-published).TotalHours,1),
                    rates_age=Rounded((When(s.S("through"))-published).TotalHours,1)
                }))).ToArray();
                JsonObject at=[];
                foreach (var (name,target,low,high,close) in Checkpoints)
                {
                    var best=seen.Where(s=>s.N("age")>=low && s.N("age")<=high).MinBy(s=>Math.Abs(s.N("age")-target));
                    at[name]=best?.Merge(Data.Object(new {approximate=Math.Abs(best.N("age")-target)>close}));
                }
                row[site]=Data.Object(new
                {
                    id=slot.S("id"),url=post.S("url"),caption=post.S("caption"),state=slot.S("state"),
                    why=slot["why"],other_edit=slot.B("other_edit"),published=Iso(published),exact_time=exact,
                    shown_seconds=post["shown_seconds"],seen,at
                });
            }
            table[n]=row;
        }
        return table;
    }

    public static BatchReading? Value(JsonObject row,string site,string figure,int enough)
    {
        if (row[site] is not JsonObject post || post.S("state")=="uncertain") return null;
        if (post.B("other_edit") && figure is "stayed" or "viewed" or "completion" or "watch") return null;
        bool rates=site=="youtube" && WholeDays.Contains(figure) || figure.EndsWith("_rate") || figure is "completion" or "watch";
        string key=rates ? "rates_age" : "age";
        var best=post.A("seen").Select(Data.Obj).Where(s=>s[figure]!=null && s.N(key)>=(rates ? RatesFrom : ViewsFrom) &&
            s.N("counted_views")>=enough).MinBy(s=>Math.Abs(s.N(key)-168));
        return best==null ? null : new(best.N(figure),best.N(key),When(post.S("published")),best["counted_views"]?.Num());
    }

    public static Dictionary<int,int> Together(Dictionary<int,BatchReading> entries)
    {
        Dictionary<int,int> days=[];
        DateTimeOffset start=default,last=default;
        int day=0;
        foreach (var (n,entry) in entries.OrderBy(k=>k.Value.Published).ThenBy(k=>k.Key))
        {
            var time=entry.Published;
            if (day==0 || (time-last).TotalHours>10 || (time-start).TotalHours>20) { day++; start=time; }
            days[n]=day;
            last=time;
        }
        return days;
    }

    public static bool Fair(BatchReading a,BatchReading b) => Math.Abs(a.Age-b.Age)<=Math.Max(6,.25*Math.Min(a.Age,b.Age));

    public static BatchData Load(BatchStore store,DateTimeOffset? asOf=null,bool remember=false)
    {
        var captures=BatchPosts.Captures(store,asOf);
        BatchView? view=null;
        string key="";
        if (asOf==null && store.Context.Settings.Text("batch.ffprobe","ffprobe")=="ffprobe" && BatchServices.Available("ffprobe"))
        {
            var next=new BatchView(store,captures);
            if (remember || BatchStore.Existing(next.PathName)!=null)
            {
                view=next;
                key=view.Key();
                if (view.Read(key) is BatchData prior) return prior;
            }
        }
        var posts=Collect(captures);
        var matches=new BatchLinks(store).Match(posts);
        var data=new BatchData(captures,posts,matches,Assemble(posts,matches));
        if (remember && view!=null) view.Store(key,data);
        return data;
    }

    public static IEnumerable<string> Gaps(JsonObject row)
    {
        foreach (var site in Sites)
        {
            if (row[site] is not JsonObject post) yield return $"no {Label(site)} post found";
            else if (post.S("state")=="uncertain") yield return $"{Label(site)} post is only a guess";
            else if (post.B("other_edit")) yield return $"{Label(site)} shows a different edit";
            else if (site=="tiktok" && post.A("seen")[^1].Obj() is var seen && seen.N("age")>=ViewsFrom && seen.N("views")<ShownAtAll)
                yield return "TikTok hardly showed it";
        }
    }
}
