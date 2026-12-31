using System.Text.Json.Nodes;
using static Gia.BatchMath;
using static Gia.BatchPosts;
using static Gia.BatchStore;

namespace Gia;

public sealed partial class BatchPages
{
    public static int[] RecentFilms(Dictionary<int,JsonObject> saved,int count) =>
        saved.Where(k=>k.Value["described"] is JsonObject {Count:>0} ||
            k.Value["intended"] is JsonObject plan && plan.S("direction")!="").Select(k=>k.Key).Order().TakeLast(count).ToArray();

    static Dictionary<string,Dictionary<string,int>> UsedLately(Dictionary<int,JsonObject> saved,int count)
    {
        var tally=Fields.Keys.ToDictionary(field=>field,_=>new Dictionary<string,int>());
        foreach (int n in RecentFilms(saved,count))
        {
            var source=Told(saved,n);
            if (source.Count==0) source=saved[n]["intended"] as JsonObject ?? [];
            foreach (string field in Fields.Keys)
                if (source.S(field) is {Length:>0} value)
                    tally[field][value]=tally[field].GetValueOrDefault(value)+1;
        }
        return tally;
    }

    public static IEnumerable<(string Field,string Value,int Count)> WornOut(Dictionary<int,JsonObject> saved)
    {
        var tally=UsedLately(saved,Recent);
        foreach (var (field,limit) in new[]{("family",3),("hook",4),("place",4)})
            foreach (var (value,count) in tally[field].OrderByDescending(k=>k.Value))
                if (count>=limit && value!="other") yield return (field,value,count);
    }

    public IEnumerable<(string Field,string Value,int Count,string About)> HardlyTried(Dictionary<int,JsonObject> saved)
    {
        var tally=UsedLately(saved,Longer);
        foreach (string field in new[]{"family","hook","place","time_pressure","silent_story"})
        {
            var rare=store.Words.O(field).O("values").Where(k=>k.Key is not ("other" or "none") && tally[field].GetValueOrDefault(k.Key)<=1)
                .OrderBy(k=>tally[field].GetValueOrDefault(k.Key)).FirstOrDefault();
            if (rare.Key!=null) yield return (field,rare.Key,tally[field].GetValueOrDefault(rare.Key),rare.Value.Str());
        }
    }

    public static HashSet<int> UsedUp(Dictionary<int,JsonObject> saved) => RecentFilms(saved,Longer)
        .SelectMany(n=>(saved[n]["intended"] as JsonObject)?.A("builds_on").Select(Data.Int) ?? []).GroupBy(n=>n)
        .Where(g=>g.Count()>=2).Select(g=>g.Key).ToHashSet();

    public static string RecentStory(Dictionary<int,JsonObject> saved,int n)
    {
        var told=Told(saved,n);
        string text=told.S("caption");
        if (text=="") text=told.S("premise");
        if (text=="") text=(saved[n]["intended"] as JsonObject)?.S("direction") ?? "";
        var cut=Words(text.TrimEnd('.'));
        return $"{n} "+string.Join(' ',cut.Take(12))+(cut.Length>12 ? "…" : "");
    }

    static double Luck(JsonObject p) => p.N("luck")==0 ? 1 : p.N("luck");

    public static (string Key,JsonObject Entry)[] Guidance(JsonObject found) =>
        found.O("questions").Select(k=>(k.Key,Entry:k.Value.Obj())).Where(k=>k.Entry.S("strength") is "fair" or "strong" &&
            k.Entry.S("side")!="" && !k.Entry.B("fixed") && !k.Entry.B("retired") && !AgainstGuide(k.Entry))
            .Where(k=>k.Entry.A("platforms").Select(Data.Obj).Where(p=>p.S("grade") is "clear" or "likely")
                .All(p=>p.N(k.Entry.S("side")+"_median")>p.N(k.Entry.S("side")=="yes" ? "no_median" : "yes_median")))
            .OrderBy(k=>Array.IndexOf(Confident,k.Entry.S("strength")))
            .ThenBy(k=>k.Entry.A("platforms").Select(Data.Obj).Min(Luck)).ThenBy(k=>k.Key,StringComparer.Ordinal).ToArray();

    public static (string Key,JsonObject Entry)[] ForTheOwner(JsonObject found) =>
        found.O("questions").Select(k=>(k.Key,Entry:k.Value.Obj())).Where(k=>!k.Entry.B("retired") && !k.Entry.B("fixed") &&
            AgainstGuide(k.Entry)).ToArray();

    public static string Evidence(JsonObject entry)
    {
        bool yes=entry.S("side")=="yes";
        var part=entry.A("platforms").Select(Data.Obj).Where(p=>p.S("grade") is "clear" or "likely").MinBy(Luck)!;
        double won=yes ? part.N("won") : part.I("pairs")-part.N("won");
        return $"{Label(part.S("platform"))}, {part.S("label")}: {Num(part.N(yes ? "yes_median" : "no_median"),part.S("unit"))} against "+
            $"{Num(part.N(yes ? "no_median" : "yes_median"),part.S("unit"))}, won {Of(won,part.I("pairs"))} same-day comparisons over {Days(part.I("days"))}";
    }

    public static IEnumerable<(string Key,JsonObject Entry,string Side,JsonObject Main)> ToTest(JsonObject found,int limit=3)
    {
        string[] worth=["hint","mixed","open","too little data","fair"];
        List<(string Key,JsonObject Entry,string Side,JsonObject Main)> rows=[];
        foreach (var (key,item) in found.O("questions"))
        {
            var e=item.Obj();
            if (e.B("fixed") || e.B("retired") || !worth.Contains(e.S("strength"))) continue;
            var main=MainResult(e);
            string side=main.A("yes").Count<=main.A("no").Count ? "yes" : "no";
            if (e.S("guide")!="") side=e.S("guide");
            rows.Add((key,e,side,main));
        }
        return rows.OrderBy(r=>Array.IndexOf(worth,r.Entry.S("strength"))).ThenBy(r=>Luck(r.Main))
            .ThenBy(r=>r.Key,StringComparer.Ordinal).Take(limit);
    }

    /// Keep the owner's creative choices separate from hypotheses and untested directions.
    public string Daily(JsonObject history,Dictionary<int,JsonObject> saved,JsonObject numbers)
    {
        var current=new BatchFresh(store).Current(numbers);
        var found=BatchLearn.ForPlanning(history,current);
        var mix=store.Knobs.O("mix");
        var advice=Guidance(found);
        var standing=found.O("standing").ToDictionary(k=>int.Parse(k.Key),k=>k.Value.Obj());
        var good=standing.Where(k=>current.Count>=2 && k.Value.I("on")==current.Count && k.Value.N("weakest")>=Works).Select(k=>k.Key).ToArray();
        var used=UsedUp(saved);
        var resting=good.Where(used.Contains).ToArray();
        var everywhere=good.Where(n=>!used.Contains(n)).Take(3).ToArray();
        if (everywhere.Length==0) everywhere=good.Take(3).ToArray();
        var partly=standing.Where(k=>!everywhere.Contains(k.Key) && !used.Contains(k.Key) && k.Value.I("on")>=Math.Min(2,current.Count) &&
            k.Value.O("platforms").Max(p=>p.Value.Num())>=Shines).OrderByDescending(k=>k.Value.N("average"))
            .Take(3).Select(k=>k.Key).ToArray();
        var weakest=standing.Where(k=>k.Value.I("on")>=2).OrderBy(k=>k.Value.N("average")).ThenBy(k=>k.Key)
            .Take(3).Select(k=>k.Key).ToArray();
        var kinds=Families(found,saved);
        List<string> lines=["# Brief for the next batch","",
            FormattableString.Invariant($"{When(found.S("checked")):dddd, MMMM d, yyyy}. {numbers.S("text")}"),
            $"{history.A("films").Count} films in the historical comparison. These are tendencies from few films. {Writing} decides what {store.Name} is.",
            "","## What seems to work",""];
        foreach (var (_,e) in advice.Take(4))
            lines.Add($"- {e.S("if_"+e.S("side"))} *{Capital(Say(e.S("strength")))}. {Evidence(e)}.*");
        if (advice.Length==0) lines.Add("- Nothing is certain enough yet to call it advice.");
        if (found.A("rewards").Count>0)
        {
            var r=found.A("rewards")[0].Obj();
            lines.Add($"- What to aim for: {r.S("label")} on {Label(r.S("platform"))}. The film that did better at it also got more views in {Of(r.N("won"),r.I("pairs"))} comparisons.");
        }
        var kind=kinds.Where(k=>k.Average>=.5).Take(3).Select(k=>$"{k.Family} ({Percent(k.Average)})").ToArray();
        if (kind.Length!=0) lines.Add("- Story types that usually beat their neighbours: "+Listed(kind)+".");
        lines.AddRange(["","## What seems to hold films back",""]);
        if (advice.Length!=0) lines.Add("- The other side of the same evidence: "+string.Join("; ",advice.Take(4)
            .Select(k=>k.Entry.S(k.Entry.S("side")=="yes" ? "no_is" : "yes_is")))+".");
        var bad=kinds.Reverse().Where(k=>k.Average<Trails).Take(2).Select(k=>$"{k.Family} ({Percent(k.Average)})").ToArray();
        if (bad.Length!=0) lines.Add("- Story types that usually trail: "+Listed(bad)+".");
        if (weakest.Length!=0) lines.Add("- Weakest for their days: "+Listed(weakest.Select(n=>Named(saved,n)))+".");
        lines.AddRange(["",$"## Repeat, about {mix.I("proven")}% of episodes","",
            "Look for films that worked on every current platform, with at least two reporting. Repeat the quality, never the premise.",""]);
        foreach (int n in everywhere)
        {
            var t=Told(saved,n);
            lines.Add($"- {Named(saved,n)}. {t.S("premise")} Story type: {t.S("family","—")}. Opening: {t.S("hook","—")}.");
        }
        if (everywhere.Length==0) lines.Add("- No current examples meet that standard.");
        if (resting.Length!=0 && !resting.Intersect(everywhere).Any())
            lines.Add("- Left out this time, because recent episodes already built on them twice: "+Listed(resting.Take(3).Select(n=>Named(saved,n)))+".");
        lines.AddRange(["",$"## Vary, about {mix.I("variation")}%","",
            "These worked on some platforms. Keep what is good about them, tell a new story, and change one thing on purpose.",""]);
        foreach (int n in partly)
        {
            var s=standing[n].O("platforms");
            var t=Told(saved,n);
            string high=Listed(Sites.Where(p=>s.N(p)>=Shines).Select(Label));
            string low=Listed(Sites.Where(p=>s[p]!=null && s.N(p)<Works).Select(Label));
            lines.Add($"- {Named(saved,n)}, strong on {high}{(low!="" ? ", weak on "+low : "")}. {t.S("premise")} Story type: {t.S("family","—")}.");
        }
        if (partly.Length==0) lines.Add("- Nothing stands out. Try a familiar story type in a new setting.");
        lines.AddRange(["",$"## Experiment, about {mix.I("experiment")}%","",$"The last {RecentFilms(saved,Longer).Length} films hardly touched these.",""]);
        foreach (var (field,v,count,about) in HardlyTried(saved).Take(4))
            lines.Add($"- {Capital(Fields[field])} \"{v}\". {about} {(count==0 ? "Not used once." : "Used once.")}");
        lines.AddRange(["","## Give it a rest",""]);
        int last=RecentFilms(saved,Recent).Length;
        var strong=kinds.Where(k=>k.Average>=.5).Select(k=>k.Family).ToHashSet();
        foreach (var (field,v,count) in WornOut(saved).Take(3))
            lines.Add($"- {Capital(Fields[field])} \"{v}\": {count} of the last {last} films."+
                (field=="family" && strong.Contains(v) ? " It works, so use it once more at most." : ""));
        var stories=RecentFilms(saved,Recent).Reverse().Select(n=>RecentStory(saved,n)).ToArray();
        if (stories.Length!=0) lines.Add("- Stories already told lately: "+string.Join(". ",stories)+".");
        lines.AddRange(["","## Worth testing next",""]);
        foreach (var (key,e,side,main) in ToTest(found))
        {
            string other=side=="yes" ? "no" : "yes";
            lines.Add($"- `{key}` {e.S("ask")} {Capital(Say(e.S("strength")))} so far, with {main.A("yes").Count} films against {main.A("no").Count}. "+
                $"To test it, side \"{side}\": {e.S("try_"+side)}"+(e.S("guide")!="" ? "" : $" Side \"{other}\": {e.S("try_"+other)}"));
        }
        return Trim(string.Join('\n',lines)+"\n");
    }

    public static string Trim(string text,int limit=BriefWords)
    {
        var lines=text.Split('\n');
        var lengths=lines.Select(line=>Words(line).Length).ToArray();
        while (lengths.Sum()>limit)
        {
            int longest=Array.IndexOf(lengths,lengths.Max());
            var cut=Words(lines[longest]);
            if (cut.Length<=14) break;
            lines[longest]=string.Join(' ',cut.Take(Math.Max(14,cut.Length-12))).TrimEnd(',',';',':','.')+" …";
            int newLength=Words(lines[longest]).Length;
            if (newLength>=lengths[longest]) break;
            lengths[longest]=newLength;
        }
        return string.Join('\n',lines);
    }

    public string Publish(JsonObject found,Dictionary<int,JsonObject> saved,JsonObject numbers)
    {
        store.Write(Learnings,Report(found,saved,numbers.S("text")));
        string text=Daily(found,saved,numbers);
        store.Write(Brief,text);
        return text;
    }
}
