using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.Data;

namespace Gia;

/// Read a film, its live work and its receipts without changing the production.
public static partial class Status
{
    sealed record Snapshot(string Stage,JsonObject Now,string? Sha,bool Matches,JsonObject? Job,JsonObject? Agent)
    {
        public string Moment => $"{Stage} {Job?["state"]} {Job?["waiting_for"]} {Job?["stages"]}";
    }

    static partial void FindAgent(Context ctx,int n,ref JsonObject? result);

    static Snapshot Detect(Context ctx,int n,bool agents)
    {
        var now=Recovery.Situation(ctx,n);
        string? sha=now["candidate"]?.Str() ?? Verification.Movie(ctx);
        string path=ReleaseFiles.Sidecar(ctx,n);
        bool matches=sha!=null && Files.Singular(path) && File.ReadAllText(path).Trim()==$"{sha}  films/{n}/out/candidate.mp4";
        var job=now["job"] as JsonObject;
        JsonObject? agent=null;
        if (agents) FindAgent(ctx,n,ref agent);
        string stage=now.S("state") switch { "production"=>"in-production","free"=>"not-started",var state=>state };
        if (stage=="in-production")
        {
            if (matches && (agent==null || agent.B("waiting")))
                try { Verification.Validate(ctx); stage="candidate-ready"; }
                catch (Exception ex) when (ReviewFiles.Missing(ex)) {}
            if (stage=="in-production" && Recovery.Running(now)) stage="building";
        }
        return new(stage,now,sha,matches,job,agent);
    }

    static JsonObject? LastVerify(Context ctx,int n,JsonObject? job)
    {
        var folder=Jobs.Cli(ctx,n,".");
        if (!Directory.Exists(folder)) return null;
        var file=Directory.EnumerateFiles(folder,"*.json").Where(p=>Regex.IsMatch(Path.GetFileName(p),@"^(verify|build|prepare)-"))
            .Select(p=>new FileInfo(p)).OrderByDescending(f=>f.LastWriteTimeUtc).FirstOrDefault();
        if (file==null || Jobs.Read(file.FullName) is not JsonObject report || report["steps"] is not JsonArray steps) return null;
        bool live=job?.S("state")=="running";
        double at=(file.LastWriteTimeUtc-DateTime.UnixEpoch).TotalSeconds;
        if (live && at<(job?["at"]?.Num() ?? 0)) return null;
        string result=report.S("result");
        string kind=Path.GetFileName(report.S("log",file.Name)).Split('-')[0];
        if (kind is not ("prepare" or "build" or "verify")) kind=file.Name.Split('-')[0];
        var data=Object(new {kind,result=result.Length>0 ? result : live ? "running" : "cut off",
            state=report["state"],development=report.B("changed"),reused=report.I("reused"),passed=report["passed"],
            total=report["total"],age=Jobs.Age(at),report=file.FullName});
        if (report["failed"] is JsonObject failed) data["failed"]=$"{failed.S("group")}/{failed.S("name")}";
        if (steps.OfType<JsonObject>().FirstOrDefault(s=>s.S("status")=="running") is JsonObject current)
            data["progress"]=$"{steps.OfType<JsonObject>().Count(s=>s.S("status") is "pass" or "skip")}/{report.I("total")} {current.S("group")}/{current.S("name")}";
        return data;
    }

    static (string? Waiting,string Hint) Next(Context ctx,int n,Snapshot s,JsonObject? verify)
    {
        var now=s.Now;
        if (Recovery.Running(now))
        {
            var job=now.O("job");
            return (null,job.S("kind")=="release" ? $"wait for the release • {job.S("command")}" :
                $"rerun {job.S("command")} to attach, or gia status {n} --brief");
        }
        if (s.Stage=="released")
        {
            var pending=Contracts.Live(ctx).Where(k=>k!=n).Take(4).Select(k=>$"gia status {k}").ToArray();
            return (null,pending.Length>0 ? "already released • in progress "+string.Join(", ",pending) :
                "already released. Nothing is waiting. The owner names the next part");
        }
        if (Recovery.Trouble(now) is string trouble)
        {
            var choice=Recovery.Advise(ctx,trouble,now,live:true);
            if (choice.Stop.Length>0) return ("owner","stop, "+choice.Stop);
            return (null,$"gia explain {trouble} --episode {n} • {Jobs.Clip(now.S("wiring"),105)}");
        }
        if (s.Stage=="releasing")
        {
            var (command,why)=Recovery.CarryOn(now);
            return command.Length==0 ? ("owner","stop, "+why) : (null,command+" • "+why);
        }
        if (s.Stage=="taken") return ("owner","stop, "+now.S("why"));
        if (now.S("state")!="production") return (null,now.S("next"));
        if (s.Job?.S("state")=="cut off" && s.Stage!="candidate-ready")
            return (null,s.Job.S("command")+" • it was cut off, the same command carries on");
        if (s.Stage=="building") return (null,$"wait for the build • gia status {n}");
        if (verify?.S("kind")=="verify" && verify.S("result")=="fail")
            return (null,$"fix the verify failure • gia verify {n}"+(verify.B("development") ? " --changed" : ""));
        if (verify!=null && verify.B("development") && s.Sha!=null) return (null,$"run fresh candidate checks • gia verify {n}");
        bool? verified=s.Matches && (s.Agent==null || s.Agent.B("waiting")) ? s.Stage=="candidate-ready" : null;
        return Verification.Upcoming(ctx,verified);
    }

    static void Media(Result result,Context ctx,string file)
    {
        try
        {
            var probe=ProcessTool.Run("ffprobe",["-v","error","-select_streams","v:0","-show_entries","stream=nb_frames,duration",
                "-of","json",file],ctx.Root,15);
            if (probe.Code!=0 || JsonNode.Parse(probe.Stdout)?["streams"]?[0] is not JsonObject stream) return;
            int? frames=int.TryParse(stream["nb_frames"]?.ToString(),out int count) ? count : null;
            double? duration=double.TryParse(stream["duration"]?.ToString(),out double seconds) && double.IsFinite(seconds) ? seconds : null;
            if (frames==null && duration==null) return;
            result.Data["media"]=new {path=file,frames,duration};
            result.Note($"Media {Path.GetRelativePath(ctx.Root,file)} • {frames} frames, {duration:F3} s");
        }
        catch (Exception ex) when (ReviewFiles.Missing(ex) || ex is System.ComponentModel.Win32Exception or IndexOutOfRangeException) {}
    }

    static void Movie(Result result,Context ctx,int n,Snapshot s,List<string> head,bool brief)
    {
        string master=ReleaseFiles.Master(ctx,n);
        if (s.Stage=="released" && Files.Regular(master))
        {
            string card=ReleaseFiles.Master(ctx,n,".md"),sha=Files.Sha(master);
            var match=Files.Regular(card) ? Regex.Match(File.ReadAllText(card),@"SHA-256[^0-9a-fA-F]{0,20}([0-9a-fA-F]{64})") : null;
            string? expected=match?.Success==true ? match.Groups[1].Value.ToLowerInvariant() : null;
            string verdict=expected==null ? "unverified" : expected==sha ? "verified" : "MISMATCH";
            if (brief)
            {
                head.Add($"master {sha[..12]} {verdict}");
                result.Data["master"]=new {sha256=sha,verified=expected==sha};
            }
            else
            {
                string checks=ReleaseFiles.Master(ctx,n,".checks.json");
                long bytes=new FileInfo(master).Length;
                result.Data["master"]=new {path=master,bytes,sha256=sha,expected,verified=expected==null ? (bool?)null : expected==sha,source=expected==null ? null : "card"};
                result.Data["checks"]=new {path=checks,present=Files.Regular(checks)};
                result.Note($"Master masters/part{n}.mp4 {bytes} bytes SHA-256 {sha} {verdict}");
                Media(result,ctx,master);
            }
            return;
        }
        if (s.Stage=="releasing")
        {
            if (!brief) result.Note(Recovery.Sentence(s.Now));
            if (Jobs.Read(ReleaseFiles.Record(ctx,n,"state.json"))?["steps"] is JsonObject steps &&
                ReleaseSteps.Order.FirstOrDefault(step=>steps[step]?["status"]?.ToString()!="ok") is string pending)
            {
                head.Add("next step "+pending);
                result.Data["next_step"]=pending;
            }
        }
        else if (!brief && s.Stage is not ("candidate-ready" or "building"))
        {
            if (s.Stage=="in-production")
            {
                result.Data["part"]=new {path=ctx.Film};
                result.Note($"films/{n}/ has {Directory.EnumerateFiles(ctx.Film,"*.lua").Count()} Lua files • "+
                    (s.Sha==null ? "no candidate yet" : "candidate exists, checks or iteration in progress"));
            }
            else result.Note(s.Now.S("why"));
        }
        if (s.Sha==null) { head.Add("no candidate"); return; }
        string state=s.Matches ? "ok" : "missing/mismatch";
        if (brief)
        {
            head.Add($"candidate {s.Sha[..12]} sidecar {state}");
            result.Data["candidate"]=new {sha256=s.Sha,sidecar_ok=s.Matches};
        }
        else
        {
            string candidate=ReleaseFiles.Candidate(ctx,n);
            long bytes=new FileInfo(candidate).Length;
            result.Data["candidate"]=new {path=candidate,bytes,sha256=s.Sha,sidecar_ok=s.Matches};
            result.Note($"Candidate films/{n}/out/candidate.mp4 {bytes} bytes SHA-256 {s.Sha} sidecar {state}");
            if (s.Stage=="candidate-ready") result.Note("Candidate verifies, waiting for SHA approval");
            Media(result,ctx,candidate);
        }
    }

    static Result Render(Context ctx,int n,Snapshot s,bool brief)
    {
        var result=new Result {Episode=n,MaxLines=brief ? 15 : ctx.Settings.Number("limits.status_lines",20)};
        result.Data["stage"]=s.Stage;
        var head=new List<string>{$"Part {n}",s.Stage};
        if (brief) result.Data["brief"]=true;
        else result.Note(string.Join(" • ",head));
        Movie(result,ctx,n,s,head,brief);
        if (brief) result.Note(string.Join(" • ",head));
        var activity=new List<string>();
        var verify=LastVerify(ctx,n,s.Job);
        if (s.Job is JsonObject job && s.Stage!="released")
        {
            result.Data["job"]=job;
            string description=Jobs.Describe(job);
            if (Recovery.Running(s.Now))
            {
                if (job.S("kind")!="release")
                {
                    var seen=Progress.Look(ctx,job);
                    result.Data["progress"]=seen;
                    description+=", "+Progress.Describe(seen);
                }
                if (!brief && job["pid"]!=null) result.Data["processes"]=new[]{new {pid=job["pid"],cmd=job.S("command")}};
                activity.Add(description);
            }
            else if (!brief || job.S("state") is "failed" or "stopped" or "cut off" && job.S("kind")!="verify")
                activity.Add(description+(job.S("log").Length>0 ? ", log "+job.S("log") : ""));
        }
        if (verify!=null)
        {
            result.Data["verify"]=verify;
            if (verify.S("result")!="running")
            {
                string name=verify.S("kind")=="verify" ? "verify" : verify.S("kind")+" checks";
                string summary=name+" "+verify.S("result");
                if (verify.B("development")) summary+=$" (development, {verify.I("reused")} reused)";
                string where=verify.S("failed",verify.S("result")=="cut off" ? verify.S("progress") : "");
                activity.Add(summary+(where.Length>0 ? " at "+where : "")+" "+verify.S("age"));
            }
        }
        if (s.Agent is JsonObject agent)
        {
            string id=agent.S("session");
            activity.Add($"{(brief ? "agent" : "Agent")} {id[..Math.Min(id.Length,8)]} {(agent.B("waiting") ? "waiting" : "working")}, last activity {agent.S("age")}, {agent["calls"]} calls");
            result.Data["agent"]=brief ? new {session=id,waiting=agent["waiting"],age=agent["age"],calls=agent["calls"]} : agent;
            if (!brief)
            {
                activity.Add($"Turns {agent["turns"]}, input {agent["input_M"]}M, compactions {agent["compactions"]}");
                activity.AddRange(agent.A("assistant_lines").Strings().TakeLast(3).Select(line=>"  say • "+Jobs.Clip(line,160)));
                if (agent.S("last_tool_call").Length>0) activity.Add("  last tool • "+Jobs.Clip(agent.S("last_tool_call"),120));
            }
        }
        else if (!brief) activity.Add("Agent none found");
        var (waiting,hint)=Next(ctx,n,s,verify);
        if (waiting!=null) activity.Insert(0,hint.StartsWith("stop, ") ? "Stopped, the owner has to decide" : "Planned stop, waiting for the "+waiting);
        if (brief && activity.Count>0) result.Note(string.Join(" • ",activity));
        else result.Summary.AddRange(activity);
        result.Data["waiting"]=waiting;
        string? contract=s.Stage=="released" ? Contracts.Released(ctx,n) : s.Now["contract"]?.ToString();
        result.Data["contract"]=contract;
        if (!string.IsNullOrEmpty(contract) && result.Summary.Count>0) result.Summary[0]+=" • "+contract;
        result.Data["next_hint"]=hint;
        return result.Suggest(hint);
    }

    public static Result Run(Context ctx)
    {
        var args=ctx.Parse("resume brief","watch");
        args.Require(0,1);
        var live=args.Count==0 ? Contracts.Live(ctx) : [];
        if (live.Length>1 && args.Count==0 && !args.Has("watch") && !args.Has("resume") && !args.Has("brief"))
        {
            var overview=new Result().Note($"{live.Length} films in progress • gia status N --resume for the next step");
            var states=new Dictionary<int,string>();
            foreach (int part in live)
            {
                ctx.Episode=part;
                string state=Detect(ctx,part,false).Stage;
                states[part]=state;
                if (states.Count<=10) overview.Note($"Part {part} • {state}");
            }
            ctx.Episode=null;
            overview.Data["films"]=states;
            return overview.Note("gia batch status • gia batch open latest • gia storage • gia library");
        }
        if (live.Length>1) throw Failure.Usage("Several films in progress, use gia status N for "+string.Join(", ",live));
        int n=args.Count>0 ? ctx.Select(args[0]) : live.Length==1 ? live[0] : Contracts.Delivered(ctx).DefaultIfEmpty(1).Last();
        ctx.Episode=n;
        double seconds=0;
        if (args.Get("watch") is string text && (!double.TryParse(text,out seconds) || !double.IsFinite(seconds) || seconds<0))
            throw Failure.Usage("--watch needs a nonnegative number of seconds");
        bool brief=args.Has("brief"),resume=args.Has("resume");
        var current=Detect(ctx,n,!brief || !resume);
        string moment=current.Moment;
        double deadline=Telemetry.Seconds+seconds;
        while (current.Moment==moment && deadline>Telemetry.Seconds)
        {
            Thread.Sleep(TimeSpan.FromSeconds(Math.Clamp(deadline-Telemetry.Seconds,.1,2)));
            current=Detect(ctx,n,!brief || !resume);
        }
        var result=Render(ctx,n,current,brief || resume);
        if (resume)
        {
            var (lines,data)=ResumeLines(ctx,n,current.Now,current.Sha,brief);
            result.Summary.InsertRange(result.Summary.Count-1,lines);
            result.Data["resume"]=data;
            result.MaxLines=60;
        }
        if (Repository.Present(ctx))
            try
            {
                var refs=Repository.Git(ctx,"for-each-ref","--format=%(refname:short) %(objectname)",$"refs/gia/part{n}/")
                    .Split('\n',StringSplitOptions.RemoveEmptyEntries);
                if (refs.Length>0)
                {
                    result.Data["local_milestones"]=refs;
                    result.Summary.Insert(1,"Local milestones • "+string.Join(", ",refs.Select(s=>s.Split(' ')[0].Split('/')[^1])));
                }
            }
            catch (Exception ex) when (ReviewFiles.Missing(ex)) {}
        return result;
    }
}
