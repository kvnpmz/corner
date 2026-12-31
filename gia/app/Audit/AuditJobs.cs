using System.Globalization;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

public static partial class Audit
{
    static readonly Dictionary<string,string> Groups = new()
    {
        ["voices"]="voice",["approve"]="voice",["prep"]="voice",["compile"]="preview",["preview"]="preview",
        ["rehearse"]="preview",["prepare"]="pre",["check"]="check",["verify"]="verify",["listen"]="listen",
        ["trial"]="trial",["eyes"]="trial",["gate"]="gate",["release"]="release"
    };
    static readonly string[] Order = ["copy","copy failed","draft","draft failed","verify","check","pre","voice","preview","release","gate","listen","trial","other"];
    public static readonly string[] Builds = Order[..4];
    static readonly Regex Outcome = new(@"^RESULT (\S+) cmd=(\S+).*?secs=([\d.]+)(.*)",RegexOptions.Multiline);
    static double Number(string s) => double.Parse(s,CultureInfo.InvariantCulture);
    static double? Stamp(string s)
    {
        if (DateTimeOffset.TryParseExact(s,["yyyyMMdd'T'HHmmss'Z'","yyyyMMdd-HHmmss"],CultureInfo.InvariantCulture,
            DateTimeStyles.AssumeUniversal,out var value)) return value.ToUnixTimeSeconds();
        return SessionSources.Seconds(s);
    }

    /// Count time with at least one, two or three simultaneous jobs without counting a second twice.
    public static double Clock(IEnumerable<(double A,double B)> spans,int others=0)
    {
        var changes = new SortedDictionary<double,int>();
        foreach (var (a,b) in spans.Where(s => s.A < s.B))
        {
            changes[a] = changes.GetValueOrDefault(a)+1;
            changes[b] = changes.GetValueOrDefault(b)-1;
        }
        double sum=0,last=0;
        int running=0;
        foreach (var (t,delta) in changes)
        {
            if (running > others) sum += t-last;
            last=t;
            running+=delta;
        }
        return sum;
    }

    static double Queue(string? log,double end)
    {
        double? start=null;
        if (log==null) return 0;
        foreach (string line in File.ReadLines(log))
        {
            var m=Regex.Match(line,@"^\[(\S+Z)\] (queued for|slot acquired)");
            if (!m.Success || Stamp(m.Groups[1].Value) is not double t) continue;
            start??=t;
            if (m.Groups[2].Value=="slot acquired") return t-start.Value;
        }
        return end-(start ?? end);
    }

    /// Read the event log once. Measured admission and execution take precedence over older log estimates.
    public static List<AuditJob> Logged(string folder)
    {
        string cli=Files.Inside(folder,"checks","cli");
        string events=Files.Inside(cli,"events.jsonl");
        if (!Files.Regular(events)) return [];
        var saved = Directory.EnumerateFiles(cli,"*Z.log").Where(Files.Regular).Order(StringComparer.Ordinal)
            .Select(p => (Path:p,Name:Path.GetFileNameWithoutExtension(p)))
            .Where(f => f.Name.Contains('-')).Select(f => (f.Path,Cmd:f.Name[..f.Name.LastIndexOf('-')],T:Stamp(f.Name[(f.Name.LastIndexOf('-')+1)..])))
            .Where(f => f.T!=null).ToLookup(f => f.Cmd);
        var seen=new HashSet<string>();
        List<AuditJob> jobs=[];
        foreach (string line in File.ReadLines(events))
        {
            JsonObject? e;
            try { e=JsonNode.Parse(line) as JsonObject; } catch (JsonException) { continue; }
            if (e==null || !e["cmd"].IsString() || !e["result"].IsString() || SessionSources.Time(e["ts"]) is not double t) continue;
            string mode=e.S("mode").Split(' ')[0], cmd=e.S("cmd"), result=e.S("result");
            double secs=e["secs"]?.Num() ?? 0;
            var j=new AuditJob { A=t-(mode=="rehearse" ? 0 : secs),Kind=cmd is "build" or "direct" ? mode :
                mode=="--candidate" ? "candidate" : cmd,Ok=result=="ok",Result=result,Sha=e["sha"]?.Str() };
            j.Group=j.Kind switch
            {
                "candidate"=>j.Ok ? "copy" : "copy failed",
                "workprint"=>j.Ok ? "draft" : "draft failed",
                _=>Groups.GetValueOrDefault(j.Kind,"other")
            };
            var data=e["resources"] as JsonObject ?? [];
            j.Run=data["id"]?.Str();
            double offset;
            if (data["version"]?.Int()==1)
            {
                string[] fields=["requested","completed","queue_seconds","execution_seconds","total_seconds"];
                if (string.IsNullOrEmpty(j.Run) || fields.Any(k=>!data[k].IsNumber()) || !seen.Add(j.Run)) continue;
                j.Measured=true;
                j.A=data.N("requested");
                j.B=data.N("completed");
                j.Start=data["work_started"]?.Num() is double started && started!=0 ? started : j.B;
                j.Queued=data.N("queue_seconds");
                j.Secs=data.N("execution_seconds");
                offset=data.N("total_seconds")-j.Secs;
                string file=Path.GetFileName(e.S("log"));
                if (file.EndsWith(".log",StringComparison.Ordinal) && Files.Regular(Files.Inside(cli,file))) j.Log=Files.Inside(cli,file);
            }
            else
            {
                var nearest=saved[cmd].OrderBy(f=>Math.Abs(f.T!.Value-j.A)).FirstOrDefault();
                if (nearest.T is double at && Math.Abs(at-j.A)<5) j.Log=nearest.Path;
                j.B=j.A+secs;
                j.Queued=offset=Math.Min(secs,Queue(j.Log,j.B));
                j.Start=j.A+offset;
                j.Secs=secs-offset;
            }
            j.Activity=data["activity"] as JsonArray ?? [];
            j.NestedWait=Duration(j.Activity.OfType<JsonObject>().Where(s=>s.S("stage")=="recognition").Select(s=>s.N("queue_seconds")));
            if (e["stages"] is JsonObject stages)
                foreach (var (k,v) in stages) j.Stages[k]=Math.Max(0,v.Num()-offset);
            jobs.Add(j);
        }
        return [..jobs.OrderBy(j=>j.A)];
    }

    public static string Reason(AuditJob j)
    {
        if (j.Ok || j.Result=="stopped") return j.Ok ? "" : "stopped";
        string[] lines=j.Log==null ? [] : File.ReadAllLines(j.Log);
        string first=lines.FirstOrDefault(x=>Regex.IsMatch(x,@"^FAIL (?!\d+/\d+ |movie:|prepare:)")) ??
            lines.FirstOrDefault(x=>Regex.IsMatch(x,@"^\w*(?:Error|Exception)\b")) ?? "no reason in its log";
        string text=Regex.Replace(first,@"^FAIL (?:production: )?| time=[\d.]+s$","");
        var error=Regex.Match(text,@"\w*(?:Error|Exception) .+");
        return error.Success && (text.StartsWith("episodes/",StringComparison.Ordinal) || text.StartsWith("films/",StringComparison.Ordinal)) ? error.Value : text;
    }

    public static double Speech(AuditJob? job)
    {
        double said=0,last=0;
        if (job?.Log==null) return 0;
        foreach (string line in File.ReadLines(job.Log))
        {
            var m=Regex.Match(line,@"^[\w-]+ \d+ \d+ ([\d.]+) .");
            if (m.Success) last=Number(m.Groups[1].Value);
            if (line.StartsWith("audition: 0 cached, 1 generated",StringComparison.Ordinal)) said+=last;
        }
        return said;
    }

    /// Skip interrupted or unfinished check groups, retaining the time for each completed step.
    public static List<AuditCheck> Verified(string folder)
    {
        string cli=Files.Inside(folder,"checks","cli");
        if (!Directory.Exists(cli)) return [];
        var checks=new List<AuditCheck>();
        foreach (string path in Directory.EnumerateFiles(cli,"verify-*.json").Where(Files.Regular).Order(StringComparer.Ordinal))
        {
            try
            {
                var r=Files.Load(path).Obj();
                if (r.S("state")=="running" || !r["secs"].IsNumber() || SessionSources.Time(r["started"]) is not double a) continue;
                Dictionary<string,double> steps=[];
                foreach (var x in r.A("steps").OfType<JsonObject>())
                    steps[Regex.Replace(x.S("name"),"^review-","")]=x["secs"]?.Num() ?? 0;
                bool failed=r["failed"] is JsonNode value && value.ToJsonString() is not ("false" or "0" or "[]" or "{}" or "\"\"");
                checks.Add(new(a,r.A("groups").Strings().Contains("release"),failed,r.I("reused"),r.N("secs"),steps));
            }
            catch (Exception e) when (e is JsonException or Failure) {}
        }
        return checks;
    }

    /// Measure synchronous commands backwards from their shell result and omit runs already accounted for.
    public static List<AuditJob> Nested(AuditShell shell,HashSet<string>? logged=null)
    {
        var rows=new List<AuditJob>();
        double end=shell.B;
        var written=new Dictionary<string,List<string>>();
        foreach (Match m in Regex.Matches(shell.Cmd,@"(?:^|[\s;&|(/])(?:corner|gia)\s+(direct|review|release)\b([^;&|\n]*)"))
        {
            string name=m.Groups[1].Value,rest=m.Groups[2].Value;
            if (!written.TryGetValue(name,out var list)) written[name]=list=[];
            if (name=="release")
            {
                bool report=Regex.IsMatch(rest,@"--(?:status|preflight|dry-run|withdraw|detach)\b|--until(?:=|\s+)(?!deliver\b)\w+");
                list.Add(report ? "release status" : "release");
                continue;
            }
            list.Add(name=="direct" ? Regex.Replace(rest,@"^\s*\d+\s*","").Trim().Split((char[]?)null,StringSplitOptions.RemoveEmptyEntries).FirstOrDefault() ?? "" :
                Regex.IsMatch(rest,@"--(?:listen|ask)\b") ? "listen" : "review");
        }
        var lines=Outcome.Matches(shell.Out).Cast<Match>().ToArray();
        var turn=lines.CountBy(m=>m.Groups[2].Value).ToDictionary();
        foreach (var m in lines.Reverse())
        {
            string state=m.Groups[1].Value,cmd=m.Groups[2].Value,rest=m.Groups[4].Value;
            double secs=Number(m.Groups[3].Value),start=end-secs;
            --turn[cmd];
            string kind=cmd is "corner-release" or "gia-release" ? state=="ok" ? "release" : "release status" : cmd;
            if (written.TryGetValue(cmd,out var choices))
            {
                kind=choices[Math.Min(turn[cmd],choices.Count-1)];
                if (kind=="check") kind="aim";
            }
            var id=Regex.Match(rest,@"\brun=([0-9a-f]{32})\b");
            if (!id.Success || logged?.Contains(id.Groups[1].Value)!=true)
                rows.Add(new() { A=start,Start=start,B=end,Secs=secs,Kind=kind,Group=Groups.GetValueOrDefault(kind,"other"),Rest=rest,
                    Ok=state is "ok" or "released",Result=state,Round=shell.Round });
            end=start;
        }
        rows.Reverse();
        return rows;
    }
}
