using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.BatchStore;
using static Gia.BatchPlans;

namespace Gia;

public sealed partial class BatchHands
{
    public string Outcome(string id) => At(id+".json");

    string Continue(JsonObject mine,BatchStory story)
    {
        bool script=Written(plans.Script(part)),brief=Written(plans.Brief(part));
        string revision=mine.S("revision");
        if (revision=="" && !script && !brief && (mine.A("sessions").Count==1 || !Directory.Exists(store.Context.PathTo("films",number))))
            return "Write a fresh script, save the brief and claim the film as guides/Story.md says. Use gia fork only for a new film.";
        string next=brief ? "Keep the chosen brief." : script ? "Plan from the existing script. Preserve the owner's words." :
            "Finish any draft in progress. Write only what is missing.";
        if (revision!="") next+=" Revise this film using these exact owner notes: "+mine.O("revisions").O(revision).S("text");
        string stage="gate";
        foreach (var step in new[]{"script","workprint","review"})
        {
            try { story.Check(step); }
            catch (Failure) { stage=step; break; }
        }
        return $"""
            Continue from gia status {part} --resume --brief. {next}
            The next unchecked step is {stage}. Inspect the current files first. Keep existing scripts, scenes, takes,
            renders, review evidence and prior decisions. Never fork again or regenerate a current artifact.
            Complete only missing work, required corrections and requested changes. Recheck anything invalidated.
            The checklist below applies to remaining work. Keep every current checkpoint.
            """;
    }

    /// Take the attempt the supervisor scheduled under this ticket, a batch name and an attempt ID.
    public int Primary(string ticket)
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
        var session=mine.A("sessions").Last().Obj();
        var profile=ProductionModels.Saved(batch.O("budget")).Assigned(session);
        string id=session.S("id");
        var runner=new BatchRunner(store);
        if (id!=fields[1] || session["ended"]!=null || mine["finished"]!=null || !runner.Running(name))
            throw new Failure("Stale primary attempt.");
        runner.CheckDirection(batch,part,mine);
        var story=new BatchStory(store,part);
        var marker=store.Load(story.Marker) ?? Data.Object(new {batch=name,reference=batch["reference"]});
        if (marker.S("batch")!=name || marker.S("attempt")==id) throw new Failure("Duplicate or conflicting attempt.");
        marker["attempt"]=id;
        if (mine.S("recurring")!="") marker["recurring"]=mine.S("recurring");
        store.Save(story.Marker,marker);
        string text=$"""
            Make {Title} through checked review. {BatchReference.Rules}
            {BatchReference.Cast}
            Follow guides/MASTER.md, guides/CONTRACT.md and guides/Story.md in this order. Story.md is your page for the whole job.
            Work only on films/{part}/ and the scratch file that page names.
            Read your direction page if supplied: {mine.S("page","use the existing owner files")}
            {BatchRecurring.Direction(mine.S("recurring"))}
            {Continue(mine,story)}
            Use the craft sections of WRITING and FILMMAKING. Do not wait for choices or delegate.
            Use the normal DSL. Run gia batch story {part} script before voices.
            Prepare, check eyes and mouth early, watch and listen to the workprint, then pass gia batch story {part} workprint.
            Prepare the full candidate, watch and hear it end to end, look, finish notes and card, then pass gia batch story {part} review and gia gate.
            Keep earlier cuts. If held, report the exact problem. Stop at review.
            """;
        string output=At(id+".txt"),errors=At(id+".err");
        double remaining=Math.Min(batch.N("deadline"),session.N("until"))-store.Now.ToUnixTimeSeconds();
        if (remaining<=0) throw new Failure("Film deadline reached.");
        int code;
        try
        {
            var info=profile.Start(services,id,text);
            code=services.Logged(info,remaining,output,errors);
        }
        finally { HandBack(); }
        store.Save(Outcome(id),Result(id,code,output,errors,store.Now,profile));
        return code;
    }

    internal JsonObject Recover(string id,int code,ProductionChat profile) =>
        Result(id,code,At(id+".txt"),At(id+".err"),store.Now,profile);

    internal static JsonObject Result(string id,int code,string output,string errors,DateTimeOffset now,ProductionChat profile)
    {
        static string Tail(string path) => Existing(path)==null ? "" : string.Join("\n",File.ReadLines(path).TakeLast(20));
        string stdout=Tail(output),stderr=Tail(errors),tail=stdout+"\n"+stderr;
        // Goose can return zero for a client limit. Avoid treating dialogue, part numbers and local budgets as errors.
        const string limit=@"(?i)\b(usage[_ -]?limit(?:[_ -]?(?:exceeded|reached))?|rate[_ -]?limit(?:ed|ing)?(?:[_ -]?(?:error|exceeded))?|" +
            @"quota[_ -](?:exceeded|exhausted)|exceeded (?:your )?(?:current )?quota|insufficient_quota|out of credits|" +
            @"too many requests|hit your (?:session )?limit|(?:http(?:/\S+)?|status|error|code)[: ]+429|429 too many requests)\b";
        bool quota=code!=124 && (Regex.IsMatch(stderr,limit) || code!=0 && Regex.IsMatch(stdout,limit) ||
            Regex.IsMatch(tail,@"(?im)^\s*(?:429|quota exceeded|usage limit reached|rate limit exceeded)\s*$") ||
            stdout.Split('\n').Any(line=>Regex.IsMatch(line,@"(?i)^\s*(?:(?:api )?error[: ]+|you['’]ve hit your |usage limit (?:reset|reached)|http 429|quota exceeded|rate limit exceeded)\b") && Regex.IsMatch(line,limit)));
        bool unavailable=code!=0 && Regex.IsMatch(stderr,@"(?i)\b(service unavailable|overloaded_error|unknown provider|not logged in|authentication failed|invalid api key|http 503)\b");
        string reset=Regex.Match(tail,@"(?i)(?:reset(?:s)?(?: at)?|retry[- ]after)[: ]+(\d{4}-\d\d-\d\dT[\d:.]+(?:Z|[+-]\d\d:\d\d))").Groups[1].Value;
        if (reset=="" && int.TryParse(Regex.Match(tail,@"(?im)retry[- ]after[: ]+(\d+)\s*(?:seconds?)?\s*$").Groups[1].Value,out int delay))
            reset=Iso(now.AddSeconds(delay));
        var sessionId=Regex.Match(tail,@"(?i)session(?: id)?[: ]+(\d{8}_\d+)\b");
        var result=Data.Object(new {id,code,quota,unavailable,reset,session=sessionId.Groups[1].Value,ended=Iso(now)});
        profile.Stamp(result);
        return result;
    }
}

public sealed partial class BatchRunner
{
    double Clock => store.Now.ToUnixTimeSeconds();

    void CheckDrafts(int n,JsonObject drafts,string reason)
    {
        foreach (var (file,sha) in drafts)
        {
            string path=store.Context.PathTo("films",n.ToString(),file);
            if (Existing(path)==null || Files.Sha(path)!=sha.Str())
                throw new Failure($"Part {n}: {(reason=="planning" ? "owner input " : "")}{file} changed since {reason}.");
        }
    }

    internal void CheckDirection(JsonObject batch,int n,JsonObject mine)
    {
        string name=batch.S("name");
        if (Files.Sha(plans.Home(name,Plan))!=batch.S("plan_sha")) throw new Failure("The checked plan changed.");
        if (PageChanged(name,n,mine)) throw new Failure($"Restore the checked direction page for Part {n}.");
        CheckDrafts(n,mine.O("locked"),"planning");
        var prior=mine.A("sessions").LastOrDefault(s=>s!["ended"]!=null);
        if (prior?["handoff"] is JsonObject drafts) CheckDrafts(n,drafts,"the previous attempt");
    }

    JsonObject Verified(int n,JsonObject mine)
    {
        CheckDrafts(n,mine.O("locked"),"planning");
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
        CheckRecurring(n,mine,movie);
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
            if (batch["revision_round"] is JsonObject round && !round.O("parts").ContainsKey(part) && mine.S("revision")=="")
                continue;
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
        var revision=mine.O("revisions").O(mine.S("revision"));
        double end=Math.Min(batch.N("deadline"),revision.N("until",mine.N("until",batch.N("deadline"))));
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
        var models=ProductionModels.Saved(budget);
        var profile=models.Next(batch,Clock);
        if (profile==null)
        {
            if (batch.N("pause")>=end) Hold("Quota reset outside the deadline.");
            return null;
        }
        try
        {
            CheckDirection(batch,n,mine);
            BatchReference.Current(batch,plans,store.Context.Home);
        }
        catch (Failure e) { Hold(e.Message); return null; }
        string id=pending?.S("id") ?? $"primary-{n}-{Guid.NewGuid():N}";
        // Only an unclaimed reservation can be reassigned. A late worker must load the saved choice under this same lock.
        using (var reservation=store.TryLock($"produce{n}"))
        {
            if (reservation==null) { Busy(name,n,mine); return null; }
            if (pending!=null && Claimed(n,pending)) return null;
            if (Clock>=end || Existing(StopFile(name))!=null) return null;
            mine["until"]??=Math.Min(end,Clock+3600*Math.Min(limits.N("film_hours"),budget.N("hours")));
            if (pending==null)
            {
                pending=Data.Object(new {id,role=mine.S("revision")=="" ? "primary" : "revision",started=Iso(store.Now),
                    until=Math.Min(end,revision.N("until",mine.N("until"))),direction=mine.S("page_sha"),plan=batch.S("plan_sha")});
                if (mine.S("revision")!="") pending["revision"]=mine.S("revision");
                sessions.Add(pending);
                batch["calls"]=batch.I("calls",1)+1;
            }
            else
            {
                _=models.Assigned(pending);
                if (pending.I("redeliveries")>=2) { Hold("Worker could not take its scheduled attempt."); return null; }
                pending["redeliveries"]=pending.I("redeliveries")+1;
            }
            profile.Stamp(pending);
            plans.Save(batch);
        }
        Note(name,$"Part {n}: {profile.Provider} {profile.Model} {id}");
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
        var models=ProductionModels.Saved(batch.O("budget"));
        var profile=models.Assigned(session);
        var hands=new BatchHands(store,n);
        string id=session.S("id");
        var result=store.Load(hands.Outcome(id)) ?? hands.Recover(id,code,profile);
        if (result.S("id")!=id || ProductionChat.Read(result) is ProductionChat actual && actual!=profile)
            throw Failure.Refuse("The worker result does not match its scheduled production attempt.");
        profile.Stamp(session);
        session["ended"]=result.S("ended",Iso(store.Now));
        session["session"]=result.S("session");
        code=result.I("code",code);
        session["code"]=code;
        session["quota"]=result.B("quota");
        session["unavailable"]=result.B("unavailable");
        session["reset"]=result.S("reset");
        bool limited=models.Cooldown(batch,session,limits.N("pause_minutes"));
        if (limited) Note(batch.S("name"),$"Part {n}: {profile.Provider} {profile.Model} {session.S("failure")}. {models.Status(batch,Clock)}");
        try
        {
            var movie=Verified(n,mine);
            session["sha256"]=movie.S("sha256");
            Finish(mine,movie);
            mine["describe"]=true;
            mine.Remove("issue");
            mine.Remove("revision");
        }
        catch (Exception e) when (e is Failure or IOException)
        {
            mine["issue"]=e.Message;
            if (limited)
            {
                try { session["handoff"]=plans.Drafts(n); }
                catch (Exception error) when (error is Failure or IOException) { mine["stopped"]=error.Message; }
                return;
            }
            session["failure"]=code==-1 ? "interrupted" : "incomplete";
            if (code!=-1 && code!=BatchHands.Busy) mine["failures"]=mine.I("failures")+1;
            if (mine.I("failures")>=batch.O("budget").I("tries")) mine["stopped"]=e.Message;
            else mine["wait_until"]=Now+Math.Max(1,limits.N("busy_seconds"));
        }
    }
}
