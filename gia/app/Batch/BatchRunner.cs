using System.Diagnostics;
using System.Globalization;
using System.Text.Json.Nodes;
using static Gia.BatchMath;
using static Gia.BatchPlans;
using static Gia.BatchStore;

namespace Gia;

/// Run one independent job per film in the order dictated by the files already on disk.
public sealed partial class BatchRunner(BatchStore store)
{
    public static readonly Dictionary<string,string> Stages=new()
    {
        ["primary"]="writing through review",["write"]="writing the script",["plan"]="writing the brief",["build"]="making the film",["describe"]="noting what the film contains"
    };
    static readonly string[] Priority=["describe","build","plan","write"];
    readonly BatchPlans plans=new(store);
    readonly BatchServices services=new(store);
    readonly BatchRecords records=new(store);
    readonly JsonObject limits=store.Knobs.O("batch");
    static double Now => (DateTime.UtcNow-DateTime.UnixEpoch).TotalSeconds;
    static double Tick => double.TryParse(Environment.GetEnvironmentVariable("SHOWRUNNER_TICK"),NumberStyles.Float,CultureInfo.InvariantCulture,
        out double t) && t>=0 && double.IsFinite(t) ? t : 5;
    public bool Running(string name) => Locks.LearningHeld(plans.Home(name,".running"));
    string StopFile(string name) => plans.Home(name,"stop");

    void Note(string name,string text)
    {
        string path=plans.Home(name,"log.txt");
        var old=Existing(path)==null ? "" : File.ReadAllText(path);
        store.Write(path,old+$"{store.Now:yyyy-MM-dd HH:mm:ss} {text}\n");
    }

    public JsonObject? Ready(int n)
    {
        if (Existing(ReleaseFiles.Master(store.Context,n))==null && Existing(ReleaseFiles.Candidate(store.Context,n))==null)
            return null;
        return Ready(store,n,services.Reply("status",n.ToString()));
    }

    internal static JsonObject? Ready(BatchStore store,int n,JsonObject says)
    {
        string stage=says.S("stage");
        if (says.I("exit")!=0 || !says.B("ok",true) || stage is not ("candidate-ready" or "releasing" or "released")) return null;
        bool master=stage=="released";
        var movie=says.O(master ? "master" : "candidate");
        if (movie[master ? "verified" : "sidecar_ok"]?.GetValueKind()!=System.Text.Json.JsonValueKind.True) return null;
        var media=says["media"] as JsonObject ?? [];
        string path=movie.S("path");
        if (path=="") return null;
        string real=store.Context.PathTo(Path.GetFullPath(path,store.Root));
        string expected=master ? ReleaseFiles.Master(store.Context,n) : ReleaseFiles.Candidate(store.Context,n);
        if (real!=expected || Existing(real)==null) return null;
        if (media.S("path") is {Length:>0} source && Path.GetFullPath(source,store.Root)!=expected) return null;
        string sha=movie.S("sha256");
        if (sha!=Files.Sha(real)) return null;
        return Data.Object(new { movie=path,sha256=sha,seconds=Rounded(media["duration"]?.Num() ?? 0,2) });
    }

    JsonObject? Over(int n)
    {
        string mark=new BatchHands(store,n).Marker;
        bool done=Existing(store.Context.PathTo("masters",$"part{n}.mp4"))!=null ||
            Existing(mark)!=null && File.ReadAllText(mark).Trim()=="finished";
        return done ? Ready(n) : null;
    }

    public static int Tries(JsonObject mine,string step) => mine.A("tries").Select(Data.Obj)
        .Count(t=>t.S("step")==step && !t.B("ok") && !t.B("quick"));

    public string? Stage(int n,JsonObject mine)
    {
        if (mine.S("stopped")!="") return null;
        if (mine.B("primary")) return mine["finished"]==null ? "primary" : null;
        if (mine["finished"]!=null) return mine.B("described") || Tries(mine,"describe")>=limits.I("tries") ? null : "describe";
        if (Written(plans.Brief(n))) return "build";
        return Written(plans.Script(n)) ? "plan" : "write";
    }

    sealed record Job(string Step,double Since,Process Work);

    Job Begin(string name,int n,string step,JsonObject mine)
    {
        string[] args=step=="describe" ? ["describe",n.ToString()] : ["produce",n.ToString(),step];
        if (step is "write" or "plan" && mine.S("page") is {Length:>0} page)
        {
            if (PageChanged(name,n,mine)) throw new Failure($"The direction of Part {n} changed after the plan was checked.");
            args=[..args,page];
        }
        return new(step,Now,services.Detached(args,seconds:(int)(limits.N("film_hours")*3600),splitBatch:name));
    }

    bool PageChanged(string name,int n,JsonObject mine)
    {
        if (mine.S("page") is not { Length:>0 } page) return false;
        return page!=plans.Home(name,$"part{n}.md") || Existing(page)==null || Files.Sha(page)!=mine.S("page_sha");
    }

    void Finish(int n,JsonObject mine,JsonObject movie)
    {
        if (!mine.B("primary") && mine.S("recurring")!="" && BatchFilm.Master(store.Context,n)==null)
        {
            try { CheckRecurring(n,mine,movie); }
            catch (Exception e) when (ReviewFiles.Missing(e)) { mine["stopped"]=e.Message; return; }
        }
        movie["at"]=Iso(store.Now);
        mine["finished"]=movie;
    }

    void CheckRecurring(int n,JsonObject mine,JsonObject movie)
    {
        if (mine.S("recurring")=="") return;
        var seen=BatchRecurring.Review(store.Context,n,movie.S("sha256"),mine.S("recurring"));
        movie["recurring"]=Data.Array(seen);
    }

    void Busy(string name,int n,JsonObject mine)
    {
        mine["wait_until"]=Now+limits.N("busy_seconds");
        Note(name,$"Part {n}: another chat is already busy with it, looking again soon");
    }

    void Settle(JsonObject batch,int n,Job job)
    {
        string name=batch.S("name"),step=job.Step,label=Stages[step];
        int code=job.Work.ExitCode;
        if (step=="primary") { SettlePrimary(batch,n,code); return; }
        double took=Now-job.Since;
        var mine=batch.O("episodes").O(n.ToString());
        if (code==BatchHands.Busy)
        {
            Busy(name,n,mine);
            return;
        }
        var movie=step=="build" ? Ready(n) : null;
        bool ok=step switch
        {
            "write"=>Written(plans.Script(n)),
            "plan"=>services.Reply("prompt","check",n.ToString()).S("state") is "planned" or "production" or "interrupted",
            "build"=>movie!=null,
            _=>records.State(records.Load(n))=="current"
        };
        var entry=Data.Object(new {step,at=Iso(store.Now),minutes=Rounded(took/60,1),ok,code});
        if (ok)
        {
            mine.Remove("wait_until");
            if (movie!=null) Finish(n,mine,movie);
            if (step=="describe") mine["described"]=true;
            Note(name,$"Part {n}: {label} took {took/60:F0} min");
        }
        else if (took<limits.N("quick_seconds") && step!="describe")
        {
            entry["quick"]=true;
            mine["quick_since"]??=Now;
            double waited=(Now-mine.N("quick_since"))/3600;
            if (waited>limits.N("patience_hours"))
                mine["stopped"]=$"{label} kept ending at once for {waited:F0} hours. Is the service signed in and within its limits?";
            else mine["wait_until"]=Now+limits.N("pause_minutes")*60;
            Note(name,$"Part {n}: {label} ended after {took:F0} s without a result, "+
                (mine.ContainsKey("stopped") ? "giving up" : $"trying again in {limits.N("pause_minutes")} min"));
        }
        else
        {
            int failed=Tries(mine,step)+1;
            if (failed>=limits.I("tries") && step!="describe") mine["stopped"]=$"{label} failed {failed} times";
            Note(name,$"Part {n}: {label} failed after {took/60:F0} min"+(mine.ContainsKey("stopped") ? ", giving up on this episode" : ""));
        }
        if (ok || !entry.B("quick")) mine.Remove("quick_since");
        (mine["tries"] ??= new JsonArray()).Arr().Add(entry);
    }

    /// Hold the running lock until every active chat has stopped or written its result.
    public bool Work(string name)
    {
        using var guard=store.TryLock(plans.Home(name,".running"));
        if (guard==null) return false;
        var batch=plans.Load(name) ?? throw new Failure($"There is no batch {name}.");
        bool planning=batch.S("state")=="planning" && batch.S("contract")==BatchTen.Contract && batch.I("supervisors")>0;
        if (!planning && batch.S("state")!="started") throw new Failure($"Run gia batch run {name} first.");
        if (limits.I("films_at_once")<1 || limits.I("tries")<1) throw Failure.Usage("Give positive batch limits.");
        string pid=store.Write(plans.Home(name,"runner.pid"),Environment.ProcessId+"\n");
        Dictionary<int,Job> jobs=[];
        var stopPath=StopFile(name);
        try
        {
            if (planning)
            {
                var ready=new BatchTen(store).Commission(batch,()=>Existing(stopPath)!=null);
                if (ready==null) return true;
                batch=ready;
                batch["state"]="started";
                plans.Save(batch);
            }
            var episodes=batch.O("episodes").ToDictionary(k=>int.Parse(k.Key),k=>k.Value.Obj());
            bool ten=batch.S("contract")==BatchTen.Contract;
            if (ten)
            {
                BatchReference.Current(batch,plans,store.Context.Home);
                if (Files.Sha(plans.Home(name,Plan))!=batch.S("plan_sha")) throw new Failure("The checked plan changed.");
            }
            else foreach (var (n,mine) in episodes)
                if (mine["finished"]==null && Over(n) is JsonObject movie) Finish(n,mine,movie);
            int slots=ten ? Math.Min(batch.O("budget").I("parallel"),new BatchTen(store).Capacity()) : limits.I("films_at_once");
            Note(name,"working on "+BatchFresh.Parts(episodes.Keys));
            string? shown=null;
            var storage=new Storage(store.Context);
            double nextSpaceCheck=0;
            string? hold=null;
            void Sample()
            {
                try
                {
                    long size=BatchOperations.Bytes(store.Context,episodes.Keys.ToArray(),"work");
                    batch["peak_work_bytes"]=Math.Max(batch.N("peak_work_bytes"),size);
                }
                catch (Exception e) when (e is Failure or IOException or UnauthorizedAccessException)
                { batch["sample_error"]=e.Message; }
            }
            while (true)
            {
                string stop=Existing(stopPath)==null ? "" : File.ReadAllText(stopPath).Trim();
                if (hold==null && Telemetry.Seconds>=nextSpaceCheck)
                {
                    nextSpaceCheck=Telemetry.Seconds+10;
                    hold=storage.Hold(storage.Policy("verify_mib",512)*Storage.MiB);
                    if (hold!=null) Note(name,hold);
                    batch["storage_hold"]=hold;
                    if (ten) Sample();
                }
                if (hold!=null && stop=="") stop="storage";
                if (stop=="now")
                {
                    foreach (var (n,job) in jobs)
                    {
                        End(job.Work);
                        job.Work.Dispose();
                        Note(name,$"Part {n}: {Stages[job.Step]} was stopped by hand");
                    }
                    jobs.Clear();
                }
                foreach (var (n,job) in jobs.ToArray())
                    if (job.Work.HasExited)
                    {
                        jobs.Remove(n);
                        using (job.Work) Settle(batch,n,job);
                    }
                var waiting=episodes.Where(k=>!jobs.ContainsKey(k.Key)).Select(k=>(Part:k.Key,Step:Stage(k.Key,k.Value)))
                    .Where(k=>k.Step!=null).OrderBy(k=>Array.IndexOf(Priority,k.Step)).ThenBy(k=>k.Part).ToArray();
                var survivors=ten ? waiting.Where(k=>store.Held("produce"+k.Part)).Select(k=>k.Part).ToHashSet() : [];
                if (stop=="")
                    foreach (var (n,step) in waiting)
                    {
                        var mine=episodes[n];
                        if (jobs.Count+survivors.Count>=slots || survivors.Contains(n) || mine.N("wait_until")>Now) continue;
                        if (ten)
                        {
                            if (Launch(batch,n,mine) is Job next) jobs[n]=next;
                            continue;
                        }
                        if (step!="describe" && store.Held($"produce{n}")) { Busy(name,n,mine); continue; }
                        if (step=="build" && Over(n) is JsonObject movie) { Finish(n,mine,movie); continue; }
                        if (step!="describe" && batch["production"] is JsonObject profiles &&
                            store.Load(plans.Home(name,BatchHands.Attempts)) is JsonObject attempts && attempts.N("pause")>Clock)
                        {
                            mine["stopped"]=ProductionModels.Saved(profiles).Status(attempts,Clock);
                            continue;
                        }
                        jobs[n]=Begin(name,n,step!,mine);
                        Note(name,$"Part {n}: {Stages[step!]} starts");
                    }
                batch["now"]=Data.Object(jobs.ToDictionary(k=>k.Key,k=>new {step=k.Value.Step,since=k.Value.Since}));
                bool finished=waiting.Length==0 && jobs.Count==0;
                batch["state"]=finished ? "finished" : "started";
                if (finished) batch["guides_after"]=plans.Guides();
                if (ten && finished)
                {
                    Sample();
                    batch["finished_at"]=BatchStore.Iso(store.Now);
                    try { batch["operations"]=BatchOperations.Measure(store.Context,batch); }
                    catch (Exception e) when (e is Failure or IOException or UnauthorizedAccessException or System.Text.Json.JsonException)
                    {
                        batch.Remove("operations");
                        Note(name,"Operational measurements unavailable. "+e.Message);
                    }
                }
                string latest=batch.ToJsonString();
                if (latest!=shown)
                {
                    plans.Save(batch);
                    if (ten && !finished) new BatchShelf(store).Refresh(batch);
                    shown=latest;
                }
                if (jobs.Count==0 && (stop!="" || finished))
                {
                    Note(name,finished ? "finished" : hold ?? "stopped by hand");
                    new BatchSummary(store).Build(name,ending:true);
                    return true;
                }
                if (ten && jobs.Count>0) jobs.Values.First().Work.WaitForExit((int)Math.Clamp(Tick*1000,25,2000));
                else Thread.Sleep(TimeSpan.FromSeconds(Tick));
            }
        }
        finally
        {
            foreach (var job in jobs.Values) job.Work.Dispose();
            File.Delete(pid);
        }
    }
}
