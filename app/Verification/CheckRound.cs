using System.Text;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.Data;

namespace Gia;

/// Record each result next to its job as soon as the measurement ends.
public sealed class CheckRound
{
    readonly Context ctx;
    readonly JsonObject plan;
    readonly int n,limit,timeout;
    readonly bool changed,certify;
    readonly string file,folder;
    readonly VerifyCache cache;
    readonly CancellationToken cancel;
    readonly Action<string> log;
    readonly double start=Telemetry.Seconds;
    public JsonObject Report { get; }
    public string PathToReport => file;

    public static string ReportName(string? jobLog,bool whole)
    {
        string name=jobLog==null ? $"verify-{DateTime.UtcNow:yyyyMMdd-HHmmss}-{Guid.NewGuid():N}" : Path.GetFileNameWithoutExtension(jobLog);
        if (!name.StartsWith("verify-",StringComparison.Ordinal)) name="verify-"+name+(whole ? "-steps" : "-scene");
        return name+".json";
    }

    public CheckRound(Context ctx,JsonObject plan,bool changed,bool certify,CancellationToken cancel=default,Action<string>? log=null)
    {
        this.ctx=ctx;
        this.plan=plan;
        this.changed=changed;
        this.certify=certify;
        this.cancel=cancel;
        this.log=log ?? (_=>{});
        n=ctx.Episode!.Value;
        limit=Math.Clamp(ctx.Settings.Number("verify.excerpt_lines",8),1,100);
        timeout=Math.Clamp(ctx.Settings.Number("verify.step_timeout_seconds",1800),1,86400);
        var job=Jobs.Worker ? Jobs.Read(Jobs.PathFor(ctx,n)) : null;
        string? jobLog=job?["log"]?.Str();
        string cli=Jobs.Cli(ctx,n,".");
        string scope=plan.A("groups").Strings().Contains("release") ? "steps" : "scene";
        file=Files.Inside(cli,ReportName(jobLog,scope=="steps"));
        folder=Files.Inside(cli,Path.GetFileNameWithoutExtension(file));
        var steps=plan.A("steps").Select(Data.Obj).Select(step=>new {index=step.I("index"),group=step.S("group"),
            name=step.S("name"),kind=step.S("kind"),argv=step.A("argv"),skip=step["skip"],status="pending"}).ToArray();
        Report=Object(new {episode=n,groups=plan["groups"],state="running",result=(string?)null,changed,reused=0,
            started=ReleaseFiles.Stamp(),total=steps.Length,passed=0,skipped=0,notes=plan["notes"],steps,failed=(object?)null,log=jobLog});
        cache=new VerifyCache(ctx);
        Write();
    }

    void Write() => Files.Save(file,Report);
    void Increment(string key) => Report[key]=Report.I(key)+1;

    static JsonObject Identity(JsonObject record) => Object(new {index=record.I("index"),group=record.S("group"),name=record.S("name")});

    public void FailEvidence(string message)
    {
        Increment("total");
        var record=Object(new {index=Report.I("total"),group=Report.A("groups")[^1],name="evidence",status="fail",reason=message});
        Report["failed"]=Identity(record);
        Report.A("steps").Add(record);
        log("FAIL evidence "+message);
    }

    void Diagnose(JsonObject record,string text,string reason)
    {
        record["reason"]=reason;
        var lines=text.ReplaceLineEndings("\n").Split('\n').Where(s=>s.Trim().Length>0 && !s.StartsWith("$ ")).ToArray();
        var issues=lines.Where(s=>Regex.IsMatch(s,@"^(?:FAIL\b|ERROR\b|fatal:|timed out after|cannot start:|near_freeze_ranges |suspect_exposure |unexpected_duplicates |large_changes |\w+(?:Error|Exception|Exit)\b)")).ToArray();
        if (issues.Length==0) issues=lines.Where(s=>!s.StartsWith("PASS ") && !s.StartsWith("verification_seconds ")).TakeLast(limit).ToArray();
        var excerpt=issues.Take(limit).Select(s=>Jobs.Clip(s,200)).ToArray();
        record["excerpt"]=Node(excerpt);
        string? where=null;
        foreach (Match match in Regex.Matches(text,@"([\w./-]+\.(?:lua|cs|py))(?::(?:line )?|[""], line )(\d+)"))
        {
            string name=match.Groups[1].Value;
            if (Path.IsPathRooted(name) && !name.StartsWith(ctx.Root+"/",StringComparison.Ordinal)) continue;
            where=(Path.IsPathRooted(name) ? Path.GetRelativePath(ctx.Root,name) : name)+":"+match.Groups[2].Value;
        }
        record["at"]=where;
        var failures=Repairs.Match((text.Length>131072 ? text[..65536]+"\n"+text[^65536..] : text)+"\n"+reason);
        var relevant=failures.Where(entry=>entry.Key!="traceback").ToArray();
        var keys=(relevant.Length>0 ? relevant : failures).Take(2).Select(f=>f.Key).ToArray();
        var fixes=new List<string>();
        var notes=new List<string>();
        var now=Recovery.Situation(ctx,n);
        foreach (string key in keys)
        {
            var advice=Recovery.Advise(ctx,key,now);
            fixes.AddRange(advice.Fixes);
            if (advice.Stop.Length>0) notes.Add("stop, "+advice.Stop);
            else if (advice.Note.Length>0) notes.Add(advice.Note);
        }
        record["keys"]=Node(keys);
        record["fixes"]=Node(fixes.Distinct().Take(3));
        record["notes"]=Node(notes.Take(1));
        var frames=Regex.Matches(string.Join('\n',issues),@"\bframes? (\d+)(?:\s?(?:-|to)\s?(\d+))?(?:.*?\bworst at (\d+))?")
            .SelectMany(match=>match.Groups.Cast<Group>().Skip(1).Where(g=>g.Success))
            .Select(g=>int.TryParse(g.Value,out int frame) ? frame : -1).Where(f=>f>=0).Distinct().Take(12).Order().ToArray();
        if (frames.Length>0 && !issues.Any(s=>s.Contains($"gia review {n} ") || s.Contains($"gia direct {n} ")))
        {
            string joined=string.Join(',',frames);
            record["look"]=record.A("argv").Strings().Any(s=>s.EndsWith("candidate.mp4")) ?
                $"gia review {n} --frames {joined} --sheet" : $"gia direct {n} rehearse {joined}";
        }
    }

    void Precheck(JsonObject record,Func<JsonObject> preflight)
    {
        try
        {
            var response=preflight();
            Report["sha"]=Node(response["sha"]);
            var checks=response.A("findings").Select(Data.Obj).Where(f=>f.S("level") is "fail" or "warn").ToArray();
            record["findings"]=Node(checks);
            record["status"]=checks.Any(f=>f.S("level")=="fail") ? "fail" : "pass";
        }
        catch (Exception ex) when (ReviewFiles.Missing(ex))
        {
            record["findings"]=Node(new[]{new {key="preflight-error",level="fail",message=ex.Message}});
            record["status"]="fail";
        }
    }

    void RunStep(JsonObject step,JsonObject record,Retained partial,Action<CheckStep> perform)
    {
        string name=step.S("name");
        string? key=cache.Key(step);
        if (changed && cache.Hit(step,key))
        {
            record["reused"]=true;
            record["fingerprint"]=key;
            record["status"]="pass";
            return;
        }
        if (cache.DeclaredStep(name)) cache.Invalidate(step);
        Directory.CreateDirectory(folder);
        string path=Files.Inside(folder,$"{record.I("index"):00}-{name}.log");
        record["log"]=path;
        Write();
        using var deadline=CancellationTokenSource.CreateLinkedTokenSource(cancel);
        deadline.CancelAfter(TimeSpan.FromSeconds(timeout));
        using var scope=Resources.RunId is string id ? Resources.Begin(ctx,id,deadline.Token,Telemetry.Seconds+timeout) : null;
        int code=0;
        bool timedOut=false;
        using (var stream=new FileStream(path,FileMode.Create,FileAccess.Write,FileShare.Read))
        using (var writer=new StreamWriter(stream,new UTF8Encoding(false)) {AutoFlush=true})
        {
            var output=TextWriter.Synchronized(writer);
            output.WriteLine("$ "+Jobs.Join(record.A("argv").Strings()));
            try
            {
                perform(new CheckStep(ctx,step,partial,changed,certify,output.WriteLine,deadline.Token));
                deadline.Token.ThrowIfCancellationRequested();
                if (key!=null) cache.Remember(step,key);
            }
            catch (OperationCanceledException) when (!cancel.IsCancellationRequested && deadline.IsCancellationRequested)
            {
                code=-9;
                timedOut=true;
                output.WriteLine($"timed out after {timeout} s");
            }
            catch (Exception ex) when (ex is not OperationCanceledException)
            {
                code=ex is Failure failure ? failure.Code : 1;
                output.WriteLine("FAIL "+ex.Message);
                if (Environment.GetEnvironmentVariable("GIA_DEBUG")=="1") output.WriteLine(ex);
            }
        }
        record["exit"]=code;
        string text=File.ReadAllText(path);
        string prefix=step.S("prefix");
        string? reason=timedOut ? $"timed out after {timeout} s" : code!=0 ? $"exit {code}" : null;
        if (reason==null && prefix.Length>0)
        {
            var head=Encoding.UTF8.GetBytes(text.AsSpan(0,Math.Min(4096,text.Length)).ToString());
            if (!Encoding.UTF8.GetString(head,0,Math.Min(4096,head.Length)).Contains(prefix,StringComparison.Ordinal))
                reason=$"exit 0 without the PASS line '{prefix.Trim()}' in its first 4 KB";
        }
        if (reason!=null)
        {
            record["status"]="fail";
            if (cache.DeclaredStep(name)) cache.Invalidate(step);
            if (name is "video-normal" or "video-deep")
            {
                string cached=Files.Inside(VideoCheck.Folder(ctx),name=="video-deep" ? "pass-deep.json" : "pass.json");
                if (File.Exists(cached)) File.Delete(cached);
            }
            Diagnose(record,text,reason);
            return;
        }
        var lines=text.ReplaceLineEndings("\n").Split('\n').Skip(1).ToArray();
        var kept=lines.Where(line=>line.StartsWith("REUSE ")).Select(line=>line[6..]).ToList();
        if (text.Contains("retimed=retained")) kept.Add(name+" retiming trials");
        if (kept.Count>0)
        {
            record["retained"]=Node(kept);
            foreach (string item in kept) log("REUSE "+item);
        }
        var warnings=lines.Where(s=>s.StartsWith("WARN ")).Select(s=>s[5..]).ToList();
        if (name=="direction-ready") warnings.AddRange(plan.A("notes").Strings());
        if (name.StartsWith("test_") && lines.All(string.IsNullOrWhiteSpace))
            warnings.Add($"checks.{name} passed without a word, so nothing shows that it tested anything. Return a PASS line from the test.");
        if (warnings.Count>0)
        {
            record["findings"]=Node(warnings.Select(message=>new {key=name,level="warn",message}));
            foreach (string warning in warnings) log("WARN "+warning);
        }
        if (changed && name is "video-normal" or "video-deep" && text.Contains($"PASS films/{n} cached shots="))
            record["reused"]=true;
        if (key!=null) record["fingerprint"]=key;
        record["status"]="pass";
    }

    public void Evaluate(JsonObject? prior,IReadOnlySet<string> reuse,Retained retained,Action<CheckStep> perform,Func<JsonObject> preflight)
    {
        foreach (var (step,record) in plan.A("steps").Select(Data.Obj).Zip(Report.A("steps").Select(Data.Obj)))
        {
            cancel.ThrowIfCancellationRequested();
            if (changed && step.S("name") is "video-normal" or "video-deep")
                record["argv"]=Node(step.A("argv").Strings().Where(a=>a!="--force"));
            string label=$"{step.I("index")}/{Report.I("total")} {step.S("group")} {step.S("name")}";
            if (step["skip"]!=null)
            {
                record["status"]="skip";
                record["reason"]=step.S("skip");
                Increment("skipped");
                log("SKIP "+label+" • "+step.S("skip"));
                Write();
                continue;
            }
            record["status"]="running";
            record["started"]=ReleaseFiles.Stamp();
            Write();
            double begin=Telemetry.Seconds;
            if (step["blocked"] is JsonObject blocked)
            {
                record["status"]="fail";
                record["findings"]=Node(new[]{blocked});
            }
            else if (!Kept.Fresh && prior!=null && reuse.Contains(step.S("name")) && step.S("name") is not ("direction-ready" or "preflight"))
            {
                record["status"]="pass";
                record["reused"]=true;
                record["verified"]=Node(prior["verified"]);
            }
            else
            {
                log("RUN  "+label);
                if (step.S("kind")=="preflight") Precheck(record,preflight);
                else RunStep(step,record,retained,perform);
            }
            double seconds=record.B("reused") ? 0 : Math.Round(Telemetry.Seconds-begin,2);
            record["secs"]=seconds;
            if (record.S("status")=="fail")
            {
                Report["failed"]=Identity(record);
                string message=record.S("reason",string.Join(", ",record.A("findings").Select(f=>f.Obj().S("message"))));
                log($"FAIL {label} • {message} ({seconds:F1}s)"+(record["log"]!=null ? " log="+record["log"] : ""));
                foreach (string line in record.A("excerpt").Strings()) log(line);
                if (record["look"]!=null) log("LOOK "+record.S("look"));
                Write();
                break;
            }
            Increment("passed");
            if (record.B("reused")) { Increment("reused"); log("REUSE "+label); }
            else log($"PASS {label} {seconds:F1}s");
            Write();
        }
    }

    public void Finish()
    {
        Report["result"]=Report["failed"]==null ? "ok" : "fail";
        Report["ended"]=ReleaseFiles.Stamp();
        Report["state"]="done";
        Report["secs"]=Math.Round(Telemetry.Seconds-start,2);
        Write();
        log($"VERIFY {Report.S("result")} passed={Report["passed"]} skipped={Report["skipped"]} total={Report["total"]} reused={Report["reused"]} secs={Report.N("secs"):F1}");
    }
}
