using System.Text.Json;
using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Jobs
{
    static int Wait(Context ctx,Arguments args)
    {
        int seconds=args.Has("detach") ? 0 : args.Integer("wait",ctx.Settings.Number("limits.build_wait_seconds",240));
        int longest=ctx.Settings.Number("limits.max_wait_seconds",280);
        if (seconds<0) throw Failure.Usage("--wait must be zero or positive");
        if (seconds>longest) throw Failure.Usage($"--wait takes at most {longest} seconds. The job goes on by itself, and the same command joins it again");
        return seconds;
    }

    static string Log(Context ctx,int n,JsonObject job) => Files.Inside(Cli(ctx,n,"."),job.S("log"));

    static JsonObject Await(Context ctx,int n,JsonObject first,double deadline,string? until)
    {
        string record=PathFor(ctx,n);
        var said=new HashSet<string>();
        string queued="";
        while (true)
        {
            var job=Read(record);
            if (job==null || job.S("log")!=first.S("log"))
                throw Failure.Refuse("Job record replaced while waiting",$"gia status {n} --brief");
            if (job.S("status")=="done") return job;
            var stages=job.O("stages");
            if (!ctx.Json && !ctx.Quiet)
            {
                if (queued!=job.S("waiting_for"))
                {
                    queued=job.S("waiting_for");
                    Console.Error.WriteLine(queued.Length==0 ? "Slot acquired, starting work" : queued);
                }
                foreach (string stage in Progress.Stages.Where(s=>stages.ContainsKey(s) && said.Add(s)))
                {
                    var seen=job.DeepClone().AsObject();
                    foreach (string later in Progress.Stages.SkipWhile(s=>s!=stage).Skip(1)) seen.O("stages").Remove(later);
                    Console.Error.WriteLine(Progress.Describe(Progress.Look(ctx,seen)));
                }
            }
            if (!Locks.Held(ctx,Locks.FilmKey(n)))
            {
                var final=Read(record);
                if (final!=null && final.S("log")==first.S("log") && final.S("status")=="done") return final;
                throw new Failure("Job was cut off before reporting a result",1,$"gia status {n} --brief");
            }
            double remaining=deadline-Telemetry.Seconds;
            if (until!=null && stages.ContainsKey(until) || remaining<=0) return job;
            Thread.Sleep((int)Math.Clamp(remaining*1000,1,until==null ? 150 : 70));
        }
    }

    static Result Pending(Context ctx,int n,JsonObject job,bool attached,bool detached,string? until,string? reader=null)
    {
        var progress=Progress.Look(ctx,job);
        var again=Resume(job.S("kind"),n,job.S("mode"),job.A("command").Strings());
        bool reached=until!=null && job.O("stages").ContainsKey(until);
        bool ok=detached || reached;
        string log=Log(ctx,n,job);
        var result=new Result {Code=ok ? 0 : 5,Token=ok ? "ok" : "running",Log=log};
        result.Note($"{again[4..]} is running{(attached ? " (attached)" : "")} • {Progress.Describe(progress)}").Note("log "+log);
        if (job.S("kind") is "build" or "prepare") result.Summary.AddRange(Risks(ctx,n,log));
        result.Next.AddRange([reader ?? again,$"gia status {n} --brief"]);
        if (reached && until=="movie" && again.Contains("candidate") && File.Exists(Files.Inside(ctx.Out,"candidate.mp4")))
        {
            result.Next.Insert(0,$"gia review {n} --shot ID --sheet");
            result.Note($"NEXT look at the movie now while the checks go on. {result.Next[0]}. Then {again}");
        }
        else result.Note($"NEXT {result.Next[0]} waits for the rest");
        result.Note($"gia stop {n} ends it, if you already know what has to change");
        result.Data["state"]=result.Extra["state"]="running";
        result.Data["progress"]=progress;
        result.Extra["stage"]=progress.S("stage","start");
        return result;
    }

    public static Result? AwaitAudition(Context ctx,int n,Arguments args,string reader)
    {
        int seconds=Wait(ctx,args);
        var job=Read(PathFor(ctx,n)) ?? Read(Record(ctx,n));
        if (job==null || job.S("cwd")!=ctx.Root || job.I("episode")!=n || job.S("kind")!="build" ||
            job.S("mode").Split(' ')[0]!="voices") return null;
        if (job.S("status")=="running")
        {
            if (!File.Exists(PathFor(ctx,n))) throw new Failure("Audition was cut off",1,$"gia status {n} --brief");
            job=Await(ctx,n,job,Telemetry.Seconds+seconds,null);
            if (job.S("status")!="done") return Pending(ctx,n,job,true,false,null,reader);
        }
        if (job["exit_code"]?.Int()!=0) throw new Failure($"Audition did not finish successfully, see {Log(ctx,n,job)}",1,$"gia build {n} voices");
        return null;
    }

    internal static void Reported(Context ctx,int n,JsonObject job)
    {
        string path=PathFor(ctx,n);
        var fresh=Read(path);
        if (fresh==null || fresh.S("log")!=job.S("log") || fresh.S("status")!="done" || fresh.B("reported")) return;
        fresh["reported"]=true;
        Write(ctx,n,fresh);
    }

    /// Request one job, join an identical job or read the result left uncollected by a previous caller.
    public static Result Run(Context ctx,int n,string mode,string[] command,Arguments args)
    {
        if (Worker || command.Length<2 || command[1]!=n.ToString() || command[0]!=ctx.Command || !Kinds.Contains(ctx.Command))
            throw Failure.Usage("Invalid episode job");
        Contracts.Guard(ctx,n);
        Contracts.Validate(ctx,n);
        int seconds=Wait(ctx,args);
        string? until=args.Get("until");
        if (until!=null && until is not ("drawing" or "movie")) throw Failure.Usage("--until takes drawing or movie");
        string kind=ctx.Command;
        if (args.Has("dry-run"))
        {
            var plan=new Result().Note("dry-run: would run gia "+Join(command)).Note("cwd "+ctx.Root)
                .Note($"Part {n} has not been released");
            plan.Next.Add(command[^1]);
            return plan;
        }
        var measurement=Resources.Request(ctx,kind,mode);
        bool attached;
        string record=PathFor(ctx,n);
        JsonObject job;
        using (Locks.Take(ctx,"submit-"+n,-1))
        {
            var prior=Read(record);
            using var file=Locks.TryLock(ctx,Locks.FilmKey(n),Environment.ProcessId.ToString(),out string holder,inherit:true);
            if (file==null)
            {
                if (prior==null || prior.I("episode")!=n || prior.S("status")=="done" &&
                    prior["pid"]?.ToString()!=holder) throw Failure.Refuse($"Another job or release is running for Part {n}",$"gia status {n}");
                if (!Matches(prior,ctx,kind,n,mode,command))
                    throw Failure.Refuse("Different job, attach to the same command",$"gia status {n} --brief");
                job=prior;
                attached=true;
            }
            else if (prior!=null && prior.S("status")=="done" && !prior.B("reported") && Matches(prior,ctx,kind,n,mode,command))
            {
                job=prior;
                attached=true;
            }
            else
            {
                Contracts.Guard(ctx,n);
                string id=measurement.S("id");
                string log=Cli(ctx,n,$"{kind}-{DateTime.UtcNow:yyyyMMdd-HHmmss}-{id[..8]}.log");
                Directory.CreateDirectory(Path.GetDirectoryName(log)!);
                Files.Write(log,"",false);
                job=Object(new {resources=measurement,identity=Identity(ctx,kind,n,mode,command),episode=n,kind,mode,
                    command,cwd=ctx.Root,log,started=measurement.N("requested"),requested_mono=Telemetry.Seconds,status="running",pid=(int?)null});
                Write(ctx,n,job);
                using var proc=Launch(ctx,["--job-worker",file.DangerousGetHandle().ToString(),ctx.Root,n.ToString(),id],log);
                attached=false;
            }
        }
        if (job.S("status")!="done") job=Await(ctx,n,job,Telemetry.Seconds+seconds,until);
        if (job.S("status")!="done") return Pending(ctx,n,job,attached,seconds==0,until);
        if (!Matches(job,ctx,kind,n,mode,command))
            throw Failure.Refuse("Job identity changed while waiting",$"gia status {n} --brief");
        using (Locks.Take(ctx,"submit-"+n,-1)) Reported(ctx,n,job);
        return Finish(ctx,n,job,attached);
    }

    /// Record the time taken by measurements that can run beside a writer.
    public static Result Beside(Context ctx,int n,string mode,Func<Result> read)
    {
        var measurement=Resources.Request(ctx,"direct",mode);
        double first=Telemetry.Seconds;
        string id=measurement.S("id");
        using var scope=Resources.Begin(ctx,id);
        measurement["admitted"]=Telemetry.Now;
        measurement["work_started"]=Telemetry.Now;
        Result? result=null;
        try { result=read(); }
        catch (Exception e) when (e is Failure || Environment.GetEnvironmentVariable("GIA_DEBUG")==null)
        { result=Result.From(e); }
        finally
        {
            foreach (var (key,value) in Telemetry.Durations(first,first,first,Telemetry.Seconds)) measurement[key]=value!.DeepClone();
            measurement["completed"]=Telemetry.Now;
            measurement["activity"]=Telemetry.Collect(ctx,id,true);
            Telemetry.Append(Events(ctx,n),new {ts=Timestamp(Telemetry.Now),cmd="direct",ep=n,mode,
                secs=Math.Round(measurement.N("total_seconds"),2),resources=measurement,result=result?.Code==0 ? "ok" : "fail"});
        }
        result.Run=id;
        return result;
    }
}
