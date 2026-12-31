using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Text.Json;
using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Jobs
{
    [LibraryImport("libc",EntryPoint="kill",SetLastError=true)]
    private static partial int Send(int pid,int signal);
    [LibraryImport("libc",EntryPoint="getpgid",SetLastError=true)]
    private static partial int Group(int pid);

    public static bool Worker { get; private set; }
    internal static string Executable => Path.Combine(Path.GetDirectoryName(typeof(Program).Assembly.Location)!,"Gia");
    public static string Timestamp(double date) => DateTime.UnixEpoch.AddSeconds(date).ToString("yyyy-MM-ddTHH:mm:ssZ");

    static Process Launch(Context ctx,string[] args,string log)
    {
        log=Files.Inside(ctx.Root,log);
        Directory.CreateDirectory(Path.GetDirectoryName(log)!);
        if (File.Exists(log) && !Files.Singular(log)) throw Failure.Refuse("Invalid job log");
        var start=new ProcessStartInfo("/usr/bin/setsid") {UseShellExecute=false,WorkingDirectory=ctx.Root};
        foreach (var arg in new[]{"/bin/sh","-c","exec \"$@\" </dev/null >>\"$0\" 2>&1",log,Executable}.Concat(args))
            start.ArgumentList.Add(arg);
        start.Environment["GIA_ROOT"]=ctx.Home;
        start.Environment["OPENBLAS_NUM_THREADS"]="1";
        start.Environment["OMP_NUM_THREADS"]="1";
        return Process.Start(start) ?? throw Failure.Missing("Could not start a local job");
    }

    /// Start an independent delivery under its own locks and journal.
    public static int Detach(Context ctx,string[] command,string log)
    {
        if (command is not ["release",..] || command.Contains("--detach")) throw Failure.Usage("Use the release command without --detach");
        using var proc=Launch(ctx,["--project",ctx.Root,..command],log);
        return proc.Id;
    }

    static void Write(Context ctx,int n,JsonObject job)
    {
        var path=PathFor(ctx,n);
        Files.Save(path,job);
        Files.Own(path,ctx.Root);
        var record=Record(ctx,n);
        Files.Save(record,job);
        Files.Own(record,ctx.Root);
    }

    static string Answer(string log) => Path.ChangeExtension(log,".answer");

    public static int Work(string[] args)
    {
        try
        {
            if (args.Length!=5 || !int.TryParse(args[1],out int fd) || !int.TryParse(args[3],out int n) || n<=0 ||
                args[4].Length!=32 || !args[4].All(char.IsAsciiHexDigit)) throw Failure.Usage("Invalid job context");
            string run=args[4];
            var ctx=new Context(Program.Home,["--project",args[2]]) { Episode=n };
            bool operate=args[0]=="--job-execute";
            using var held=Locks.Adopt(ctx,n,fd,!operate);
            var job=Read(PathFor(ctx,n)) ?? throw Failure.Refuse("Missing job record");
            string[] command=job.A("command").Strings();
            if (job.S("status")!="running" || run!=job.O("resources").S("id") || job.I("episode")!=n ||
                command.Length<2 || command[0]!=job.S("kind") || command[1]!=n.ToString() ||
                !Matches(job,ctx,command[0],n,job.S("mode"),command)) throw Failure.Refuse("Unexpected job identity");
            string log=Files.Inside(Cli(ctx,n,"."),job.S("log"));
            using var stop=new CancellationTokenSource();
            using var signal=PosixSignalRegistration.Create(PosixSignal.SIGTERM,context=>
            {
                context.Cancel=true;
                stop.Cancel();
            });
            if (operate)
            {
                Worker=true;
                using var scope=Resources.Begin(ctx,run,stop.Token);
                var work=new Context(ctx.Home,["--project",ctx.Root,..command]) { Episode=n };
                return Execute(work,n,run,log);
            }
            return Supervise(ctx,n,args,job,log,stop.Token);
        }
        catch (Exception ex) { Console.Error.WriteLine("FAIL "+ex.Message); return ex is Failure f ? f.Code : 4; }
    }

    static int Execute(Context ctx,int n,string run,string log)
    {
        Result answer;
        try
        {
            Resources.CheckDeadline();
            Contracts.Validate(ctx,n);
            Contracts.Guard(ctx,n);
            if (!Kinds.Contains(ctx.Command)) throw Failure.Refuse("Unknown job");
            answer=Parts.Commands[ctx.Command].Run(ctx);
            Resources.CheckDeadline();
        }
        catch (Exception e)
        {
            answer=Result.From(e);
            Console.Error.WriteLine("FAIL "+e.Message);
            if (Environment.GetEnvironmentVariable("GIA_DEBUG")=="1") Console.Error.WriteLine(e);
        }
        foreach (string line in answer.Summary) Console.WriteLine(line);
        Files.Save(Answer(log),answer);
        return answer.Code;
    }

    /// Terminate only the private session we just launched, after checking its process group.
    static void End(Process child)
    {
        if (child.HasExited) return;
        int pid=child.Id;
        if (pid>1 && Group(pid)==pid)
        {
            Send(-pid,15);
            if (!child.WaitForExit(1500) || Send(-pid,0)==0) Send(-pid,9);
        }
        else if (!child.HasExited) child.Kill(true);
        child.WaitForExit(3000);
    }

    static int Supervise(Context ctx,int n,string[] args,JsonObject job,string log,CancellationToken stop)
    {
        var measure=job.O("resources");
        string run=measure.S("id"),kind=job.S("kind"),mode=job.S("mode");
        var progress=new Progress();
        double start=job.N("requested_mono");
        double? queued=null,admitted=null,work=null;
        bool Stopped() => stop.IsCancellationRequested || Telemetry.Cancelled(ctx,run);
        void Update()
        {
            job["stages"]=progress.Began.DeepClone();
            Write(ctx,n,job);
        }
        void Notify(string? message)
        {
            if (message!=null) queued ??= Telemetry.Seconds;
            job["waiting_for"]=message;
            Console.WriteLine($"[{Timestamp(Telemetry.Now)}] {message ?? "slot acquired"}");
            Update();
        }
        job["pid"]=Environment.ProcessId;
        int code=1;
        Console.WriteLine($"[{Timestamp(measure.N("requested"))}] $ gia {Join(job.A("command").Strings())}");
        try
        {
            Contracts.Validate(ctx,n);
            Contracts.Guard(ctx,n);
            Update();
            using var reserved=Resources.Reserve(ctx,measure["pool"]?.Str(),measure.I("slots"),
                ctx.Settings.Number("limits.queue_timeout_seconds",1800),Stopped,Notify);
            if (Stopped()) throw new OperationCanceledException();
            var storage=new Storage(ctx);
            storage.Admit(measure.S("pool")=="render");
            double nextSpaceCheck=Telemetry.Seconds+5;
            admitted=Telemetry.Seconds;
            measure["admitted"]=Telemetry.Now;
            double then=Telemetry.Now,mono=Telemetry.Seconds;
            using var child=Launch(ctx,["--job-execute",..args.Skip(1)],log);
            work=mono;
            measure["work_started"]=then;
            job["work_started"]=then;
            job["worker"]=child.Id;
            try
            {
                Update();
                while (!child.WaitForExit(100))
                {
                    if (Stopped())
                    {
                        Telemetry.Cancel(ctx,run);
                        End(child);
                        break;
                    }
                    if (Telemetry.Seconds>=nextSpaceCheck)
                    {
                        nextSpaceCheck=Telemetry.Seconds+5;
                        if (storage.Hold() is string reason) throw Failure.Refuse(reason);
                    }
                    if (progress.Update(log,Telemetry.Seconds-start)) Update();
                }
                code=child.ExitCode;
                progress.Update(log,Telemetry.Seconds-start);
            }
            finally { if (!child.HasExited) End(child); }
        }
        catch (Exception e)
        {
            if (!Stopped()) job["error"]=e.Message;
            Console.Error.WriteLine("FAIL "+e.Message);
        }
        bool stopped=Stopped() && code!=0;
        double finished=Telemetry.Now;
        foreach (var (key,value) in Telemetry.Durations(start,admitted,work,Telemetry.Seconds,queued)) measure[key]=value!.DeepClone();
        measure["completed"]=finished;
        measure["activity"]=Telemetry.Collect(ctx,run,true);
        double seconds=Math.Round(measure.N("total_seconds"),2);
        job["status"]="done";
        job["exit_code"]=code;
        job["secs"]=seconds;
        job["ended"]=finished;
        if (stopped) job["stopped"]=true;
        if (code==0 && kind=="build" && Saves.Steps.Contains(mode))
        {
            try { job["milestone"]=Saves.Save(ctx,n,mode); }
            catch (Exception e) { job["save_error"]=e.Message; }
        }
        var line=Object(new {ts=Timestamp(finished),cmd=kind,ep=n,mode,secs=seconds,resources=measure,
            log=Path.GetFileName(log),result=code==0 ? "ok" : stopped ? "stopped" : "fail" });
        if (progress.Began.Count>0) line["stages"]=progress.Began.DeepClone();
        if (job["error"]!=null) line["error"]=job["error"]!.DeepClone();
        try
        {
            string sidecar=Files.Inside(ctx.Out,"candidate.sha256");
            if (Files.Singular(sidecar) && File.ReadLines(sidecar).FirstOrDefault()?.Split(' ')[0] is { Length:64 } sha &&
                sha.All(char.IsAsciiHexDigit)) line["sha"]=sha;
            Telemetry.Append(Events(ctx,n),line);
        }
        catch (Exception e) when (e is Failure or IOException or UnauthorizedAccessException)
        { Console.Error.WriteLine("WARN event record "+e.Message); }
        HandBack(ctx);
        Update();
        return 0;
    }

    static void HandBack(Context ctx)
    {
        foreach (var folder in new[]{ctx.Film,ctx.PathTo("library","vo")})
        {
            if (!Directory.Exists(folder)) continue;
            var options=new EnumerationOptions { RecurseSubdirectories=true,AttributesToSkip=FileAttributes.ReparsePoint };
            foreach (var file in Directory.EnumerateFileSystemEntries(folder,"*",options).Prepend(folder))
            {
                try
                {
                    if (Directory.Exists(file) || Files.Singular(file)) Files.Own(file,ctx.Root);
                }
                catch (Exception ex) when (ex is Failure or IOException or UnauthorizedAccessException) {}
            }
        }
    }
}
