using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.BatchStore;
using static Gia.BatchPlans;

namespace Gia;

public sealed partial class BatchHands
{
    public string Outcome(string id) => At(id+".json");

    int Primary(string ticket)
    {
        string[] fields=ticket.Split('/');
        if (fields.Length!=2) throw new Failure("Missing scheduled attempt ID.");
        string name=fields[0];
        using var guard=store.TryLock($"produce{part}",inherit:true);
        if (guard==null) return Busy;
        CheckRelease();
        var batch=plans.Load(name) ?? throw new Failure("Missing supervisor.");
        var mine=batch.O("episodes").O(number);
        if (batch.S("contract")!=BatchTen.Contract || !mine.B("primary") || batch.S("state")!="started")
            throw new Failure("No scheduled primary session.");
        BatchReference.Current(batch,plans,store.Context.Home);
        var profile=ProductionChat.Saved(batch.O("budget"));
        var session=mine.A("sessions").Last().Obj();
        string id=session.S("id");
        if (id!=fields[1] || session["ended"]!=null || mine["finished"]!=null || !new BatchRunner(store).Running(name))
            throw new Failure("Stale primary attempt.");
        var story=new BatchStory(store,part);
        var marker=store.Load(story.Marker) ?? Data.Object(new {batch=name,reference=batch["reference"]});
        if (marker.S("batch")!=name || marker.S("attempt")==id) throw new Failure("Duplicate or conflicting attempt.");
        marker["attempt"]=id;
        store.Save(story.Marker,marker);
        string revision=mine.S("revision");
        string next=revision!="" ? "Revise this film using these exact owner notes: "+mine.O("revisions").O(revision).S("text") :
            Written(plans.Brief(part)) ? $"Continue from gia status {part} --resume --brief. Keep the chosen brief." :
            Written(plans.Script(part)) ? "Plan from the existing script. Preserve the owner's words." : "Write a fresh script, then plan the brief.";
        string text=$"""
            Make {Title} through checked review. {BatchReference.Rules}
            {BatchReference.Cast}
            Follow guides/MASTER.md, guides/CONTRACT.md and guides/Story.md in this order. Work only on films/{part}/.
            Read your direction page if supplied: {mine.S("page","use the existing owner files")}
            {next}
            Use the craft sections of WRITING and FILMMAKING. Do not wait for choices or delegate.
            Use gia fork for a new film and the normal DSL. Run gia batch story {part} script before voices.
            Prepare, check eyes and mouth early, watch and listen to the workprint, then pass gia batch story {part} workprint.
            Prepare the full candidate, watch and hear it end to end, look, finish notes and card, then pass gia batch story {part} review and gia gate.
            Keep earlier cuts. If held, report the exact problem. Stop at review.
            """;
        string output=At(id+".txt"),errors=At(id+".err");
        double remaining=session.N("until")-store.Now.ToUnixTimeSeconds();
        if (remaining<=0) throw new Failure("Film deadline reached.");
        int code;
        try
        {
            var info=profile.Start(services,id,text);
            code=services.Logged(info,remaining,output,errors);
        }
        finally { HandBack(); }
        store.Save(Outcome(id),Result(id,code,output,errors,store.Now));
        return code;
    }

    internal static JsonObject Result(string id,int code,string output,string errors,DateTimeOffset now)
    {
        string tail=string.Join("\n",new[]{output,errors}.SelectMany(path=>File.ReadLines(path).TakeLast(12)));
        bool quota=Regex.IsMatch(tail,@"(?i)\b(429|usage limit|rate.limit|quota exceeded|limit reached|out of credits)\b");
        var reset=Regex.Match(tail,@"(?i)(?:reset(?:s)?(?: at)?|retry after)[: ]+(\d{4}-\d\d-\d\dT[\d:.]+(?:Z|[+-]\d\d:\d\d))");
        var sessionId=Regex.Match(tail,@"(?i)session(?: id)?[: ]+(\d{8}_\d+)\b");
        return Data.Object(new {id,code,quota,reset=reset.Groups[1].Value,session=sessionId.Groups[1].Value,ended=Iso(now)});
    }
}

public sealed partial class BatchRunner
{
    double Clock => store.Now.ToUnixTimeSeconds();

    void Locked(int n,JsonObject mine)
    {
        foreach (var (file,sha) in mine.O("locked"))
        {
            string path=store.Context.PathTo("films",n.ToString(),file);
            if (Existing(path)==null || Files.Sha(path)!=sha.Str()) throw new Failure($"Part {n}: owner input {file} changed since planning.");
        }
    }

    JsonObject Verified(int n,JsonObject mine)
    {
        Locked(n,mine);
        var story=new BatchStory(store,n);
        story.Check("review");
        var movie=Ready(n) ?? throw new Failure("Check preparation and the current candidate.");
        string sha=movie.S("sha256");
        if (mine.S("revision") is {Length:>0} key && mine.O("revisions").O(key).O("before").S("sha256")==sha)
            throw new Failure("Revision still points at the previous cut.");
        var gate=services.Reply("gate",n.ToString(),"--sha",sha);
        if (gate.I("exit")!=0 || gate.O("packet").O("candidate").S("sha256")!=sha)
            throw new Failure($"Run gia gate {n} --sha {sha} and resolve its findings.");
        story.Check("review");
        return movie;
    }

    bool Claimed(int n,JsonObject session) =>
        store.Load(new BatchStory(store,n).Marker)?.S("attempt")==session.S("id") ||
        Existing(new BatchHands(store,n).Outcome(session.S("id")))!=null;

    void Reconcile(JsonObject batch)
    {
        foreach (var (part,value) in batch.O("episodes"))
        {
            int n=int.Parse(part);
            var mine=value.Obj();
            if (store.Held("produce"+part)) continue;
            if (mine.A("sessions").LastOrDefault() is JsonObject session && session["ended"]==null && Claimed(n,session))
                SettlePrimary(batch,n,-1);
            if (mine["finished"]==null || BatchFilm.Master(store.Context,n)!=null) continue;
            try
            {
                if (Verified(n,mine).S("sha256")==mine.O("finished").S("sha256")) continue;
            }
            catch (Failure e) { mine["issue"]=e.Message; }
            mine.Remove("finished");
        }
    }

    Job? Launch(JsonObject batch,int n,JsonObject mine)
    {
        string name=batch.S("name");
        var budget=batch.O("budget");
        var sessions=(mine["sessions"]??=new JsonArray()).Arr();
        double end=Math.Min(batch.N("deadline"),mine.N("until",batch.N("deadline")));
        void Hold(string reason) => mine["stopped"]=reason;
        var pending=sessions.LastOrDefault() as JsonObject;
        if (pending?["ended"]!=null) pending=null;
        if (pending!=null && Claimed(n,pending))
        {
            if (!store.Held($"produce{n}")) SettlePrimary(batch,n,-1);
            return null;
        }
        if (Clock>=end || pending==null && (sessions.Count>=budget.I("film_calls") || batch.I("calls",1)>=budget.I("batch_calls")) ||
            mine.I("failures")>=Math.Min(budget.I("tries"),limits.I("tries")))
        {
            Hold("Budget reached. "+mine.S("issue"));
            return null;
        }
        if (batch.N("pause")>Clock)
        {
            if (batch.N("pause")>=end) Hold("Quota reset outside the deadline.");
            return null;
        }
        if (store.Held($"produce{n}")) { Busy(name,n,mine); return null; }
        try
        {
            if (PageChanged(name,n,mine)) throw new Failure($"Restore the checked direction page for Part {n}.");
            Locked(n,mine);
            BatchReference.Current(batch,plans,store.Context.Home);
        }
        catch (Failure e) { Hold(e.Message); return null; }
        mine["until"]??=Math.Min(end,Clock+3600*Math.Min(limits.N("film_hours"),budget.N("hours")));
        string id=pending?.S("id") ?? $"primary-{n}-{Guid.NewGuid():N}";
        if (pending==null)
        {
            sessions.Add(Data.Object(new {id,role=mine.S("revision")=="" ? "primary" : "revision",started=Iso(store.Now),
                until=mine.N("until"),direction=mine.S("page_sha"),plan=batch.S("plan_sha")}));
            batch["calls"]=batch.I("calls",1)+1;
        }
        else
        {
            if (pending.I("redeliveries")>=2) { Hold("Worker could not take its scheduled attempt."); return null; }
            pending["redeliveries"]=pending.I("redeliveries")+1;
        }
        plans.Save(batch);
        Note(name,$"Part {n}: primary session {id}");
        return new("primary",Now,services.Detached(["produce",n.ToString(),"primary",name+"/"+id],plans.Home(name,id+".log")));
    }

    void SettlePrimary(JsonObject batch,int n,int code)
    {
        var mine=batch.O("episodes").O(n.ToString());
        var session=mine.A("sessions").Last().Obj();
        if (session["ended"]!=null || store.Held("produce"+n)) return;
        if (!Claimed(n,session))
        {
            mine["wait_until"]=Now+1;
            return;
        }
        var result=store.Load(new BatchHands(store,n).Outcome(session.S("id"))) ?? [];
        session["ended"]=result.S("ended",Iso(store.Now));
        session["session"]=result.S("session");
        code=result.I("code",code);
        session["code"]=code;
        if (result.B("quota"))
        {
            session["failure"]="quota";
            new BatchTen(store).Pause(batch,result);
            return;
        }
        try
        {
            var movie=Verified(n,mine);
            session["sha256"]=movie.S("sha256");
            Finish(mine,movie);
            mine.Remove("issue");
            mine.Remove("revision");
        }
        catch (Exception e) when (e is Failure or IOException)
        {
            mine["issue"]=e.Message;
            session["failure"]=code==-1 ? "interrupted" : "incomplete";
            if (code!=-1 && code!=BatchHands.Busy) mine["failures"]=mine.I("failures")+1;
            if (mine.I("failures")>=batch.O("budget").I("tries")) mine["stopped"]=e.Message;
            else mine["wait_until"]=Now+Math.Max(1,limits.N("busy_seconds"));
        }
    }
}
