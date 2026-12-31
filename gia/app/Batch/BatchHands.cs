using static Gia.BatchPlans;

namespace Gia;

/// Start separate writing, planning and making chats. Keep their logs and restart markers private.
public sealed partial class BatchHands(BatchStore store,int part)
{
    public const int Busy=75;
    readonly BatchServices services=new(store);
    readonly BatchPlans plans=new(store);
    readonly string number=part>0 ? part.ToString() : throw Failure.Usage("Give a positive film number.");
    string Title => $"{store.Name} Part {part}";
    string Home => store.PathAt("hands_off","part"+number);
    public string Marker => At("done");
    string At(string name) => store.PathAt(Home,name);
    string Guide(string name) => Files.Inside(store.Context.Home,"guides",name+".md");
    static double Timeout(string key,int fallback) =>
        double.TryParse(Environment.GetEnvironmentVariable("HANDS_OFF_"+key+"_SECONDS"),out double t) && t>=0 && double.IsFinite(t) ? t : fallback;

    void Note(string line)
    {
        string path=At("log.txt");
        var old=BatchStore.Existing(path)==null ? "" : File.ReadAllText(path);
        store.Write(path,old+$"{store.Now:HH:mm:ss} {line}\n");
    }

    void Stop(string reason)
    {
        Note("STOPPED "+reason);
        store.Write(Marker,"stopped\n");
        throw new Failure(reason);
    }

    void Chat(string label,string file,double seconds,string title,string text)
    {
        if (Written(At(file+".txt")))
        {
            int trial=1;
            while (BatchStore.Existing(At($"{file}.try{trial}.txt"))!=null) trial++;
            foreach (string extension in new[]{".txt",".err"})
                if (BatchStore.Existing(At(file+extension)) is string original)
                    File.Move(original,At($"{file}.try{trial}"+extension));
        }
        Note($"{label} chat starts: {text.Split('\n',2)[0]}");
        var info=ProductionChat.Current(store.Context).Start(services,title,text);
        int code=services.Logged(info,seconds,At(file+".txt"),At(file+".err"));
        Note($"{label} chat ended with code {code}");
    }

    void WriteScript(string direction)
    {
        if (Written(plans.Script(part))) { Note("keeping the script that is there"); return; }
        Chat("writing","1_writing",Timeout("WRITE",1500),"Write "+Title,
            $"Write {Title} on your own, following {Guide("WRITE_ALONE")}.{direction}");
        if (!Written(plans.Script(part))) Stop($"no script at films/{part}/script.md");
    }

    void WriteBrief(string direction)
    {
        if (Written(plans.Brief(part))) { Note("keeping the brief that is there"); return; }
        Chat("planning","2_planning",Timeout("PLAN",1800),"Plan "+Title,
            $"Plan {Title} using {plans.Script(part)}, following {Guide("PLAN_ALONE")}.{direction}");
        if (!Written(plans.Brief(part))) Stop($"no brief at films/{part}/brief.md");
    }

    bool HasMovie()
    {
        var status=services.Reply("status",number);
        store.Write(At("status.txt"),status.ToJsonString()+"\n");
        if (status.I("exit")!=0) throw new Failure("Could not check the current movie for Part "+part);
        if (BatchRunner.Ready(store,part,status)!=null) return true;
        if (status.S("stage") is "candidate-ready" or "releasing" or "released")
            throw new Failure("Check the movie path and SHA for Part "+part+" before resuming.");
        return false;
    }

    static string Answer(ToolOutput reply) =>
        string.Join('\n',reply.Stdout.Split('\n').Where(line=>!line.StartsWith("RESULT",StringComparison.Ordinal))).TrimEnd('\n');

    void Make()
    {
        if (HasMovie()) { Note("keeping the review movie that is there"); return; }
        string kickoff=Answer(services.Run("prompt","produce",number));
        if (!kickoff.StartsWith("Make ",StringComparison.Ordinal)) Stop("gia prompt produce gave no kickoff line");
        Chat("build","3_build",Timeout("BUILD",7200),"Make "+Title,kickoff);
        if (!HasMovie()) Stop("the build chat ended without a finished review movie");
    }

    string Repair(string notes,string? error=null)
    {
        var reply=services.Run("prompt","iterate",number,"--notes","@"+notes,"--json");
        if (error!=null) store.Write(error,reply.Stderr);
        try { return BatchServices.ReadReply(reply,"prompt","iterate").S("prompt"); }
        catch (Failure) { return ""; }
    }

    void LookOver()
    {
        for (int round=1;round<=3;round++)
        {
            var look=services.Run("look",number);
            store.Write(At("look.txt"),look.Stdout);
            store.Write(At("look.err"),look.Stderr);
            string first=look.Stdout.Split('\n',2)[0];
            Note((look.Code is 0 or 1 ? "" : "nobody looked for broken bodies: ")+first);
            if (look.Code!=1) return;
            if (round==3) break;
            int count=Directory.EnumerateFiles(Home,"broken_*.txt").Count()+1;
            string text=Answer(services.Run("look",number,"--repair"));
            string notes=store.Write(At($"broken_{count}.txt"),text.Length==0 ? "" : text+"\n");
            if (!Written(notes)) { Note("there is no list of what to repair"); return; }
            string message=Repair(notes);
            if (!message.StartsWith("Continue ",StringComparison.Ordinal)) { Note("it cannot go back for a repair now"); return; }
            string name="Continue "+Title+(count==1 ? "" : $" repair {count}");
            Chat("repair","4_repair",Timeout("BUILD",7200),name,message);
            if (!HasMovie()) Stop("the repair chat ended without a finished review movie");
        }
        Note("something is still broken after two repairs");
    }

    void HandBack()
    {
        string folder=store.Context.PathTo("films",number);
        if (Directory.Exists(folder)) Files.Own(folder,store.Root);
        foreach (var path in new[]{plans.Script(part),plans.Brief(part)})
            if (BatchStore.Existing(path)!=null) Files.Own(path,store.Root);
    }

    void CheckRelease()
    {
        if (BatchFilm.Master(store.Context,part)!=null || new BatchRecords(store).Load(part)?.O("film").S("state")=="released")
            throw new Failure($"Part {part} has already been released. No batch chat started.");
    }

    public int Produce(string step="all",string? page=null)
    {
        if (step=="primary" && page!=null) return Primary(page);
        if (step is not ("all" or "write" or "plan" or "build")) throw Failure.Usage("unknown step "+step);
        string direction="";
        if (!string.IsNullOrEmpty(page))
        {
            string path=store.PathAt(Path.GetFullPath(page));
            if (!Written(path) || Path.GetFileName(path)!=$"part{part}.md")
                throw new Failure("Use the direction page from the checked batch.");
            direction=$" Its direction is in {path}.";
        }
        using var guard=store.TryLock($"produce{part}",inherit:true);
        if (guard==null) return Busy;
        CheckRelease();
        store.Folder(Home);
        if (BatchStore.Existing(Marker)!=null) File.Delete(Marker);
        Note($"start part {part}, {step}");
        try
        {
            if (step=="write" || step=="all" && !Written(plans.Brief(part))) WriteScript(direction);
            if (step is "plan" or "all")
            {
                if (step=="all") HandBack();
                WriteBrief(direction);
            }
            if (step is "build" or "all")
            {
                if (step=="all") HandBack();
                Make();
                LookOver();
            }
            Note("finished "+step);
            if (step is "build" or "all") store.Write(Marker,"finished\n");
            return 0;
        }
        finally { HandBack(); }
    }

    /// Continue a film from the owner's notes. A revision does not approve a release.
    public int Revise(string notes)
    {
        CheckRelease();
        if (!Directory.Exists(Home)) throw new Failure("no run folder "+Home);
        string path=Files.Inside(store.Context.Home,Path.GetFullPath(notes));
        if (!Written(path)) throw new Failure("no notes at "+path);
        using var guard=store.TryLock($"produce{part}",inherit:true);
        if (guard==null) return Busy;
        if (BatchStore.Existing(Marker)!=null) File.Delete(Marker);
        int round=Directory.EnumerateFiles(Home,"revision_*_kickoff.txt").Count()+1;
        string name="Continue "+Title+(round>1 ? $" round {round}" : "");
        Note($"revision {round} starts with notes {path}");
        string error=At($"revision_{round}.err");
        string kick=store.Write(At($"revision_{round}_kickoff.txt"),Repair(path,error));
        if (!Written(kick)) Stop($"gia prompt iterate gave no kickoff, see revision_{round}.err");
        Note("revision chat starts: "+name);
        var info=ProductionChat.Current(store.Context).Start(services,name,File.ReadAllText(kick));
        int code=services.Logged(info,7200,At($"revision_{round}.txt"),error,File.ReadAllText(error));
        Note($"revision chat ended with code {code}");
        _=HasMovie();
        Note("finished");
        store.Write(Marker,"finished\n");
        HandBack();
        return 0;
    }
}
