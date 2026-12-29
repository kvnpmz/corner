using System.Diagnostics;
using System.Text.Json.Nodes;
using static Gia.BatchMath;
using static Gia.BatchPages;
using static Gia.BatchPosts;
using static Gia.BatchStore;

namespace Gia;

/// Say which platforms are fresh enough to plan with and which readings are still missing.
public sealed class BatchFresh(BatchStore store)
{
    public const string Request="Please run gia numbers in a terminal on your desktop. It works through your signed-in Firefox and uses the keyboard, "+
        "mouse and clipboard, so leave the computer alone until it prints the review.";

    public JsonObject State(IEnumerable<BatchCapture> captures)
    {
        var now=store.Now;
        double limit=store.Knobs.O("data").N("fresh_hours");
        Dictionary<string,JsonObject> latest=[];
        foreach (var c in captures)
        {
            double hours=(now-c.Observed).TotalHours;
            latest[c.Site]=Data.Object(new
            {
                observed=Iso(c.Observed),hours=Rounded(hours,1),day=c.Observed.ToString("yyyy-MM-dd"),
                fresh=hours<=limit || c.Observed.Date==now.Date
            });
        }
        var platforms=Sites.Where(latest.ContainsKey).ToDictionary(s=>s,s=>latest[s]);
        var missing=Sites.Where(s=>!latest.ContainsKey(s)).ToArray();
        var stale=platforms.Where(s=>!s.Value.B("fresh")).Select(s=>s.Key).ToArray();
        List<string> parts=[];
        foreach (var group in platforms.GroupBy(k=>k.Value.S("day")).OrderByDescending(g=>g.Key,StringComparer.Ordinal))
        {
            int gap=(now.Date-When(group.Key).Date).Days;
            string ago=gap<=0 ? "today" : gap==1 ? "yesterday" : $"{gap} days ago, on {group.Key}";
            parts.Add($"{Listed(group.Select(p=>Label(p.Key)))} {(group.Count()==1 ? "was" : "were")} read {ago}.");
        }
        if (missing.Length!=0) parts.Add($"There are no numbers from {Listed(missing.Select(Label))}.");
        return Data.Object(new {platforms,missing,stale,fresh=missing.Length==0 && stale.Length==0,text=string.Join(' ',parts)});
    }

    public Dictionary<string,string> LastAttempt()
    {
        Dictionary<string,string> missing=[];
        if (StatusFiles(store).LastOrDefault() is not string status) return missing;
        var seen=Read(status).Obj();
        foreach (string site in Sites)
            if (seen[site] is JsonObject {Count:>0} details && details.S("status")!="ok")
                missing[site]=details.S("reason") is {Length:>0} reason ? reason : details.S("status");
        return missing;
    }

    public static string Parts(IEnumerable<int> numbers)
    {
        var list=numbers.ToArray();
        return (list.Length==1 ? "Part " : "Parts ")+Listed(list.Select(n=>n.ToString()));
    }

    public IEnumerable<string> Coverage(Dictionary<int,JsonObject> table,Dictionary<int,JsonObject> saved)
    {
        var released=saved.Where(k=>k.Key>=store.First && k.Value["film"] is JsonObject film && film.S("state")=="released")
            .Select(k=>k.Key).ToArray();
        var unposted=released.Where(n=>!table.TryGetValue(n,out var row) || row.Count==0).ToHashSet();
        var young=released.Where(n=>!unposted.Contains(n) && table[n].Max(s=>s.Value.Obj().A("seen")[^1].Obj().N("age"))<BatchResults.ViewsFrom).ToHashSet();
        if (unposted.Count!=0) yield return $"Released but not seen on any platform yet: {Parts(unposted)}.";
        if (young.Count!=0) yield return $"Too new to compare, less than {BatchResults.ViewsFrom} hours old when they were read: {Parts(young)}.";
        foreach (string site in Sites)
        {
            var gone=released.Where(n=>!unposted.Contains(n) && !young.Contains(n) && !table[n].ContainsKey(site)).ToArray();
            if (gone.Length!=0) yield return $"No {Label(site)} post found: {Parts(gone)}.";
        }
        var unsure=released.SelectMany(n=>(table.GetValueOrDefault(n) ?? []).Where(k=>k.Value.Obj().S("state")=="uncertain")
            .Select(k=>$"Part {n} on {Label(k.Key)}")).ToArray();
        if (unsure.Length!=0)
            yield return "Only guessed, so not used until somebody checks them with gia batch posts: "+string.Join(", ",unsure)+".";
    }

    public static IEnumerable<string> Moved(JsonObject found)
    {
        foreach (var m in found.A("moved").Select(Data.Obj))
            yield return $"Part {m.I("part")} on {Label(m.S("platform"))} belonged to post {m.S("before")} so far, and now "+
                (m.S("now")!="" ? "to "+m.S("now") : "to none")+$". If that is wrong: gia batch confirm {m.I("part")} {m.S("platform")} {m.S("before")}";
    }

    public JsonObject Wait(double minutes,double every=20)
    {
        var timer=Stopwatch.StartNew();
        while (true)
        {
            var result=State(Captures(store));
            double left=minutes*60-timer.Elapsed.TotalSeconds;
            if (result.B("fresh") || left<=0) return result;
            Thread.Sleep(TimeSpan.FromSeconds(Math.Min(every,Math.Max(.05,left))));
        }
    }

    public int[] Undescribed(Dictionary<int,JsonObject> saved)
    {
        var records=new BatchRecords(store);
        return saved.Where(k=>k.Value["film"] is JsonObject {Count:>0} && records.State(k.Value)!="current").Select(k=>k.Key).ToArray();
    }
}
