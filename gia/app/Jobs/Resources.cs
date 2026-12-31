using System.Text.Json.Nodes;

namespace Gia;

public static class Resources
{
    sealed class End(Action finish) : IDisposable
    {
        Action? leave=finish;
        public void Dispose() => Interlocked.Exchange(ref leave,null)?.Invoke();
    }

    sealed record Execution(Context Context,string Run,CancellationToken Cancel,double Deadline);
    static readonly AsyncLocal<Execution?> Active=new();
    static readonly AsyncLocal<bool> Listening=new();

    public static string? RunId => Active.Value?.Run;
    public static CancellationToken Cancel => Active.Value?.Cancel ?? default;

    public static IDisposable Begin(Context ctx,string run,CancellationToken cancel=default,double deadline=double.PositiveInfinity)
    {
        var old=Active.Value;
        Active.Value=new(ctx,run,cancel,Math.Min(deadline,old?.Deadline ?? double.PositiveInfinity));
        return new End(()=>Active.Value=old);
    }

    public static string? Pool(string kind,string mode) => (kind,mode.Split(' ')[0]) switch
    {
        ("build","voices") => "voice",
        ("build","workprint" or "candidate" or "look") or ("prepare","--candidate") => "render",
        _ => null
    };

    static int Slots(Context ctx,string pool,int requested)
    {
        if (requested is <0 or >64) throw Failure.Usage("Choose between zero and 64 slots");
        int limit=Locks.PoolOwner(ctx).Settings.Number($"limits.{pool}_slots");
        if (limit is <0 or >64) throw Failure.Usage($"Check the studio {pool} slot limit");
        return limit==0 ? requested : requested==0 ? limit : Math.Min(requested,limit);
    }

    public static JsonObject Request(Context ctx,string kind,string mode)
    {
        _=Locks.Folder(ctx);
        string? pool=Pool(kind,mode);
        if (ctx.Episode is int n && BatchStory.Active(ctx,n) &&
            mode.Split(' ')[0] is "preview" or "beat" or "turn" or "fit" or "clip" or "rehearse" or "trial") pool="render";
        return Telemetry.Request(ctx,pool,pool==null ? 0 : Slots(ctx,pool,ctx.Settings.Number($"limits.{pool}_slots")));
    }

    public static IDisposable Reserve(Context ctx,string? pool,int slots,double timeout,Func<bool> stopped,Action<string?> notify)
    {
        if (Listening.Value) throw new Failure("Recognition must be the last reservation");
        if (pool!=null) slots=Slots(ctx,pool,slots);
        if (pool==null || slots==0) return new End(()=>{});
        if (pool is not ("voice" or "render" or "transcribe") || slots is < 1 or > 64)
            throw Failure.Usage("Choose a known job type and between one and 64 slots");
        double deadline=Telemetry.Seconds+timeout;
        string? waiting=null;
        while (!stopped())
        {
            if (Telemetry.Seconds>=deadline) throw new Failure($"{waiting ?? pool} for {timeout:G4} s, queue timeout expired");
            var owners=new List<string>();
            for (int i=0; i<slots; i++)
            {
                var fd=Locks.TryLock(ctx,pool+"-"+i,ctx.Episode?.ToString() ?? "",out string owner,inherit:true);
                if (fd==null)
                {
                    if (owner.Length>0 && owner.All(char.IsAsciiDigit)) owners.Add("Part "+owner);
                    continue;
                }
                try
                {
                    if (stopped()) throw new OperationCanceledException("Stopped while queued");
                    if (Telemetry.Seconds>=deadline) throw new Failure($"{pool} queue timeout expired");
                    if (waiting!=null) notify(null);
                    return fd;
                }
                catch { fd.Dispose(); throw; }
            }
            string message=$"queued for a {pool} slot"+(owners.Count>0 ? " behind "+string.Join(", ",owners) : "");
            if (message!=waiting) notify(waiting=message);
            Thread.Sleep((int)Math.Clamp(1000*(deadline-Telemetry.Seconds),1,250));
        }
        throw new OperationCanceledException("Stopped while queued");
    }

    static bool Stopped(Execution scope) => scope.Cancel.IsCancellationRequested ||
        Telemetry.Cancelled(scope.Context,scope.Run) || Telemetry.Seconds>=scope.Deadline;

    /// Capture the active budget for the native decoder, whose callback may run on a different thread.
    public static Func<bool>? Abort()
    {
        var active=Active.Value;
        return active==null ? null : () => active.Cancel.IsCancellationRequested || Telemetry.Seconds>=active.Deadline;
    }

    public static void CheckDeadline()
    {
        if (Active.Value is { } active && Stopped(active))
            throw new OperationCanceledException("Recognition stopped or verification deadline reached");
    }

    public static T Recognition<T>(string kind,int requests,int misses,Func<T> run)
    {
        var active=Active.Value;
        if (active==null || misses==0 || Listening.Value) return run();
        var ctx=active.Context;
        int slots=Slots(ctx,"transcribe",ctx.Settings.Number("limits.transcribe_slots"));
        double start=Telemetry.Seconds, requested=Telemetry.Now;
        double? queued=null, admitted=null;
        double timeout=Math.Min(ctx.Settings.Number("limits.queue_timeout_seconds",1800),active.Deadline-start);
        bool ok=false;
        void Notify(string? waiting)
        {
            if (waiting!=null) queued ??= Telemetry.Seconds;
            Telemetry.Note(ctx,active.Run,"recognition",new { kind,waiting });
        }
        try
        {
            using var slot=Reserve(ctx,"transcribe",slots,timeout,()=>Stopped(active),Notify);
            CheckDeadline();
            admitted=Telemetry.Seconds;
            Listening.Value=true;
            var result=run();
            CheckDeadline();
            ok=true;
            return result;
        }
        finally
        {
            Listening.Value=false;
            var note=Telemetry.Durations(start,admitted,admitted,Telemetry.Seconds,queued);
            note["kind"]=kind;
            note["requested"]=requested;
            note["slots"]=slots;
            note["ok"]=ok;
            note["requests"]=requests;
            note["misses"]=misses;
            Telemetry.Note(ctx,active.Run,"recognition",note);
        }
    }
}
