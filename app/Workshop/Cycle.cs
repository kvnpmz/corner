using System.Diagnostics;
using System.Text.Json.Nodes;

namespace Gia;

/// Rehearse a translated film in its own temporary project and prove a second pass changes nothing.
public static class Cycle
{
    public sealed record Stamp(string Sha,long Modified);

    static void Git(Context copy)
    {
        var env=Environment.GetEnvironmentVariables().Keys.OfType<string>().Where(k=>k.StartsWith("GIT_",StringComparison.Ordinal))
            .ToDictionary(k=>k,_=>(string?)null);
        env["GIT_CONFIG_GLOBAL"]="/dev/null";
        env["GIT_CONFIG_NOSYSTEM"]="1";
        env["GIT_CEILING_DIRECTORIES"]=Path.GetDirectoryName(copy.Root);
        env["GIT_ALLOW_PROTOCOL"]="";
        ProcessTool.Run("git",["init","-q","--template="],copy.Root,env:env).Require("git init");
        Repository.Git(copy,"config","user.name","Rehearsal");
        Repository.Git(copy,"config","user.email","rehearsal@localhost");
        Repository.Git(copy,"add","--",".gitignore","gia.toml");
        Repository.Git(copy,"commit","-qm","Private rehearsal");
    }

    static void Copy(string path,string target,bool replace=false)
    {
        if (!Files.Singular(path)) throw Failure.Refuse("Rehearsal needs a regular file at "+path);
        Directory.CreateDirectory(Path.GetDirectoryName(target)!);
        File.Copy(path,target,replace);
        if (Files.Sha(path)!=Files.Sha(target)) throw Failure.Refuse("Input changed while copying "+path);
    }

    static void Source(string from,Context copy,bool overlay)
    {
        if (!Directory.Exists(from)) throw Failure.Refuse("No film files in "+from);
        foreach (string entry in Directory.EnumerateFileSystemEntries(from))
        {
            string name=Path.GetFileName(entry);
            string path=Files.Inside(from,name);
            if (name=="media" && Directory.Exists(path))
            {
                foreach (string media in RenderCut.Tree(path))
                    Copy(media,Files.Inside(copy.Film,"media",Path.GetRelativePath(path,media)),overlay);
            }
            else if (Path.GetExtension(name) is ".lua" or ".glsl" || name is "brief.md" or "card.md" or "script.md" or "notes.md")
                Copy(path,Files.Inside(copy.Film,name),overlay);
            else if (overlay) throw Failure.Usage("Give a folder with film sources or media only. Unexpected "+name);
        }
    }

    /// Keep the take locks, the chosen recordings and the saved timing. No generated cut or approval enters the copy.
    public static Context Project(Context ctx,string root,int n,string? overlay,bool current)
    {
        if (ctx.Root==root || root!=ctx.PathTo(root) || Directory.EnumerateFileSystemEntries(root).Any())
            throw Failure.Refuse("Choose an empty private rehearsal folder");
        string settings=ctx.PathTo("gia.toml");
        if (!File.Exists(settings)) settings=Files.Inside(ctx.Home,"gia.toml");
        string config=string.Join('\n',Contracts.Text(settings).Split('\n')
            .Where(line=>line.Split('=',2)[0].Trim() is not ("lock_dir" or "cache_dir")));
        Files.Write(Files.Inside(root,"gia.toml"),config,false);
        Files.Write(Files.Inside(root,".gitignore"),".build/\nlibrary/\n**/out/\n**/media/\n",false);
        var copy=new Context(ctx.Home,["--project",root]) { Episode=n };
        Source(ctx.Film,copy,false);
        if (overlay!=null) Source(ctx.PathTo(overlay),copy,true);
        foreach (string name in new[]{"scene.lua","set.lua","sound.lua","checks.lua","voices.lua","script.md","card.md"})
            if (!Files.Singular(Files.Inside(copy.Film,name))) throw Failure.Refuse($"Choose a film written for GIA. Missing {name}");
        foreach (string name in new[]{"approved.json","take-decisions.json","saved-times.json","checks/night/options.json","briefs/draft.md"})
        {
            string from=Files.Inside(ctx.Out,name);
            if (File.Exists(from)) Copy(from,Files.Inside(copy.Out,name));
        }
        string approved=Files.Inside(copy.Out,"approved.json");
        string choices=Files.Inside(copy.Out,"take-decisions.json");
        if (!File.Exists(approved) || !File.Exists(choices)) throw Failure.Refuse("Choose a film with confirmed voice choices");
        if (current && n is >=18 and <26 && File.Exists(Files.Inside(copy.Out,"saved-times.json")))
        {
            var saved=Files.Load(choices).Obj();
            saved["speech_trim"]="current";
            Files.Save(choices,saved);
        }
        foreach (var (key,node) in Files.Load(approved).Obj())
        {
            var lockRow=node.Arr();
            if (lockRow.Count!=3 || !lockRow[1].IsString() || !lockRow[2].IsString()) throw Failure.Refuse("Invalid take "+key);
            string path=lockRow[1].Str();
            string take=Voicebank.Recording(ctx,Data.Object(new { id=key,path,sha256=lockRow[2].Str() }));
            string target=copy.PathTo(path);
            if (!File.Exists(target)) Copy(take,target);
        }
        if (Files.Load(choices).Obj().S("format")=="gia")
        {
            using var lua=new FilmLua(copy.Film,copy.House);
            var readings=Voicebank.Lines(copy,lua.Read("scene").Obj(),lua.Read("voices").Obj(),
                File.ReadAllText(Files.Inside(copy.Film,"script.md")));
            foreach (var choice in readings.Values)
            {
                int pick=choice.Row.I("pick",-1);
                if (pick<0 || pick>=choice.Variants.Length) throw Failure.Refuse("Choose a take for each line");
                var voice=choice.Variants[pick];
                string name=Voicebank.TakePath(voice.S("voice"),voice.S("delivery"),voice.S("tag"));
                if (!File.Exists(copy.PathTo(name)) && File.Exists(ctx.PathTo(name))) Copy(ctx.PathTo(name),copy.PathTo(name));
            }
        }
        Contracts.Provision(copy,n);
        Git(copy);
        return copy;
    }

    public static Stamp[] Output(Context copy)
    {
        return new[]{"candidate.mp4","candidate.sha256","checks/evidence-index.json"}.Select(name=>
        {
            string path=Files.Inside(copy.Out,name);
            if (!Files.Singular(path)) throw Failure.Refuse($"Rehearsal did not make {name}");
            return new Stamp(Files.Sha(path),Files.Modified(path));
        }).ToArray();
    }

    public static void Same(Stamp[] first,Stamp[] last,JsonObject report)
    {
        if (first.Length!=3 || !first.SequenceEqual(last)) throw new Failure("Unchanged movie, sidecar or evidence was rewritten");
        if (report.S("result")!="ok" || report.S("sha")!=first[0].Sha || report.I("passed")<3 ||
            report.I("skipped")!=0 || report.I("total")!=report.I("passed") || report.I("reused")!=report.I("passed")-2)
            throw new Failure("Rehearsal did not reuse every eligible verification check");
    }

    static JsonObject Step(Context copy,int n,Result result,JsonArray steps,string name,params string[] args)
    {
        long start=Stopwatch.GetTimestamp();
        string[] call=[name,n.ToString(),..args];
        for (;;)
        {
            using var output=new StringWriter();
            int status=Program.Dispatch(copy.Home,["--project",copy.Root,..call,"--json"],output);
            var reply=JsonNode.Parse(output.ToString()).Obj();
            if (status==5 && reply.S("result")=="running") continue;
            string label=string.Join(' ',call);
            if (status!=0 || !reply.B("ok"))
            {
                string reason=string.Join(" ",reply.A("errors").Strings().Concat(reply.A("summary").Strings()).Take(4));
                throw new Failure($"Rehearsal stopped at {label}. {reason}",status==0 ? 1 : status);
            }
            double elapsed=Stopwatch.GetElapsedTime(start).TotalSeconds;
            result.Note($"PASS {label} • {elapsed:F2} s");
            steps.Add(Data.Object(new { command=label,seconds=elapsed }));
            return reply;
        }
    }

    /// Check preparation, early and full cuts, reuse of the same candidate and independent verification.
    public static Result Run(Context ctx)
    {
        var args=ctx.Parse("current-sound","with");
        args.Require(2);
        int n=ctx.Select(args[1]);
        Contracts.Between(ctx);
        if (!Directory.Exists(ctx.Film)) throw Failure.Refuse("Choose a film with GIA sources and recorded choices");
        string? overlay=args.Get("with");
        if (overlay!=null && (overlay.Length==0 || !Directory.Exists(ctx.PathTo(overlay))))
            throw Failure.Usage("Choose a folder of film sources in this project");
        string root=ctx.PathTo(".build","cycles",Guid.NewGuid().ToString("N"));
        if (OperatingSystem.IsLinux()) Directory.CreateDirectory(root,UnixFileMode.UserRead|UnixFileMode.UserWrite|UnixFileMode.UserExecute);
        else Directory.CreateDirectory(root);
        Context? copy=null;
        try
        {
            copy=Project(ctx,root,n,overlay,args.Has("current-sound"));
            var result=new Result();
            var steps=new JsonArray();
            Step(copy,n,result,steps,"prepare");
            Step(copy,n,result,steps,"build","workprint");
            Step(copy,n,result,steps,"build","candidate");
            var before=Output(copy);
            Step(copy,n,result,steps,"prepare","--candidate");
            var report=Step(copy,n,result,steps,"verify").O("verify");
            Same(before,Output(copy),report);
            result.Data["steps"]=steps;
            result.Data["sha256"]=before[0].Sha;
            result.Data["reused"]=report.I("reused");
            result.Data["passed"]=report.I("passed");
            result.Note($"PASS unchanged movie, checksum and verification record • {report.I("reused")} reused");
            result.Note(before[0].Sha);
            return result;
        }
        finally
        {
            if (copy==null || Jobs.Last(copy,n)?.S("state")!="running") Directory.Delete(root,true);
        }
    }
}
