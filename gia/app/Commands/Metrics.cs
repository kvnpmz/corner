using System.Globalization;
using System.Text;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.SessionSources;

namespace Gia;

/// Discover production sessions, compare a film with the baseline or audit a released batch.
public static partial class Metrics
{
    public static int[]? ParseEpisodes(string? text,string flag="--episodes")
    {
        if (string.IsNullOrEmpty(text)) return null;
        var hit=Regex.Match(text.Trim(),@"^([0-9]+)(?:\s*-\s*([0-9]+))?$");
        if (!hit.Success || !int.TryParse(hit.Groups[1].Value,out int a) ||
            !int.TryParse(hit.Groups[2].Success ? hit.Groups[2].Value : hit.Groups[1].Value,out int b))
            throw Failure.Usage($"{flag} must look like 5-10 or 11");
        if (b<a) throw Failure.Usage($"{flag} range is reversed");
        if (b-a>50) throw Failure.Usage($"{flag} range is too wide");
        return Enumerable.Range(a,b-a+1).ToArray();
    }

    static string Format(JsonObject item)
    {
        var values=item.O("computed");
        var deltas=item.O("deltas_pct");
        string Pair(string name,int digits)
        {
            if (values[name]==null) return "-";
            string text=values.N(name).ToString("F"+digits,CultureInfo.InvariantCulture);
            if (deltas[name]!=null)
            {
                double change=deltas.N(name);
                text+=" ("+(double.IsNegative(change) ? "" : "+")+change.ToString("F1",CultureInfo.InvariantCulture)+"%)";
            }
            return text;
        }
        var models=values.A("models").Strings();
        string note=item.B("baseline_partial") ? " (baseline partial)" : "";
        if (values.B("incomplete")) note+=" (partial)";
        if (values.A("review_gaps").Count>0) note+=" (review long gaps in --json)";
        return $"P{item.I("episode")} calls {Pair("prod_calls",0)} input_M {Pair("prod_input_M",2)} "+
            $"active_min {Pair("prod_active_min",1)} busy_h {Pair("busy_h",2)} human {Pair("human_msgs",0)} "+
            $"poll {Pair("poll_share",3)} reads ~{values.I("read_calls")} "+
            string.Join(",",models.Length>0 ? models : values.A("backends").Strings())+note;
    }

    static string Write(Context ctx,JsonObject[] items)
    {
        string path=Source(ctx,"episodes_jsonl");
        using var held=Locks.Take(ctx,"metrics",wait:5);
        if (File.Exists(path) && !Files.Singular(path)) throw Failure.Refuse("Use an unlinked metrics output");
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        string now=Iso(Telemetry.Now);
        var records=new StringBuilder();
        foreach (var item in items)
        {
            var row=new JsonObject { ["at"]=now };
            foreach (var (key,value) in item) row[key]=value?.DeepClone();
            records.AppendLine(row.ToJsonString(Files.Json));
        }
        File.AppendAllText(path,records.ToString());
        return path;
    }

    static Result Discover(Context ctx,int n)
    {
        var groups=Productions(ctx,[n])[n];
        var toml=new List<string>();
        foreach (var (backend,kinds) in groups)
        {
            toml.Add($"[episodes.P{n}.sessions.{backend}]");
            bool any=false;
            foreach (var (key,ids) in kinds.Obj())
            {
                var values=ids.Arr();
                if (values.Count==0) continue;
                any=true;
                var words=values.Select(v=>v!.ToJsonString(Files.Json)).ToArray();
                var value=backend=="codex" && key=="prod" && values.Count==1 ? words[0] : "["+string.Join(", ",words)+"]";
                toml.Add(key+" = "+value);
            }
            if (!any) toml.Add($"# no matching {backend} sessions");
            toml.Add("");
        }
        var result=new Result { Episode=n,MaxLines=ctx.Settings.Number("limits.metrics_lines",25) };
        result.Note($"discover P{n} • check session IDs before saving");
        result.Summary.AddRange(toml);
        result.Note("paste the TOML block into "+Source(ctx,"sessions"));
        foreach (var (key,value) in groups) result.Data[key]=value;
        result.Data["toml"]=string.Join('\n',toml);
        return result;
    }

    public static Result Run(Context ctx)
    {
        var args=ctx.Parse("write draft","episodes discover audit against");
        args.Require(0);
        if (ParseEpisodes(args.Get("audit"),"--audit") is int[] batch)
            return AuditReport.Run(ctx,batch,ParseEpisodes(args.Get("against"),"--against"),args.Has("draft"));
        if (args.Has("against") || args.Has("draft")) throw Failure.Usage("--against and --draft go with --audit A-B");
        if (args.Get("discover") is string film) return Discover(ctx,ctx.Select(film));
        var parts=ParseEpisodes(args.Get("episodes"));
        bool write=args.Has("write");
        if (parts==null)
        {
            int[] known=Required(ctx).O("episodes").Keys().Where(k=>Regex.IsMatch(k,@"^P[0-9]+$"))
                .Select(k=>int.Parse(k.AsSpan(1),CultureInfo.InvariantCulture)).Order().ToArray();
            if (known.Length==0) throw new Failure("no episodes in metrics/sessions.toml");
            parts=write ? known : [known[^1]];
        }
        var items=Compute(ctx,parts);
        var result=new Result { MaxLines=ctx.Settings.Number("limits.metrics_lines",25) };
        result.Summary.AddRange(items.Select(Format));
        result.Data["episodes"]=items.ToDictionary(item=>item.I("episode").ToString(CultureInfo.InvariantCulture));
        result.Data["baseline"]=Source(ctx,"baseline");
        if (write)
        {
            string path=Write(ctx,items);
            result.Note($"wrote {items.Length} episode line(s) to {path}");
            result.Data["wrote"]=path;
        }
        return result.Suggest($"gia metrics --episodes {parts[^1]}-{parts[^1]} --json");
    }
}
