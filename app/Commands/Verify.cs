using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

/// Preview or run standard, film and delivery checks in one resumable job.
public static class Verify
{
    static Result Preview(Context ctx,int n,string[] groups,bool changed,bool full)
    {
        var plan=Verification.Plan(ctx,groups);
        var steps=plan.A("steps").Select(Data.Obj).ToArray();
        var cache=changed ? new VerifyCache(ctx) : null;
        var rules=changed ? VerifyCache.Rules(ctx) : [];
        int total=steps.Count(s=>s["skip"]==null);
        var result=new Result { Episode=n }.Note(changed ? $"verify {n} development plan (no gate)" :
            $"verify {n} plan • {total} checks to run, {steps.Length-total} skipped");
        foreach (string group in groups)
            result.Note(group+" • "+string.Join(", ",steps.Where(step=>step.S("group")==group)
                .Select(step=>step.S("name")+(step["skip"]!=null ? " (skip)" : step["blocked"]!=null ? " (blocked)" : ""))));
        foreach (var step in steps)
        {
            string name=step.S("name");
            if (changed && name is "video-normal" or "video-deep") step["argv"]=Node(step.A("argv").Strings().Where(a=>a!="--force"));
            if (changed)
                step["action"]=step["skip"]!=null ? "skip" : step["blocked"]!=null ? "blocked" :
                    name is "video-normal" or "video-deep" ? "validate native cache" :
                    cache!.Hit(step,cache.Key(step,true)) ? "reuse" : rules.O(name).B("gpu") ? "validate GPU and inputs" : "run";
            step.Remove("prefix");
            step.Remove("movie_review");
            if (step["blocked"]==null) step.Remove("blocked");
        }
        if (changed)
            foreach (string action in new[]{"run","reuse","validate native cache","validate GPU and inputs"})
            {
                var names=steps.Where(s=>s.S("action")==action).Select(s=>s.S("name")).ToArray();
                if (names.Length>0) result.Note(action+" • "+Jobs.Clip(string.Join(", ",names)));
            }
        foreach (string note in plan.A("notes").Strings().Take(2)) result.Note("Note • "+note);
        result.Data["plan"]=steps;
        result.Data["notes"]=plan.A("notes");
        result.Data["groups"]=groups;
        result.Extra["plan"]=total;
        result.Next.Add($"gia verify {n}"+(changed ? " --changed" : full ? " --full" : "")+
            (groups.Length<3 ? " --only "+string.Join(',',groups) : ""));
        return result;
    }

    public static Result Run(Context ctx)
    {
        var args=ctx.Parse("changed full detach dry-run","only wait");
        args.Require(1);
        int n=ctx.Select(args[0]);
        bool changed=args.Has("changed"),full=args.Has("full");
        if (changed && full) throw Failure.Usage("Choose --changed or --full");
        if (full && args.Has("only")) throw Failure.Usage("--full includes all groups, omit --only");
        string[] groups=Verification.ParseGroups(args.Get("only") ?? (changed ? "standard,episode" : null));
        if (changed && groups.Contains("release")) throw Failure.Usage("--changed is development only, release requires fresh checks");
        if (Path.Exists(ReleaseFiles.Master(ctx,n))) throw Failure.Refuse($"Part {n} is released, verify is for review candidates",$"gia release {n} --preflight");
        if (!Directory.Exists(ctx.Film))
        {
            var (_,why,hint)=Contracts.State(ctx,n);
            throw new Failure("Nothing to verify. "+why,4,hint);
        }
        if (changed && Path.Exists(ReleaseFiles.Record(ctx,n,"state.json"))) throw Failure.Refuse("Development reuse is disabled for release inputs");
        if (args.Has("dry-run")) return Preview(ctx,n,groups,changed,full);
        string mode=full ? "full" : (changed ? "changed:" : "")+string.Join('+',groups);
        if (!Jobs.Worker) return Jobs.Run(ctx,n,mode,["verify",n.ToString(),..Jobs.ArgumentsFor("verify",mode)],args);
        return Verification.Run(ctx,groups,full,changed,Resources.Cancel,log:Console.WriteLine);
    }

    public static Result Describe(Context ctx,JsonObject report,bool? verified=null)
    {
        int n=report.I("episode"),passed=report.I("passed"),total=report.I("total"),skipped=report.I("skipped"),reused=report.I("reused");
        var steps=report.A("steps").Select(Data.Obj).ToArray();
        double secs=report.N("secs");
        bool changed=report.B("changed");
        int budget=Math.Max(4,ctx.Settings.Number("limits.output_lines",15)-1);
        var result=new Result {Episode=n,Log=report["log"]?.Str()};
        result.Data["verify"]=report;
        result.Extra["passed"]=passed;
        result.Extra["total"]=total;
        if (changed) result.Extra["development"]=1;
        if (changed || reused>0) result.Extra["reused"]=reused;
        if (report.S("result")=="ok")
        {
            string[] counts=report.A("groups").Strings().Select(g=>
                $"{g} {steps.Count(s=>s.S("group")==g && s.S("status")=="pass")}/{steps.Count(s=>s.S("group")==g)}").ToArray();
            result.Note($"verify {n} ok • {passed} passed, {skipped} skipped in {secs:F1}s ({string.Join(", ",counts)})");
            if (changed)
            {
                string names=string.Join(", ",steps.Where(s=>s.B("reused")).Select(s=>s.S("name")));
                result.Note($"Development only • {reused} reused • "+(names.Length>0 ? Jobs.Clip(names) : "none"));
            }
            else if (reused>0) result.Note($"Reused {reused} verified checks with matching inputs and evidence");
            result.Extra["skipped"]=skipped;
            if (skipped>0) result.Note("Skipped • "+string.Join(", ",steps.Where(s=>s.S("status")=="skip").Take(4)
                .Select(s=>s.S("name")+" ("+s.S("reason")+")")));
            foreach (var warning in steps.SelectMany(s=>s.A("findings").Select(Data.Obj)).Where(f=>f.S("level")=="warn")
                         .Take(Math.Max(0,budget-result.Summary.Count-1)))
                result.Note("WARN "+warning.S("message"));
            return result.Suggest(changed ? $"gia verify {n}"+(File.Exists(ReleaseFiles.Candidate(ctx,n)) ? "" : " --only standard,episode") :
                Verification.Next(ctx,verified));
        }
        result.Code=1;
        result.Token="fail";
        var failed=steps.First(s=>s.S("status")=="fail");
        string where=$"{failed.S("group")}/{failed.S("name")}",reason=failed.S("reason","failed");
        string more=$"gia verify {n}"+(changed ? " --changed --only "+string.Join(',',report.A("groups").Strings()) : "");
        result.Extra["failed"]=where;
        result.Note($"verify {n} FAIL at {where} (step {failed.I("index")}/{total}, {reason}) after {passed} passed in {secs:F1}s");
        var problems=failed.A("findings").Select(Data.Obj).Where(s=>s.S("level")=="fail").ToArray();
        if (problems.Length>0)
        {
            foreach (var problem in problems)
            {
                string message=problem.S("key")+" • "+problem.S("message");
                result.Errors.Add(where+" • "+message);
                if (result.Summary.Count<budget-1) result.Note(message);
                foreach (string fix in problem.A("fixes").Strings().Take(2))
                    if (result.Summary.Count<budget-1) result.Note("Fix • "+fix);
            }
            more=$"gia explain {problems[0].S("key")} --episode {n}";
        }
        else
        {
            result.Errors.Add(where+" • "+reason);
            if (failed.A("argv").Count>0) result.Note("cmd "+Jobs.Clip(Jobs.Join(failed.A("argv").Strings())));
            if (failed.S("at").Length>0) result.Note("at "+failed.S("at"));
            var fixes=failed.A("fixes").Strings().Take(2).Select(f=>"Fix • "+f).ToArray();
            if (fixes.Length==0) fixes=failed.A("notes").Strings().Take(1).Select(f=>"Note • "+f).ToArray();
            int room=budget-result.Summary.Count-fixes.Length-2-(failed["look"]!=null ? 1 : 0);
            foreach (string line in failed.A("excerpt").Strings().Take(Math.Max(0,room))) result.Note("| "+line);
            if (failed["look"]!=null) result.Note("Look • "+failed.S("look"));
            result.Summary.AddRange(fixes);
            if (failed["log"]!=null) result.Note("log "+Path.GetRelativePath(ctx.Root,failed.S("log")));
        }
        return result.Suggest(more);
    }
}
