using System.Globalization;
using System.Text.Json.Nodes;
using static Gia.BatchMath;
using static Gia.BatchPosts;
using static Gia.BatchStore;

namespace Gia;

/// Report both the evidence and the cases that go against it.
public sealed partial class BatchPages(BatchStore store)
{
    public const string Learnings="LEARNINGS.md",Brief="DAILY_BRIEF.md";
    public const int BriefWords=900,Recent=10,Longer=20;
    public const double Works=.45,Shines=.7,Trails=.4;
    public static readonly string[] Confident=["strong","fair","hint"];
    public static readonly Dictionary<string,string> Fields=new()
    {
        ["family"]="story type",["hook"]="opening",["hook_by"]="opening carried by",["place"]="place",["stakes"]="stakes",
        ["time_pressure"]="time pressure",["goon_role"]="role of gooning",["ending"]="ending",["last_laugh"]="last laugh",
        ["silent_story"]="told in pictures",["music"]="music"
    };
    static readonly Dictionary<string,string> Measured=new()
    {
        ["premise_clear_at"]="seconds until the premise is clear",["words"]="spoken words",["shot_seconds"]="seconds per shot",
        ["turns"]="turns in the story",["cuts_first_5s"]="cuts in the first 5 seconds",["longest_pause"]="seconds of silence at most",
        ["quiet_ending"]="silent seconds at the end",["marv_share"]="Marv's share of the words"
    };

    string Writing => "[WRITING.md]("+Files.Inside(store.Context.Home,"guides","WRITING.md")+")";
    public static string Say(string strength) => strength switch { "hint"=>"only a hint","no difference"=>"no difference seen",_=>strength };
    public static string Num(double? value,string unit="")
    {
        if (value is not double number) return "—";
        if (unit=="%") return FormattableString.Invariant($"{number:F1}%");
        if (Math.Abs(number)>=100) return number.ToString("N0",CultureInfo.InvariantCulture)+unit;
        string text=number.ToString("F1",CultureInfo.InvariantCulture);
        return (text.EndsWith(".0") ? text[..^2] : text)+unit;
    }

    public static string Films(IEnumerable<int> numbers,int limit=8)
    {
        var all=numbers.OrderDescending().ToArray();
        if (all.Length==0) return "none";
        return string.Join(", ",all.Take(limit))+(all.Length>limit ? $" and {all.Length-limit} more" : "");
    }

    public static string Of(double won,int pairs) => $"{Num(won)} of {pairs}";
    public static string Capital(string text) => text.Length==0 ? "" : char.ToUpperInvariant(text[0])+text[1..];
    public static string Listed(IEnumerable<string> items)
    {
        var list=items.ToArray();
        return list.Length<3 ? string.Join(" and ",list) : string.Join(", ",list[..^1])+" and "+list[^1];
    }

    public static string Days(int count) => count==1 ? "one posting day" : $"{count} posting days";
    public static string Named(Dictionary<int,JsonObject> saved,int n) =>
        $"{(saved[n].S("title") is {Length:>0} name ? name : "Untitled")} ({n})";
    public static JsonObject Told(Dictionary<int,JsonObject> saved,int n) =>
        saved.GetValueOrDefault(n)?["described"] as JsonObject ?? [];
    static string Percent(double n) => FormattableString.Invariant($"{n*100:F0}%");

    public static string ResultLine(JsonObject entry,JsonObject part)
    {
        string label=Label(part.S("platform"))+", "+part.S("label");
        if (part["yes_median"]==null) return $"- {label}: no comparable films yet.";
        string line=$"- {label}: {Num(part.N("yes_median"),part.S("unit"))} for {entry.S("yes_is")} ({part.A("yes").Count}), "+
            $"{Num(part.N("no_median"),part.S("unit"))} for {entry.S("no_is")} ({part.A("no").Count}).";
        if (part.I("pairs")==0) return line+" None of them went up on the same day.";
        line+=$" The first group won {Of(part.N("won"),part.I("pairs"))} same-day comparisons over {Days(part.I("days"))}";
        if (part["share_without_best"]!=null && part.S("grade") is "clear" or "likely" or "open")
            line+=$", {Percent(part.N("share_without_best"))} without the best film (Part {part.I("best")})";
        line+=".";
        double gap=part.N("length_gap");
        if (Math.Abs(gap)>4) line+=$" Careful: the first group is {Num(Math.Abs(gap))} s {(gap>0 ? "longer" : "shorter")}.";
        return line;
    }

    public static bool AgainstGuide(JsonObject entry) => entry.S("side")!="" && entry.S("guide")!="" &&
        entry.S("side")!=entry.S("guide") && Confident.Contains(entry.S("strength"));

    public static JsonObject MainResult(JsonObject entry) =>
        entry.A("platforms").Select(Data.Obj).MaxBy(p=>p.I("pairs"))!;

    static IEnumerable<string> Finding(string key,JsonObject entry,bool full)
    {
        string side=entry.S("side"),strength=entry.S("strength");
        string verdict=$"**{Capital(Say(strength))}.**";
        if (strength=="mixed") verdict+=" The platforms disagree.";
        else if (side!="") verdict+=side=="yes" ? " Yes, it looks that way." : " No, it looks the other way round.";
        List<string> lines=full ? [$"### {entry.S("ask")}","",$"{verdict} `{key}`",""] : [$"**{entry.S("ask")}** `{key}`",""];
        lines.AddRange(entry.A("platforms").Select(p=>ResultLine(entry,p.Obj())));
        var main=MainResult(entry);
        string against=main.A("against").Count>0 && Confident.Contains(strength)
            ? $" Speaks against it: {Films(main.A("against").Select(Data.Int))}." : "";
        lines.Add($"- Films: {Films(main.A("yes").Select(Data.Int))} against {Films(main.A("no").Select(Data.Int))}.{against}");
        if (entry.S("caution")!="") lines.Add("- Careful: "+entry.S("caution"));
        if (side!="" && Confident.Contains(strength))
        {
            if (entry.B("fixed")) lines.Add($"- {entry.S("guide_says")} That stays as it is, whatever the numbers say.");
            else if (AgainstGuide(entry))
                lines.Add($"- For the owner: {entry.S("guide_says")} These numbers point the other way. Writers are not told, because only you change that.");
            else lines.Add("- For writing: "+entry.S("if_"+side));
        }
        var tested=entry.A("tests").Select(Data.Obj).Where(t=>t["delivered"]!=null).ToArray();
        if (tested.Length!=0)
            lines.Add("- Made to test it: "+string.Join(", ",tested.Select(t=>$"Part {t.I("part")}"+
                (t.B("delivered") ? "" : " (the finished film does something else, so it does not count)")))+".");
        lines.Add("- "+StorySoFar(entry));
        lines.Add("");
        return lines;
    }

    static string StorySoFar(JsonObject entry)
    {
        List<(string Date,string Text)> steps=[];
        foreach (var h in entry.A("history").Select(Data.Obj))
        {
            string text=Say(h.S("strength"))+(h.S("side")!="" ? ", in favor of "+entry.S(h.S("side")+"_is") : "");
            if (steps.Count==0 || steps[^1].Text!=text) steps.Add((h.S("date"),text));
        }
        string start=$"Last checked {entry.S("last_checked")}. ";
        if (steps.Count==1) return start+$"Same verdict since {steps[0].Date}.";
        return start+"Verdicts so far: "+string.Join("; ",steps.TakeLast(5).Select(s=>s.Date+" "+s.Text))+".";
    }

    public static string LeadLine(JsonObject lead)
    {
        string[] bits=lead.S("trait").Split(' ',3);
        string trait=bits[1]=="<=" ? $"{bits[2]} or fewer {Measured[bits[0]]}" : $"{Fields.GetValueOrDefault(bits[0],bits[0])} \"{bits[2]}\"";
        string word=lead.B("better") ? "better" : "worse";
        return $"- {Capital(trait)}: {word} on {Label(lead.S("platform"))}, {lead.S("label")} "+
            $"({Num(lead.N("yes_median"),lead.S("unit"))} against {Num(lead.N("no_median"),lead.S("unit"))}, "+
            $"won {Of(lead.N("won"),lead.I("pairs"))} over {Days(lead.I("days"))}, {lead.I("films")} films).";
    }

    public static (string Family,double Weakest,double Average,int[] Parts)[] Families(JsonObject found,Dictionary<int,JsonObject> saved,int least=3)
    {
        var values=found.O("standing").Select(k=>(n:int.Parse(k.Key),row:k.Value.Obj()))
            .Where(k=>k.row.I("on")>=2 && Told(saved,k.n).S("family")!="");
        return values.GroupBy(k=>Told(saved,k.n).S("family")).Where(g=>g.Count()>=least).Select(g=>(
            Family:g.Key,Weakest:Median(g.Select(k=>k.row.N("weakest"))),Average:Median(g.Select(k=>k.row.N("average"))),
            Parts:g.Select(k=>k.n).ToArray())).OrderByDescending(r=>r.Average).ThenBy(r=>r.Family,StringComparer.Ordinal).ToArray();
    }

    public static string CaptureLine(JsonObject found)
    {
        var latest=found.A("captures").Select(Data.Obj).GroupBy(c=>c.S("platform")).ToDictionary(g=>g.Key,g=>g.Last());
        string line=string.Join(", ",Sites.Where(latest.ContainsKey).Select(s=>
            FormattableString.Invariant($"{Label(s)} read {When(latest[s].S("observed")):MMM d HH:mm}")));
        return line=="" ? "no analytics yet" : line;
    }

    public string Report(JsonObject found,Dictionary<int,JsonObject> saved,string freshness="")
    {
        var live=found.O("questions").Where(q=>!q.Value.Obj().B("retired")).ToArray();
        var order=BatchLearn.Strengths.Keys.ToList();
        int judged=live.Sum(q=>q.Value.Obj().A("platforms").Count);
        int[] numbers=found.A("films").Select(Data.Int).ToArray();
        string span=numbers.Length>0 ? $"Parts {numbers.Min()} to {numbers.Max()}" : "none yet";
        List<string> lines=["# What we have learned","",
            FormattableString.Invariant($"Worked out by the program on {When(found.S("checked")):MMMM d, yyyy} from {numbers.Length} posted films ({span}). {Capital(CaptureLine(found))}."),
            "","This report includes all saved history. The daily brief weighs only current platforms. "+freshness,
            "","These are patterns, not proof. A film can do well for reasons nobody wrote down. "+
            $"Nothing here changes a creative rule. {Writing} and the owner decide.","",
            "The program compares films that went up on the same day, at about the same age, and counts how often each side wins. "+
            $"Half would mean no difference. It checked {judged} comparisons, so some of the hints are probably luck.","",
            "| Word | Meaning |","|---|---|",..BatchLearn.Strengths.Select(k=>$"| {Capital(Say(k.Key))} | {Capital(k.Value)} |"),""];
        if (found.A("rewards").Count>0)
        {
            lines.AddRange(["## What brings views","","In same-day comparisons, the film that did better at this also got more views:",""]);
            foreach (var r in found.A("rewards").Select(Data.Obj))
                lines.Add($"- {Label(r.S("platform"))}, {r.S("label")}: {Of(r.N("won"),r.I("pairs"))} times.");
            lines.Add("");
        }
        (string Head,string[] Kinds,bool Full)[] sections=[("Findings",Confident,true),("Contradictory",["mixed"],true),
            ("Still open",["open"],false),("No difference seen",["no difference"],false),("Not enough films yet",["too little data"],false)];
        foreach (var (head,kinds,full) in sections)
        {
            var entries=live.Where(q=>kinds.Contains(q.Value.Obj().S("strength"))).OrderBy(q=>order.IndexOf(q.Value.Obj().S("strength")))
                .ThenBy(q=>q.Key,StringComparer.Ordinal).ToArray();
            if (entries.Length==0) continue;
            lines.AddRange(["## "+head,""]);
            foreach (var (key,entry) in entries) lines.AddRange(Finding(key,entry.Obj(),full));
        }
        lines.AddRange(["## Patterns nobody asked about","",
            $"The program also looked at {found.I("looked_at")} combinations of trait and number. With that many, some look good by accident. "+
            "Use them as ideas for a test, never as advice.",""]);
        lines.AddRange(found.A("leads").Take(6).Select(l=>LeadLine(l.Obj())).DefaultIfEmpty("- None yet."));
        lines.AddRange(["","## How the films did","",
            "Each number says how many of the films posted around the same time this one beat, on average over the measures of that platform.","",
            "| Part | Title | YouTube | TikTok | Instagram |","|---|---|---:|---:|---:|"]);
        var rows=found.O("standing").ToArray();
        var shown=rows.Length<=24 ? rows : rows.Take(12).Concat(rows.TakeLast(12)).ToArray();
        foreach (var (key,row) in shown)
        {
            var values=row.Obj().O("platforms");
            string cells=string.Join(" | ",Sites.Select(s=>values.ContainsKey(s) ? Percent(values.N(s)) : "—"));
            lines.Add($"| {key} | {saved[int.Parse(key)].S("title")} | {cells} |");
        }
        if (rows.Length>shown.Length) lines.AddRange(["",$"{rows.Length-shown.Length} films in between are left out here. `gia batch film N` shows any film."]);
        var families=Families(found,saved,2);
        if (families.Length!=0)
        {
            lines.AddRange(["","## Story types","","| Story type | Films | Typical | On its weakest platform |","|---|---|---:|---:|"]);
            foreach (var (family,weakest,average,parts) in families)
                lines.Add($"| {Capital(family)} | {Films(parts)} | {Percent(average)} | {Percent(weakest)} |");
        }
        var retired=found.O("questions").Select(q=>q.Value.Obj()).Where(e=>e.B("retired")).ToArray();
        if (retired.Length!=0)
        {
            lines.AddRange(["","## No longer asked",""]);
            foreach (var e in retired) lines.Add($"- {e.S("ask")} Last verdict: {Say(e.S("strength"))}, {e.S("last_checked")}.");
        }
        return string.Join('\n',lines)+"\n";
    }
}
