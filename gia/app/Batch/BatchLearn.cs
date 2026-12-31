using System.Globalization;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.BatchMath;
using static Gia.BatchResults;

namespace Gia;

/// Judge a question using the same minimum counts, competing films and uncertainty tests on each platform.
public sealed partial class BatchLearn(BatchStore store)
{
    public const string Findings="findings.json",Extra="questions.json";
    public static readonly Dictionary<string,string> Strengths=new()
    {
        ["strong"]="fair, and at least 3 films made on purpose to test it point the same way",
        ["fair"]="the same side wins on several posting days, with and without the best film, and luck is an unlikely reason",
        ["hint"]="one side wins more often than chance would suggest, but it could still be luck",
        ["mixed"]="the platforms point in different directions",
        ["no difference"]="both sides do about equally well",
        ["open"]="there are enough films, but no clear answer yet",
        ["too little data"]="too few comparable films"
    };
    static readonly string[] Kept=["yes_is","no_is","expect","caution","if_yes","if_no","try_yes","try_no","guide","guide_says","fixed"];
    static readonly Regex Condition=new(@"^\s*([a-z_0-9]+)\s*(<=|>=|!=|<|>|=)\s*(.+?)\s*$");
    readonly BatchRecords records=new(store);

    public JsonObject Questions()
    {
        var questions=store.Questions.DeepClone().AsObject();
        foreach (var (key,value) in store.Load(Extra) ?? [])
            if (!questions.ContainsKey(key))
                questions[key]=value.Obj().Merge(new JsonObject { ["added"]=value.Obj().S("added") });
        return questions;
    }

    public static bool? Check(JsonObject facts,string condition)
    {
        bool outcome=true;
        foreach (var piece in Regex.Split(condition,@"\s+and\s+"))
        {
            var match=Condition.Match(piece);
            if (!match.Success) throw new Failure($"Cannot read \"{piece}\". Write it like: goon_first <= 10");
            string field=match.Groups[1].Value,op=match.Groups[2].Value,wanted=match.Groups[3].Value;
            var have=facts[field];
            if (have==null) return null;
            bool boolean=have.GetValueKind() is System.Text.Json.JsonValueKind.True or System.Text.Json.JsonValueKind.False;
            if (op is "=" or "!=")
            {
                string text=boolean ? have.Bool() ? "yes" : "no" : have.ToString();
                outcome&=wanted.Split(',',StringSplitOptions.TrimEntries).Contains(text,StringComparer.OrdinalIgnoreCase)==(op=="=");
            }
            else
            {
                if (have.IsString()) throw new Failure($"\"{field}\" holds words. Compare it with = or !=.");
                if (!double.TryParse(wanted,NumberStyles.Float,CultureInfo.InvariantCulture,out double limit))
                    throw new Failure($"Use a number after {field} {op}.");
                double x=boolean ? have.Bool() ? 1 : 0 : have.Num();
                outcome&=op switch { "<="=>x<=limit,">="=>x>=limit,"<"=>x<limit,_=>x>limit };
            }
        }
        return outcome;
    }

    public static (int[] Yes,int[] No) Split(Dictionary<int,JsonObject> facts,JsonObject question)
    {
        List<int> yes=[],no=[];
        foreach (var (n,row) in facts)
        {
            bool? answer=Check(row,question.S("yes"));
            if (answer==true) yes.Add(n);
            else if (question.S("no")!="" ? Check(row,question.S("no"))==true : answer==false) no.Add(n);
        }
        return (yes.ToArray(),no.ToArray());
    }

    static (int Pairs,double Won,List<double> Gaps) Wins(Dictionary<int,BatchReading> entries,
        Dictionary<int,int> days,int[] yes,int[] no,int? ignore=null)
    {
        List<double> gaps=[];
        double won=0;
        foreach (int a in yes)
            foreach (int b in no)
                if (a!=ignore && b!=ignore && days[a]==days[b] && Fair(entries[a],entries[b]))
                {
                    double gap=entries[a].Value-entries[b].Value;
                    won+=gap>0 ? 1 : gap==0 ? .5 : 0;
                    gaps.Add(gap);
                }
        return (gaps.Count,won,gaps);
    }

    static Dictionary<int,BatchReading> Readings(Dictionary<int,JsonObject> table,IEnumerable<int> parts,string site,string figure,int enough)
    {
        Dictionary<int,BatchReading> values=[];
        foreach (int n in parts)
            if (table.TryGetValue(n,out var row) && Value(row,site,figure,enough) is BatchReading v) values[n]=v;
        return values;
    }

    public static JsonObject Compare(Dictionary<int,JsonObject> table,Dictionary<int,JsonObject> facts,int[] yes,int[] no,
        BatchFigure figure,bool quick=false)
    {
        var entries=Readings(table,yes.Concat(no),figure.Site,figure.Field,figure.Enough);
        var a=yes.Where(entries.ContainsKey).ToArray();
        var b=no.Where(entries.ContainsKey).ToArray();
        var result=Data.Object(new
        {
            platform=figure.Site,label=figure.Name,unit=figure.Unit,yes=a.Order(),no=b.Order()
        });
        if (a.Length==0 || b.Length==0) { result["grade"]="too little data"; return result; }
        var days=Together(entries);
        var (pairs,won,gaps)=Wins(entries,days,a,b);
        result["yes_median"]=Rounded(Median(a.Select(n=>entries[n].Value)),2);
        result["no_median"]=Rounded(Median(b.Select(n=>entries[n].Value)),2);
        result["pairs"]=pairs;
        result["won"]=won;
        result["days"]=a.Select(n=>days[n]).Intersect(b.Select(n=>days[n])).Count();
        result["ages"]=new JsonArray((int)Math.Round(entries.Values.Min(e=>e.Age)),(int)Math.Round(entries.Values.Max(e=>e.Age)));
        if (pairs>0)
        {
            result["share"]=Rounded(won/pairs,2);
            result["gap"]=Rounded(Median(gaps),2);
            int best=entries.MaxBy(k=>k.Value.Value).Key;
            var (p,w,_)=Wins(entries,days,a,b,best);
            result["best"]=best;
            result["share_without_best"]=p>0 ? Rounded(w/p,2) : null;
            if (pairs>=6) result["luck"]=Rounded(Luck(entries,days,a,b,won,pairs,quick ? 400 : 4000),4);
        }
        if (figure.Field is "viewed" or "completion" or "watch")
        {
            double Length(int[] group) => Median(group.Where(n=>facts[n]["seconds"]!=null).Select(n=>facts[n].N("seconds")));
            result["length_gap"]=Rounded(Length(a)-Length(b),1);
        }
        result["against"]=Data.Array(Counter(entries,days,a,b,result));
        result["grade"]=Grade(result);
        return result;
    }

    static int[] Counter(Dictionary<int,BatchReading> entries,Dictionary<int,int> days,int[] yes,int[] no,JsonObject result)
    {
        if (result.I("pairs")==0 || result.N("share")==.5) return [];
        var (winners,losers)=result.N("share")>.5 ? (yes,no) : (no,yes);
        Dictionary<int,double> rank=[];
        foreach (var (group,rivals,sign) in new[]{(winners,losers,-1),(losers,winners,1)})
            foreach (int n in group)
            {
                var same=rivals.Where(m=>days[m]==days[n]).Select(m=>entries[n].Value-entries[m].Value).ToArray();
                if (same.Length!=0 && sign*Median(same)>0) rank[n]=Math.Abs(Median(same));
            }
        return rank.OrderByDescending(k=>k.Value).Take(4).Select(k=>k.Key).Order().ToArray();
    }

    public static string Grade(JsonObject r)
    {
        int min=Math.Min(r.A("yes").Count,r.A("no").Count);
        if (min<3 || r.I("pairs")<6) return "too little data";
        double margin=Math.Abs(r.N("share")-.5);
        bool holds=r["share_without_best"]?.Num() is double left && (left-.5)*(r.N("share")-.5)>0 && Math.Abs(left-.5)>=.1;
        if (r.N("luck")<=.05 && margin>=.2 && r.I("days")>=3 && min>=5 && holds && Math.Abs(r.N("length_gap"))<=4) return "clear";
        if (r.N("luck")<=.15 && margin>=.15 && holds) return "likely";
        return margin<.1 ? "no difference" : "open";
    }

    public static IEnumerable<(int Part,string Side)> PlannedTests(Dictionary<int,JsonObject> saved,string key)
    {
        foreach (var (n,record) in saved)
            if (record["intended"]?["test"] is JsonObject test && test.S("question")==key) yield return (n,test.S("side"));
    }

    Dictionary<int,JsonObject> Facts(Dictionary<int,JsonObject> saved,ISet<int>? only)
    {
        Dictionary<int,JsonObject> facts=[];
        foreach (var (n,r) in saved)
            if ((only==null || only.Contains(n)) && records.Traits(r) is {Count:>0} item) facts[n]=item;
        return facts;
    }

    public JsonObject Judge(Dictionary<int,JsonObject> table,Dictionary<int,JsonObject> saved,string key,JsonObject question,ISet<int>? only=null)
    {
        var facts=Facts(saved,only);
        var (yes,no)=Split(facts,question);
        string measure=question.S("measure");
        if (!Measures.TryGetValue(measure,out var rule))
            throw new Failure($"Unknown measure {measure}. Use one of {string.Join(", ",Measures.Keys)}.");
        var parts=rule.Figures.Select(f=>Compare(table,facts,yes,no,f)).ToArray();
        var tests=PlannedTests(saved,key).Select(t=>new
        {
            part=t.Part,side=t.Side,delivered=Check(facts.GetValueOrDefault(t.Part) ?? [],question.S(t.Side))
        }).ToArray();
        var kept=tests.Where(t=>t.delivered==true).Select(t=>t.part).ToHashSet();
        if (kept.Count>=3)
        {
            int[] Group(int[] values) => values.Where(kept.Contains).ToArray() is {Length:>0} subset ? subset : values;
            foreach (var (figure,part) in rule.Figures.Zip(parts))
            {
                var r=Compare(table,facts,Group(yes),Group(no),figure,true);
                if (r.I("pairs")>=6 && Math.Abs(r.N("share")-.5)>=.15 &&
                    r.A("yes").Concat(r.A("no")).Count(n=>kept.Contains(n.Int()))>=3)
                    part["tested_side"]=r.N("share")>.5 ? "yes" : "no";
            }
        }
        var (strength,side)=Verdict(parts);
        var result=Data.Object(new { ask=question.S("ask"),measure,strength,side,platforms=parts,films=yes.Length+no.Length,tests });
        foreach (string field in Kept)
            if (question.ContainsKey(field)) result[field]=question[field]?.DeepClone();
        return result;
    }

    // Apply the same corroboration and disagreement tests to history and to the current subset.
    static (string Strength,string? Side) Verdict(JsonObject[] parts)
    {
        var winners=parts.Where(p=>p.S("grade") is "clear" or "likely").ToArray();
        var sides=winners.Select(p=>p.N("share")>.5 ? "yes" : "no").Distinct().ToArray();
        var grades=parts.Select(p=>p.S("grade")).ToHashSet();
        string? side=sides.Length==1 ? sides[0] : null;
        string strength;
        if (side==null && winners.Length>0) strength="mixed";
        else if (side!=null)
        {
            bool disagree=parts.Any(p=>p["share"]!=null && p.S("grade")!="too little data" &&
                (p.N("share")>.5)!=(side=="yes") && Math.Abs(p.N("share")-.5)>=.15);
            bool backed=winners.Length>=2 || winners.Any(p=>p.S("grade")=="clear" && p.N("luck")<=.01);
            strength=disagree ? "mixed" : grades.Contains("clear") && backed ? "fair" : "hint";
            if (strength=="fair" && parts.Any(p=>p.S("tested_side")==side)) strength="strong";
        }
        else strength=grades.All(g=>g=="too little data") ? "too little data" : grades.Contains("open") ? "open" : "no difference";
        return (strength,side);
    }

    static JsonObject CurrentQuestions(JsonObject found,ISet<string> current)
    {
        JsonObject result=[];
        foreach (var (key,value) in found.O("questions"))
        {
            var entry=value.Obj();
            if (entry.B("retired")) continue;
            var parts=entry.A("platforms").Select(Data.Obj).Where(p=>current.Contains(p.S("platform"))).ToArray();
            if (parts.Length==0) continue;
            if (parts.Length==entry.A("platforms").Count)
            {
                result[key]=entry.DeepClone();
                continue;
            }
            var (strength,side)=Verdict(parts);
            result[key]=entry.Merge(Data.Object(new {strength,side,platforms=parts}));
        }
        return result;
    }

    public static HashSet<int> Scope(Dictionary<int,JsonObject> table,Dictionary<int,JsonObject> saved,int first) =>
        saved.Keys.Where(n=>n>=first && table.TryGetValue(n,out var row) && row.Any(k=>k.Value.Obj().S("state")!="uncertain"))
            .Order().ToHashSet();

    public HashSet<string> KnownTraits() => records.Everything().Values.SelectMany(r=>records.Traits(r).Keys()).ToHashSet();

    public void AddQuestion(string key,JsonObject entry)
    {
        if (!Regex.IsMatch(key,@"\A[a-z][a-z0-9-]{2,30}\z"))
            throw new Failure("Give the question a short name such as cold-open, in small letters.");
        using var guard=store.Lock("questions");
        if (Questions().ContainsKey(key)) throw new Failure($"There is already a question called {key}.");
        foreach (var field in new[]{"ask","yes","no","yes_is","no_is","measure","try_yes","try_no","if_yes","if_no"})
            if (entry.S(field)=="") throw new Failure($"The question needs \"{field}\".");
        if (!Measures.ContainsKey(entry.S("measure")))
            throw new Failure($"Unknown measure {entry.S("measure")}. Use one of {string.Join(", ",Measures.Keys)}.");
        var known=KnownTraits();
        foreach (string side in new[]{"yes","no"})
            foreach (string piece in Regex.Split(entry.S(side),@"\s+and\s+"))
            {
                var match=Condition.Match(piece);
                if (!match.Success || !known.Contains(match.Groups[1].Value))
                    throw new Failure($"\"{piece}\" does not name anything the records know. They know: {string.Join(", ",known.Order(StringComparer.Ordinal))}.");
            }
        var extra=store.Load(Extra) ?? [];
        extra[key]=entry.Merge(Data.Object(new {added=store.Today,expect=entry.S("expect","yes")}));
        store.Save(Extra,extra);
    }
}
