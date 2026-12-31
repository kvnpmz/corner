using System.Text.Json.Nodes;
using static Gia.BatchPlans;
using static Gia.BatchFresh;

namespace Gia;

/// Show the available numbers and take each batch command through its next decision.
internal sealed class BatchStudio(BatchStore store,List<string> lines,Action flush)
{
    readonly BatchPlans plans=new(store);
    readonly BatchRunner runner=new(store);
    readonly BatchAnswers learning=new(store);
    readonly BatchFresh fresh=new(store);

    public int Execute(Arguments args)
    {
        switch (args[0])
        {
            case "status" when args.Count==1: return Status();
            case "refresh": return Refresh(args);
            case "describe": return Describe(args);
            case "prepare": return Prepare(args);
            case "ten":
                new BatchTen(store).Begin(Name(args[1]),args.Get("request"),lines,flush,args.Has("dry-run"));
                return 0;
            case "revise" when plans.Everything().Any(b=>b.S("contract")==BatchTen.Contract &&
                    Parse(args[1]).Any(part=>b.O("episodes").ContainsKey(part.ToString()))):
                new BatchTen(store).Revise(Parse(args[1]),args[2],args.Has("fresh"));
                lines.Add("Revision request recorded once.");
                return 0;
            case "produce": case "revise":
                if (args.Has("fresh")) throw Failure.Usage("--fresh requires a finished ten-film batch.");
                if (!int.TryParse(args[1],out int n) || n<=0) throw Failure.Usage("Give a positive film number.");
                if (args.Words.ElementAtOrDefault(2)!="primary" && plans.Everything().Any(b=>b.S("contract")==BatchTen.Contract &&
                    b.O("episodes").ContainsKey(n.ToString()))) throw new Failure("Resume this film through its supervisor.");
                var hands=new BatchHands(store,n);
                int code=args[0]=="produce" ? hands.Produce(args.Words.ElementAtOrDefault(2) ?? "all",args.Words.ElementAtOrDefault(3)) :
                    hands.Revise(args[2]);
                if (code==BatchHands.Busy) lines.Add($"Part {n} is already being made");
                return code;
        }
        string name=Name(args[1]);
        switch (args[0])
        {
            case "status": return Show(name);
            case "check": return Check(name);
            case "recover":
                string sha=args.Get("sha") ?? "";
                if (!int.TryParse(args[2],out int attempt) || attempt<1 || sha.Length!=64 || !sha.All(char.IsAsciiHexDigitLower))
                    throw Failure.Usage("Give the attempt number and --sha with the full lowercase SHA-256.");
                var recovered=new BatchTen(store).Recover(name,attempt,sha,args.Get("line"));
                lines.Add($"Accepted {recovered.O("producer").S("submission")} SHA-256 {recovered.S("plan_sha")} for {name}.");
                lines.Add($"NEXT: gia batch run {name}");
                return 0;
            case "run":
                bool already;
                using (store.Lock("prepare")) already=runner.Start(name);
                var standing=runner.Standing(name);
                lines.Add(standing.Word=="running" ? already ? $"Batch {name} was already running." :
                    $"Batch {name} works in the background. It goes on if this chat ends." :
                    standing.Batch.S("producer_hold")!="" ? $"Batch {name} is on hold." : $"Batch {name} has nothing left to do.");
                Show(name);
                return 0;
            case "work":
                if (!runner.Work(name)) { lines.Add("This batch is already running."); return 2; }
                return 0;
            case "watch":
                runner.Watch(name,BatchCommand.Minutes(args,"minutes",9));
                return Show(name);
            case "stop":
                runner.Stop(name,args.Has("now"));
                lines.Add(args.Has("now") ? "Stopping the chats now." : "No new chat will start. Those at work may finish.");
                lines.Add($"To go on later: gia batch run {name}");
                return 0;
            case "drop": return Drop(name);
            case "report":
                lines.Add(new BatchSummary(store).Build(name));
                return 0;
            default: throw Failure.Usage("Unknown batch command.");
        }
    }

    int Status()
    {
        var data=BatchResults.Load(store);
        var saved=new BatchRecords(store).Everything();
        var now=fresh.State(data.Captures);
        lines.Add("Numbers");
        lines.AddRange(learning.Missing(now,fresh.Undescribed(saved),fresh.Coverage(data.Table,saved)).Select(s=>"  "+s));
        lines.Add("Batches");
        lines.AddRange(plans.Everything().TakeLast(5).Select(b=>$"  {b.S("name")}: {runner.Standing(b.S("name")).Word}").DefaultIfEmpty("  none yet"));
        lines.AddRange(["Pages","  "+store.PathAt(BatchPages.Brief),"  "+store.PathAt(BatchPages.Learnings)]);
        return 0;
    }

    int Refresh(Arguments args)
    {
        double wait=BatchCommand.Minutes(args,"wait",0);
        var now=fresh.State(BatchPosts.Captures(store));
        if (now.B("fresh") && !args.Has("collect"))
        {
            lines.AddRange([now.S("text"),"They are new enough. Nothing to do."]);
            return 0;
        }
        if (args.Has("collect"))
        {
            var reply=new BatchServices(store).Collect();
            if (reply.Stdout.Length>0) lines.Add(reply.Stdout.TrimEnd('\n'));
            if (reply.Stderr.Length>0) lines.Add(reply.Stderr.TrimEnd('\n'));
            lines.Add(fresh.State(BatchPosts.Captures(store)).S("text"));
            return reply.Code==0 ? 0 : 1;
        }
        lines.Add(now.S("text"));
        lines.Add(new BatchServices(store).CanCollect ?
            "The background Firefox collector is available. With the owner’s permission run gia batch refresh --collect." :
            $"Only the owner can collect new numbers. Tell them: \"{Request}\"");
        if (wait!=0)
        {
            lines.Add($"Waiting up to {wait:G} minutes for them.");
            flush();
            now=fresh.Wait(wait);
            lines.AddRange([now.S("text"),now.B("fresh") ? "All platforms are new." :
                "Time is up. Go on with what is there. The brief says how old it is."]);
        }
        return now.B("fresh") ? 0 : 5;
    }

    int Describe(Arguments args)
    {
        int[] parts;
        if (args.Has("missing"))
        {
            using var guard=store.Lock("learn");
            var records=new BatchRecords(store);
            records.Refresh();
            parts=fresh.Undescribed(records.Everything());
            if (parts.Length==0) { lines.Add("Every finished film has a description."); return 0; }
        }
        else parts=Parse(string.Join(' ',args.Words.Skip(1)));
        var (done,failed)=new BatchDescribe(store).Several(parts);
        if (done.Length>0) lines.Add($"Described {BatchFresh.Parts(done)}.");
        foreach (var (n,why) in failed) lines.Add($"Part {n}: {why}");
        return failed.Count>0 ? 1 : 0;
    }

    int Prepare(Arguments args)
    {
        int[] parts=Parse(string.Join(' ',args.Words.Skip(1)));
        string name=NameOf(parts);
        JsonObject batch;
        BatchPreparation? info;
        using (store.Lock("prepare")) (batch,info)=plans.Prepare(parts,args.Get("lanes"));
        if (info==null)
        {
            lines.Add($"Batch {name} has a fixed plan already.");
            return Show(name);
        }
        lines.AddRange(learning.Missing(info.Numbers,info.Undescribed,info.Gaps));
        if (fresh.Current(info.Numbers).Count==0 || info.Undescribed.Length!=0)
            lines.Add($"After that, run gia batch prepare {name} again, so the brief knows about it. If it cannot be done, go on.");
        var owner=batch.O("episodes").Where(k=>k.Value.Obj().S("start")!="free").Select(k=>int.Parse(k.Key)).ToArray();
        if (owner.Length!=0) lines.Add($"There is a script or brief for {BatchFresh.Parts(owner)} already. It will be made as it is.");
        string lanes=string.Join(", ",batch.A("lanes").Strings());
        lines.AddRange(["",new string('-',70),info.Text.TrimEnd(),new string('-',70),"",
            $"The lanes of this batch: {(lanes=="" ? "none" : lanes)}.","Kinds of story for \"family\":"]);
        lines.AddRange(store.Words.O("family").O("values").Select(k=>$"  {k.Key}: {k.Value}"));
        lines.Add("Places for \"place\":");
        lines.AddRange(store.Words.O("place").O("values").Select(k=>$"  {k.Key}: {k.Value}"));
        if (batch.O("ideas").Count>0)
        {
            lines.Add("Optional ideas. Put the ID in idea once if used. Direct requests and personal ideas come first.");
            foreach (var (id,value) in batch.O("ideas")) lines.Add($"  {id} {value!.ToJsonString()}");
        }
        lines.AddRange([$"NEXT: fill in {plans.Home(name,Plan)}",$"      then run: gia batch check {name}"]);
        return 0;
    }

    int Check(string name)
    {
        JsonObject batch;
        using (store.Lock("prepare")) batch=plans.Check(name);
        lines.Add($"The plan of batch {name} is fixed. Each episode has a page for its writer and planner:");
        foreach (var (n,mine) in batch.O("episodes"))
            lines.Add($"  Part {n}: "+(mine.Obj().S("page") is {Length:>0} page ? page : "made from the script or brief that is already there"));
        lines.AddRange(["If the owner wants to see the plan first, show it and stop here.",$"NEXT: gia batch run {name}"]);
        return 0;
    }

    int Show(string name)
    {
        var (batch,word)=runner.Standing(name);
        lines.Add($"Batch {name}: {word}");
        if (batch.S("storage_hold")!="") lines.Add(batch.S("storage_hold"));
        if (word=="finished") lines.Add($"gia batch open {name} • gia batch report {name}");
        lines.AddRange(runner.Rows(batch).Select(row=>"  "+row));
        string hint=word switch
        {
            "planning" when batch.S("contract")==BatchTen.Contract=>$"gia batch run {name} resumes the producer within the saved budget",
            "planning"=>$"fill in {plans.Home(name,Plan)}, then gia batch check {name}",
            "planned"=>$"gia batch run {name}. To plan anew with newer numbers: gia batch drop {name}, then prepare again",
            "running"=>$"gia batch watch {name}",
            "interrupted"=>$"gia batch run {name}, which picks up where it stopped",
            "incomplete"=>$"gia batch report {name}. To try the stopped episodes again: gia batch run {name}",
            _=>$"gia batch report {name}"
        };
        lines.Add("NEXT: "+hint);
        return word switch { "running"=>5,"incomplete" or "interrupted"=>1,_=>0 };
    }

    int Drop(string name)
    {
        Dictionary<int,string?> left;
        using (store.Lock("prepare")) left=runner.Drop(name);
        lines.Add($"Batch {name} is given up. Its folder is set aside and finished films stay.");
        foreach (var (kind,phrase) in new[]{
            (0,"Free for a new plan: {0}."),
            (1,"A script or brief is already there: {0}. It stays, and a new batch makes it as it is. Only the owner decides to throw it away."),
            (2,"Production had begun: {0}. The number stays taken until the owner decides what happens to that film.")})
        {
            var those=left.Where(k=>(k.Value switch { "free"=>0,"script" or "brief"=>1,_=>2 })==kind).Select(k=>k.Key).ToArray();
            if (those.Length!=0) lines.Add(string.Format(phrase,BatchFresh.Parts(those)));
        }
        return 0;
    }
}
