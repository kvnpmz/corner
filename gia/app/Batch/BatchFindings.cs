using System.Text.Json.Nodes;
using static Gia.BatchMath;
using static Gia.BatchResults;

namespace Gia;

public sealed partial class BatchLearn
{
    /// Rank on the weakest platform first. A comparison outside the posting day uses six nearby films.
    public static JsonObject Standing(Dictionary<int,JsonObject> table,ISet<int> only)
    {
        (string Site,string Field,int Enough)[] figures=[
            ("youtube","stayed",100),("youtube","viewed",100),("youtube","views",0),
            ("tiktok","completion",100),("tiktok","views",ShownAtAll),("instagram","views",0),("instagram","share_rate",300)];
        Dictionary<int,Dictionary<string,List<double>>> marks=[];
        foreach (var (site,field,enough) in figures)
        {
            var entries=Readings(table,only,site,field,enough);
            var days=Together(entries);
            foreach (var (n,e) in entries)
            {
                var near=entries.Keys.Where(m=>m!=n && days[n]==days[m]).ToArray();
                if (near.Length<3) near=entries.Keys.Where(m=>m!=n).OrderBy(m=>(entries[m].Published-e.Published).Duration()).Take(6).ToArray();
                if (near.Length==0) continue;
                double beaten=near.Sum(m=>e.Value>entries[m].Value ? 1 : e.Value==entries[m].Value ? .5 : 0);
                if (!marks.TryGetValue(n,out var row)) marks[n]=row=[];
                if (!row.TryGetValue(site,out var scores)) row[site]=scores=[];
                scores.Add(beaten/near.Length);
            }
        }
        return Rank(marks.Select(k=>(k.Key,k.Value.ToDictionary(item=>item.Key,item=>Rounded(item.Value.Average(),2)))));
    }

    static JsonObject Rank(IEnumerable<(int Part,Dictionary<string,double> Scores)> marks)
    {
        var rows=marks.Where(k=>k.Scores.Count>0).Select(k=>
        {
            var each=k.Scores;
            var row=Data.Object(new {platforms=each,weakest=each.Values.Min(),average=Rounded(each.Values.Average(),2),on=each.Count});
            return (n:k.Part,row);
        });
        JsonObject result=[];
        foreach (var (n,row) in rows.OrderByDescending(k=>k.row.I("on")==3).ThenByDescending(k=>k.row.N("weakest"))
            .ThenByDescending(k=>k.row.N("average")).ThenBy(k=>k.n)) result[n.ToString()]=row;
        return result;
    }

    public static JsonObject ForPlanning(JsonObject found,ISet<string> current)
    {
        var standing=Rank(found.O("standing").Select(k=>(int.Parse(k.Key),k.Value.Obj().O("platforms")
            .Where(s=>current.Contains(s.Key)).ToDictionary(s=>s.Key,s=>s.Value.Num()))));
        return Data.Object(new
        {
            @checked=found["checked"],questions=CurrentQuestions(found,current),standing,
            rewards=found.A("rewards").Select(Data.Obj).Where(r=>current.Contains(r.S("platform")))
        });
    }

    public static JsonArray Rewards(Dictionary<int,JsonObject> table,ISet<int> only)
    {
        (string Site,string Figure,string Label)[] figures=[
            ("youtube","stayed","the share of people who stay"),("youtube","viewed","the average percentage viewed"),
            ("tiktok","completion","the share who watch the full video"),("instagram","share_rate","shares per 1,000 plays"),
            ("instagram","save_rate","saves per 1,000 plays")];
        JsonArray result=[];
        foreach (var (site,figure,label) in figures)
        {
            var sign=Readings(table,only,site,figure,100);
            var seen=Readings(table,sign.Keys,site,"views",100);
            var days=Together(seen);
            double won=0;
            int pairs=0;
            foreach (int a in seen.Keys)
                foreach (int b in seen.Keys)
                    if (a<b && days[a]==days[b])
                    {
                        pairs++;
                        double both=(sign[a].Value-sign[b].Value)*(seen[a].Value-seen[b].Value);
                        won+=both>0 ? 1 : both==0 ? .5 : 0;
                    }
            if (pairs>=6) result.Add(Data.Object(new {platform=site,label,won,pairs}));
        }
        return result;
    }

    /// Look for unasked questions, keeping the count of comparisons alongside the promising ones.
    public (JsonObject[] Found,int Looked) Leads(Dictionary<int,JsonObject> table,Dictionary<int,JsonObject> saved,
        ISet<int> only,string[]? measures=null,bool everything=false)
    {
        measures ??= ["stay","finish","share","follow"];
        var facts=Facts(saved,only);
        var options=store.Words.SelectMany(field=>field.Value.Obj().O("values").Keys()
            .Select(v=>($"{field.Key} = {v}",$"{field.Key} != {v}"))).ToList();
        foreach (string field in new[]{"premise_clear_at","words","shot_seconds","turns","cuts_first_5s","longest_pause","quiet_ending","marv_share"})
        {
            var have=facts.Values.Where(f=>f[field]!=null).Select(f=>f[field]!).ToArray();
            if (have.Length<8) continue;
            double value=Rounded(Median(have.Select(Data.Num)),1);
            string cut=have.Length%2==1 && have.All(Data.IsInt) ? ((int)value).ToString() : Real(value);
            options.Add(($"{field} <= {cut}",$"{field} > {cut}"));
        }
        var asked=Questions().SelectMany(q=>new[]{q.Value.Obj().S("yes"),q.Value.Obj().S("no")}).ToHashSet();
        List<JsonObject> found=[];
        foreach (var (yesText,noText) in options)
        {
            if (!everything && (asked.Contains(yesText) || asked.Contains(noText))) continue;
            var (yes,no)=Split(facts,Data.Object(new {yes=yesText,no=noText}));
            if (yes.Length<3 || no.Length<3) continue;
            foreach (string measure in measures)
                foreach (var figure in Measures[measure].Figures)
                {
                    var r=Compare(table,facts,yes,no,figure,true);
                    if (r.S("grade") is not ("clear" or "likely")) continue;
                    var row=Data.Object(new {trait=yesText,better=r.N("share")>.5});
                    foreach (var name in new[]{"platform","label","unit","yes_median","no_median","pairs","won","luck","days"})
                        row[name]=r[name]?.DeepClone();
                    row["measure"]=measure;
                    row["films"]=r.A("yes").Count;
                    found.Add(row);
                }
        }
        int looked=options.Count*measures.Sum(m=>Measures[m].Figures.Length);
        return (found.OrderBy(r=>r.N("luck")).ThenByDescending(r=>Math.Abs(r.N("won")/r.I("pairs")-.5))
            .Take(everything ? found.Count : 8).ToArray(),looked);
    }

    public (JsonObject Found,Dictionary<int,JsonObject> Saved) Update(BatchData data,bool keep=true)
    {
        var saved=records.Everything();
        var only=Scope(data.Table,saved,store.First);
        var old=(store.Load(Findings) ?? []).O("questions");
        string today=store.Today;
        JsonObject fresh=[];
        foreach (var (key,question) in Questions())
        {
            var verdict=Judge(data.Table,saved,key,question.Obj(),only);
            var history=old.O(key).A("history").Select(Data.Obj).ToList();
            JsonObject numbers=[];
            foreach (var p in verdict.A("platforms").Select(Data.Obj).Where(p=>p.I("pairs")>0))
                numbers[p.S("platform")]=new JsonArray(p["yes_median"]?.DeepClone(),p["no_median"]?.DeepClone(),
                    p["won"]?.DeepClone(),p["pairs"]?.DeepClone());
            var summary=Data.Object(new
            {
                date=today,strength=verdict.S("strength"),side=verdict["side"],films=verdict.I("films"),numbers
            });
            if (history.Count!=0 && history[^1].S("date")==today) history.RemoveAt(history.Count-1);
            if (history.Count==0 || !JsonNode.DeepEquals(history[^1].Merge(new JsonObject {["date"]=today}),summary)) history.Add(summary);
            verdict["last_checked"]=today;
            verdict["history"]=Data.Array(history.Take(1).Concat(history.Skip(1).TakeLast(40)));
            fresh[key]=verdict;
        }
        foreach (var (key,value) in old)
            if (!fresh.ContainsKey(key)) fresh[key]=value.Obj().Merge(new JsonObject {["retired"]=true});
        var (ideas,looked)=Leads(data.Table,saved,only);
        var result=Data.Object(new
        {
            @checked=BatchStore.Iso(store.Now),films=only.Order(),questions=fresh,leads=ideas,looked_at=looked,
            standing=Standing(data.Table,only),rewards=Rewards(data.Table,only),
            captures=data.Captures.Select(c=>new {platform=c.Site,name=c.Name,observed=BatchStore.Iso(c.Observed),through=c.Through})
        });
        if (keep)
        {
            result["moved"]=records.Remember(saved,data.Table,data.Posts);
            store.Save(Findings,result);
        }
        return (result,saved);
    }
}
