using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Text.Json.Nodes;
using static Gia.BatchStore;

namespace Gia;

public sealed partial class BatchRunner
{
    [LibraryImport("libc",EntryPoint="kill")]
    private static partial int Signal(int pid,int signal);

    static void End(Process owned)
    {
        if (owned.HasExited) return;
        if (!OperatingSystem.IsLinux()) { owned.Kill(true); owned.WaitForExit(); return; }
        List<Process> family=[owned];
        HashSet<int> visited=[owned.Id];
        try
        {
            for (int i=0;i<family.Count;++i)
            {
                try
                {
                    var parent=family[i];
                    if (parent.HasExited) continue;
                    foreach (var thread in Directory.EnumerateDirectories($"/proc/{parent.Id}/task"))
                        foreach (string text in BatchMath.Words(File.ReadAllText(Path.Combine(thread,"children"))))
                            if (int.TryParse(text,out int pid) && pid>1 && visited.Add(pid))
                                try { family.Add(Process.GetProcessById(pid)); }
                                catch (ArgumentException) {}
                }
                catch (Exception e) when (e is IOException or UnauthorizedAccessException or InvalidOperationException) {}
            }
            foreach (var process in family.AsEnumerable().Reverse())
                if (!process.HasExited) Signal(process.Id,15);
            if (!owned.WaitForExit(20000)) owned.Kill(true);
            foreach (var process in family.AsEnumerable().Reverse())
                if (!process.HasExited) Signal(process.Id,9);
            owned.WaitForExit();
        }
        finally { foreach (var process in family.Skip(1)) process.Dispose(); }
    }

    /// Start a detached supervisor, or take back the request to stop one already running.
    public bool Start(string name) => Start(name,plans.Load(name) ??
        throw new Failure($"There is no batch {name}. Run gia batch prepare {name} first."));

    internal bool Start(string name,JsonObject batch)
    {
        string stop=StopFile(name);
        if (Running(name)) { if (Existing(stop)!=null) File.Delete(stop); return true; }
        BatchReference.Current(batch,plans,store.Context.Home);
        if (!BatchServices.Available(services.Chat.Program(store.Context)))
            throw new Failure("Films can only be made where goose is available.");
        string state=batch.S("state");
        bool preparing=state=="planning" && batch.S("contract")==BatchTen.Contract;
        if (!preparing && state=="planning") throw new Failure($"The plan of batch {name} has not been checked. Run gia batch check {name} first.");
        var episodes=batch.O("episodes").ToDictionary(k=>int.Parse(k.Key),k=>k.Value.Obj());
        bool ten=batch.S("contract")==BatchTen.Contract;
        if (plans.Everything().Any(b=>b.S("name")!=name && (ten || b.S("contract")==BatchTen.Contract) &&
            (Running(b.S("name")) || b.O("episodes").Any(k=>store.Held("produce"+k.Key)))))
            throw new Failure("Another supervisor has the film slots.");
        if (ten)
        {
            _=ProductionModels.Saved(batch.O("budget"));
            Repository.RequireSharedBaseline(store.Context);
            if (!preparing && Files.Sha(plans.Home(name,BatchPlans.Plan))!=batch.S("plan_sha")) throw new Failure("The checked plan changed.");
            if (!preparing) Reconcile(batch);
            if (state=="finished" && episodes.Values.All(m=>m["finished"]!=null)) { plans.Save(batch); return false; }
            batch["supervisors"]=batch.I("supervisors")+1;
            batch.Remove("producer_hold");
        }
        if (!ten && state=="finished" && !episodes.Values.Any(m=>m.S("stopped")!="")) return false;
        if (!ten && batch["production"]==null)
        {
            var profiles=new JsonObject();
            ProductionModels.Current(store.Context).Freeze(profiles);
            batch["production"]=profiles;
        }
        if (preparing || state=="planned")
        {
            plans.Claim(episodes.Keys.ToArray(),name);
            foreach (var (n,mine) in episodes)
                if (!ten && PageChanged(name,n,mine)) throw new Failure($"The page of Part {n} was changed after the check. Run gia batch check {name} again.");
            var doctor=services.Reply("doctor");
            var wrong=doctor.A("capabilities").Select(Data.Obj).Where(c=>!c.B("ok")).Select(c=>c.S("name")+": "+c.S("detail")).ToArray();
            if (wrong.Length!=0) throw new Failure("GIA is not ready to make films. Ask for a repair first:\n- "+string.Join("\n- ",wrong));
            if (!doctor.B("ok",doctor.I("exit")==0) || doctor.I("exit")!=0)
                throw new Failure("GIA is not ready to make films. Run gia doctor and ask for a repair first.");
            batch["guides"]=plans.Guides();
            batch["began"]??=Iso(store.Now);
        }
        else if (state is not ("started" or "finished")) throw new Failure("Only a checked plan can start.");
        foreach (var mine in episodes.Values)
        {
            if (ten)
            {
                mine.Remove("stopped");
                continue;
            }
            mine["earlier"]=Data.Array(mine.A("earlier").Concat(mine.A("tries")));
            foreach (string key in new[]{"tries","stopped","wait_until","quick_since"}) mine.Remove(key);
        }
        if (!preparing) batch["state"]="started";
        batch.Remove("guides_after");
        if (Existing(stop)!=null) File.Delete(stop);
        plans.Save(batch);
        string log=plans.Home(name,"runner.txt");
        using var process=services.Detached(["work",name],log);
        for (int i=0;i<100;++i)
        {
            if (Running(name)) return false;
            var saved=plans.Load(name);
            if (saved?.S("state")=="finished" || preparing && saved?["producer_hold"]!=null) return false;
            if (process.HasExited) break;
            Thread.Sleep(100);
        }
        throw new Failure($"The batch did not start. See {log}.");
    }

    public void Stop(string name,bool now)
    {
        if (!Running(name)) throw new Failure($"Batch {name} is not running.");
        store.Write(StopFile(name),now ? "now" : "soon");
    }

    public Dictionary<int,string?> Drop(string name)
    {
        var batch=plans.Load(name) ?? throw new Failure($"There is no batch {name}.");
        if (Running(name)) throw new Failure($"Batch {name} is running. Stop it first with: gia batch stop {name} --now");
        var unfinished=batch.O("episodes").Where(k=>k.Value.Obj()["finished"]==null)
            .ToDictionary(k=>int.Parse(k.Key),k=>plans.Begun(int.Parse(k.Key)).Start);
        using var guard=store.Lock("learn");
        foreach (int n in unfinished.Keys)
            if (records.Load(n)?["intended"] is JsonObject plan && plan.S("batch")==name &&
                BatchFilm.Master(store.Context,n)==null && records.Load(n)?.O("film").S("state")!="released") records.Unplan(n);
        batch["state"]="dropped";
        plans.Save(batch);
        string home=plans.Home(name);
        string target=store.PathAt($"{home}.dropped-{store.Now:yyyy-MM-dd-HHmmss}");
        string free=target;
        for (int i=2;Path.Exists(free);i++) free=store.PathAt($"{target}-{i}");
        Directory.Move(home,free);
        return unfinished;
    }

    internal (JsonObject? Review,string Text) Current(int n,JsonObject mine)
    {
        const string unavailable="previously completed, review movie unavailable or unverified";
        try
        {
            var status=services.Reply("status",n.ToString());
            if (status.I("exit")==0 && status.S("stage")=="releasing")
                return (null,$"release in progress, check gia release {n} --status");
            var movie=Ready(store,n,status);
            if (movie==null) return (null,unavailable);
            if (status.S("stage")=="released") return (null,"released, verified master");
            if (movie.S("sha256")!=mine.O("finished").S("sha256"))
                return (null,$"It was changed after this batch finished it. Current SHA-256 `{movie.S("sha256")}` is not for approval.");
            if (mine.B("primary")) new BatchStory(store,n).Check("review");
            CheckRecurring(n,mine,movie);
            return (movie,$"review movie ready, {movie.N("seconds"):F1} s");
        }
        catch (Exception e) when (ReviewFiles.Missing(e)) { return (null,unavailable); }
    }

    public IEnumerable<string> Rows(JsonObject batch)
    {
        if (batch.S("contract")==BatchTen.Contract && batch.S("state")!="finished")
            yield return ProductionModels.Saved(batch.O("budget")).Status(batch,Clock);
        foreach (var row in ReportRows(batch)) yield return row.Text;
    }

    internal IEnumerable<(int Part,string Text,JsonObject? Review)> ReportRows(JsonObject batch)
    {
        bool alive=Running(batch.S("name"));
        foreach (var (n,item) in batch.O("episodes"))
        {
            int part=int.Parse(n);
            var mine=item.Obj();
            JsonObject? review=null;
            string text;
            if (alive && batch.O("now")[n] is JsonObject job)
            {
                text=$"{Stages[job.S("step")]}, {(Now-job.N("since"))/60:F0} min so far";
                if (mine.A("sessions").LastOrDefault() is JsonObject session && session.ContainsKey("model"))
                    text+=$" with {session.S("provider")} {session.S("model")}";
            }
            else if (mine.S("stopped")!="") text="stopped: "+mine.S("stopped");
            else if (mine["finished"] is JsonObject) (review,text)=Current(part,mine);
            else if (mine.N("wait_until")>Now) text=$"waits {(mine.N("wait_until")-Now)/60:F0} min before the next try";
            else text=Stage(part,mine) switch
            {
                "primary"=>"waiting for a film slot","write"=>"not started","plan"=>"script ready, the brief comes next","build"=>"brief ready, waits for its turn",
                _=>"waiting for the description"
            };
            yield return (part,$"Part {n}: {text}",review);
        }
    }

    public (JsonObject Batch,string Word) Standing(string name,bool ending=false)
    {
        var batch=plans.Load(name) ?? throw new Failure($"There is no batch {name}.");
        string word=batch.S("state");
        if (!ending && Running(name)) word="running";
        else if (word=="started") word="interrupted";
        else if (word=="finished" && batch.O("episodes").Any(k=>k.Value.Obj().S("stopped")!="")) word="incomplete";
        return (batch,word);
    }

    public void Watch(string name,double minutes)
    {
        var timer=Stopwatch.StartNew();
        (string Word,string Stages) Steps()
        {
            var (batch,word)=Standing(name);
            return (word,$"{batch.I("calls")}:{batch.N("pause")}:"+string.Join('/',batch.O("episodes").Select(k=>
                $"{k.Key}:{k.Value.Obj()["finished"]!=null}:{k.Value.Obj().S("stopped")!=""}:{batch.O("now").O(k.Key).S("step")}")));
        }
        var first=Steps();
        while (first.Word=="running" && timer.Elapsed.TotalMinutes<minutes && Steps()==first)
            Thread.Sleep(TimeSpan.FromSeconds(Math.Min(Math.Min(Tick,5),Math.Max(.01,minutes*60-timer.Elapsed.TotalSeconds))));
    }
}
