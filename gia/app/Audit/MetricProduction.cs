using System.Globalization;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.SessionSources;

namespace Gia;

public static partial class Metrics
{
    static (double Start,double End)[] Sleep(JsonObject entry)
    {
        var intervals=new List<(double Start,double End)>();
        foreach (var row in entry.A("sleep"))
        {
            if (row is not JsonArray { Count:2 } pair || Time(pair[0]) is not double a || Time(pair[1]) is not double b)
                throw new Failure("invalid sleep intervals in sessions.toml");
            intervals.Add((a,b));
        }
        intervals.Sort();
        for (int j=0;j<intervals.Count;j++)
            if (intervals[j].End<=intervals[j].Start || j>0 && intervals[j].Start<intervals[j-1].End)
                throw new Failure("expected non-overlapping sleep intervals in sessions.toml");
        return [..intervals];
    }

    /// Use the model's recorded duration when present. Only elapsed intervals lose declared sleep time.
    public static JsonObject Production(Context ctx,JsonObject entry)
    {
        var summaries=new List<JsonObject>();
        var ids=new Dictionary<string,string>();
        var seen=new HashSet<string>();
        var sources=new SortedSet<string>(StringComparer.Ordinal);
        foreach (string source in new[]{"codex","claude"})
            foreach (string sid in Ids(entry,source))
            {
                var reader=Reader(source);
                string path=reader.Locate(ctx,sid) ?? throw Failure.Missing($"{source} session missing or ambiguous: {sid}");
                if (!ids.TryAdd(path,sid)) throw new Failure($"duplicate production session {sid}");
                var summary=reader.Summarize(path,seen);
                if (summary.I("calls")==0) throw new Failure($"no distinct usage records in {sid}");
                sources.Add(source);
                summaries.Add(summary);
            }
        if (summaries.Count==0) throw new Failure("no production sessions in sessions.toml");
        var sleep=Sleep(entry);
        double Excluded(double a,double b) => sleep.Sum(s=>GooseSessions.Overlap(a,b,s.Start,s.End));
        long Total(string field) => summaries.Sum(row=>Count(row,field));
        var intervals=summaries.SelectMany(s=>s.A("intervals")).Select(Data.Arr).OrderBy(i=>i[0].Num()).ToArray();
        double[] durations=intervals.Select(i=>i[2]?.Num() ?? i[1].Num()-i[0].Num()-Excluded(i[0].Num(),i[1].Num())).ToArray();
        double active=durations.Sum(), wall=intervals.Sum(i=>i[1].Num()-i[0].Num());
        var gaps=summaries.SelectMany(s=>s.A("long_gaps")).Select(Data.Doubles)
            .Where(i=>i[1]-i[0]-Excluded(i[0],i[1])>=900).Select(i=>new[]{Iso(i[0]),Iso(i[1])});
        long input=Total("input_tokens"),cached=Total("cached_tokens"),output=Total("output_tokens");
        bool polls=sources.SetEquals(["codex"]);
        return Data.Object(new
        {
            prod_session=ids.Values.First(),prod_sessions=ids.Values,backends=sources,
            models=summaries.SelectMany(s=>s.A("models").Strings()).Distinct().Order(StringComparer.Ordinal),
            prod_calls=Total("calls"),prod_input_M=Round(input/1e6,2),prod_input_tokens=input,prod_output_tokens=output,
            prod_cached_tokens=cached,cache_write_tokens=Total("cache_write_tokens"),reasoning_tokens=Total("reasoning_tokens"),
            prod_cached_M=Round(cached/1e6,2),prod_output_k=Round(output/1000d,1),
            prod_peak_ctx_k=Round(summaries.Max(s=>s.N("peak_context"))/1000,1),prod_active_min=Round(active/60,1),
            prod_turns=intervals.Length,prod_turn_minutes=durations.Select(d=>Round(d/60,1)),
            backend_timed_turns=intervals.Count(i=>i[2]!=null),wall_minus_active_min=Round((wall-active)/60,1),
            background_wait_min=Round(summaries.Sum(s=>s.N("waiting"))/60,1),incomplete=summaries.Any(s=>s.B("incomplete")),
            review_gaps=gaps,compactions=Total("compactions"),poll_calls=polls ? Total("poll_calls") : (long?)null,
            poll_share=polls && input>0 ? Round((double)Total("poll_tokens")/input,3) : (double?)null,
            poll_input_M=polls ? Round(Total("poll_tokens")/1e6,2) : (double?)null,
            tool_calls=summaries.Sum(s=>s.O("tool_calls").Sum(t=>t.Value.Int())),
            read_calls=Total("read_calls"),read_text_bytes=Total("read_bytes"),read_input_M=Round(Total("read_tokens")/1e6,2)
        });
    }

    static (long Start,long End) Bounds(JsonObject windows,int n,double now)
    {
        long Minute(JsonNode? text)
        {
            if (!DateTimeOffset.TryParseExact(text.Str(),"yyyy-MM-dd HH:mm",CultureInfo.InvariantCulture,DateTimeStyles.AssumeUniversal,out var minute))
                throw new Failure("expected a UTC window start like 2026-12-14 00:00 in sessions.toml");
            return minute.ToUnixTimeSeconds();
        }
        if (!windows.ContainsKey($"P{n}")) throw new Failure($"no window start for part {n} in sessions.toml");
        var later=windows.Where(p=>Regex.IsMatch(p.Key,@"^P[0-9]+$") && int.TryParse(p.Key.AsSpan(1),out int next) && next>n);
        return (Minute(windows[$"P{n}"]),later.Select(p=>Minute(p.Value)).DefaultIfEmpty((long)now).Min());
    }

    static JsonObject Episode(Context ctx,int n,JsonObject registry,JsonObject baseline,Dictionary<string,GooseWindow> data,
        (long Start,long End)[] merged,double now)
    {
        string key=$"P{n}";
        if (registry.O("episodes")[key] is not JsonObject { Count:>0 } entry)
            throw new Failure($"no session mapping for part {n} in sessions.toml");
        var values=Production(ctx,entry);
        values["ep"]=key;
        var ids=Ids(entry,"goose");
        var windows=registry.O("windows");
        double? hours=null;
        int? human=null;
        if (windows.ContainsKey(key))
        {
            var times=ids.SelectMany(id=>data.GetValueOrDefault(id)?.Times ?? []).ToArray();
            var (a,b)=Bounds(windows,n,times.Length>0 ? times.Max()+1 : now);
            (hours,human)=GooseSessions.Stats(data.Values,merged,a,b);
            values["window_start"]=Iso(a);
            values["window_end"]=Iso(b);
            values["scope"]="workspace";
        }
        else
        {
            if (ids.Distinct().Count()!=ids.Length || ids.Any(id=>!data.ContainsKey(id))) throw Failure.Missing($"missing Goose session for {key}");
            var scoped=ids.Select(id=>data[id]).ToArray();
            if (scoped.Length>0) (hours,human)=GooseSessions.Stats(scoped,GooseSessions.Busy(scoped),0,double.PositiveInfinity);
            values["scope"]="production";
        }
        values["busy_h"]=hours;
        values["human_msgs"]=human;
        var original=baseline.O("episodes").O(key);
        var bases=new JsonObject();
        var deltas=new JsonObject();
        void Compare(string field,JsonNode? old)
        {
            bases[field]=old?.DeepClone();
            deltas[field]=old==null || old.Num()==0 || values[field]==null ? null : Round((values.N(field)-old.Num())/old.Num()*100,1);
        }
        if (original.Count>0)
        {
            foreach (string field in new[]{"prod_calls","prod_input_M","prod_active_min","busy_h","human_msgs"})
                if (original.ContainsKey(field)) Compare(field,original[field]);
            var trigger=baseline.O("token_attribution_input_by_trigger").O(key).O("poll_wait");
            if (trigger["share"]!=null) Compare("poll_share",trigger["share"]);
        }
        return new JsonObject { ["episode"]=n, ["computed"]=values, ["baseline"]=bases, ["deltas_pct"]=deltas,
            ["baseline_partial"]=original.B("partial") };
    }

    public static JsonObject[] Compute(Context ctx,int[] parts,double? now=null)
    {
        JsonObject registry=Required(ctx);
        string file=Source(ctx,"baseline");
        JsonObject baseline=Files.Regular(file) ? Files.Load(file).Obj() : [];
        HashSet<string>? ids=parts.Any(n=>registry.O("windows").ContainsKey($"P{n}")) ? null :
            parts.SelectMany(n=>Ids(registry.O("episodes").O($"P{n}"),"goose")).ToHashSet();
        var data=Goose.Windows(ctx,ids);
        var merged=GooseSessions.Busy(data.Values);
        double moment=now ?? Telemetry.Now;
        return parts.Select(n=>Episode(ctx,n,registry,baseline,data,merged,moment)).ToArray();
    }

    static JsonObject Required(Context ctx)
    {
        string path=Source(ctx,"sessions");
        if (!Files.Regular(path)) throw Failure.Missing($"metrics sessions config is missing: {path}");
        return Registry(ctx);
    }
}
