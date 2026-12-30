using System.Text.Json.Nodes;

namespace Gia;

public static partial class AuditReport
{
    static long Input(IEnumerable<AuditStep> steps) => steps.Sum(s=>s.Input);
    static long Output(IEnumerable<AuditStep> steps) => steps.Sum(s=>s.Output);
    static long Cached(IEnumerable<AuditStep> steps) => steps.Sum(s=>s.Cached);
    static AuditJob? First(AuditFilm f,string kind) => f.Jobs.FirstOrDefault(j=>j.Kind==kind && j.Round==1);
    static double Ratio(double a,double b) => b==0 ? 0 : a/b;
    static string Prefix(string value,int max) => value[..Math.Min(value.Length,max)];

    /// Share the raw measures between the report, command digest and machine-readable output.
    public static JsonObject Facts(AuditFilm f)
    {
        var r1=f.Rounds[0];
        var copies=f.Copies;
        var drafts=f.Jobs.Where(j=>j.Kind=="workprint").ToList();
        var cast=f.Cast;
        var notes=f.Rounds.Skip(1).SkipLast(f.Released ? 1 : 0).ToList();
        var passed=copies.Where(j=>j.Ok && j.Round==1).ToList();
        var voice=First(f,"voices");
        var own=f.Edits.Concat(f.Inline).ToList();
        var looks=f.Calls.Where(c=>c.Typ=="look").ToList();
        var back=f.Rounds.Skip(1).Where(r=>r.Time.Steps.Count>0).Select(r=>r.Time.Steps[0]).ToList();
        double pause=Audit.Duration(f.Rounds.Zip(f.Rounds.Skip(1),(x,y)=>y.A-x.B));
        static double Use(IEnumerable<AuditJob> jobs) => Audit.Duration(jobs.Select(j=>j.Secs))/60;
        static long Said(IEnumerable<AuditCall> calls) => calls.Sum(c=>c.Step?.Output ?? 0);
        double? Since(string kind) => (First(f,kind)?.A-f.A)/60;
        long inp=Input(f.Steps),outp=Output(f.Steps),cached=Cached(f.Steps),code=Said(own);
        int late=copies.Count(j=>!j.Ok && j.Stages.ContainsKey("movie")),scene=f.Jobs.Count(j=>j.Kind=="check");
        return Data.Object(new
        {
            part=f.N,title=f.Title,goose=Listed(f.Goose.Select(s=>$"`{s}`")),models=Listed(f.Models),
            threads=Listed(f.Threads.Select(t=>$"{t.Backend} `{Prefix(t.Id,13)}`")),kickoff=At(f.A,"MMM d, HH:mm:ss"),
            reply=f.Released ? At(f.B,"MMM d, HH:mm:ss") : "**no release found**",elapsed=(f.B-f.A)/60,waiting=pause/60,
            asleep=Math.Max(0,f.B-f.A-pause-f.Active)/60,rounds=f.Rounds.Count,messages=f.Said,
            active=f.Active/60,thinking=f.Time.Thinking/60,blocked=Audit.Duration(f.Time.Wait.Values)/60,
            first_round=r1.Secs/60,first_steps=r1.Time.Steps.Count,first_input=Input(r1.Time.Steps),first_output=Output(r1.Time.Steps),
            to_draft=Since("workprint"),to_copy=Since("candidate"),voice_secs=voice?.Secs,speech=Audit.Speech(voice),
            voices=Use(f.Jobs.Where(j=>j.Group=="voice")),queued=Audit.Duration(f.Jobs.Select(j=>j.Queued))/60,
            drafts=drafts.Count,draft_min=Use(drafts),drafts_failed=drafts.Count(j=>!j.Ok),drafts_failed_min=Use(drafts.Where(j=>!j.Ok)),
            copies=copies.Count,copy_min=Use(copies),copies_failed=copies.Count(j=>!j.Ok),copies_failed_min=Use(copies.Where(j=>!j.Ok)),
            copies_failed_late=late,late=late==0 ? "" : $", {late} after render",replaced=Math.Max(0,passed.Count-1),
            handover=passed.Count==0 ? (double?)null : (r1.B-passed[0].B)/60,
            alone=Listed(copies.Where(j=>j.Ok && j.Shared[0]==0).Select(j=>Math.Round(j.Secs)).Order()),
            shared=Listed(copies.Where(j=>j.Ok && j.Shared[0]!=0).Select(j=>Math.Round(j.Secs)).Order()),
            build_min=Use(copies.Concat(drafts)),together=Audit.Duration(copies.Concat(drafts).Select(j=>j.Shared[0]))/60,
            building=Audit.Duration(Audit.Builds.Select(g=>f.Time.Ran.GetValueOrDefault(g)))/60,check_min=Audit.Duration(f.Verified.Select(v=>v.Secs))/60,
            previews=f.Jobs.Count(j=>j.Group=="preview"),preview_min=Use(f.Jobs.Where(j=>j.Group=="preview")),
            prechecks=f.Jobs.Count(j=>j.Kind=="prepare"),checks=scene!=0 ? " + "+Count(scene,"check") : "",
            runs=f.Jobs.Count,runs_failed=f.Jobs.Count(j=>!j.Ok),run_min=Use(f.Jobs),notes=notes.Count,
            notes_min=Audit.Duration(notes.Select(r=>r.Secs))/60,release_min=f.Released ? f.Rounds[^1].Secs/60 : 0,
            steps=f.Steps.Count,calls=f.Calls.Count,waits=f.Calls.Count(c=>c.Name=="wait"),step_rate=Ratio(f.Steps.Count,f.Active)*60,
            input=inp,input_m=inp/1e6,input_rate=Ratio(inp/1e6,f.Active)*60,cached,cached_share=Ratio(cached,inp),uncached=inp-cached,
            output=outp,output_k=outp/1e3,reasoning=f.Steps.Sum(s=>s.Reasoning),context=Ratio(inp,f.Steps.Count),
            peak=f.Steps.Select(s=>s.Input).DefaultIfEmpty().Max(),cold=back.Count>0 ? back.Average(s=>s.Input-s.Cached) : (double?)null,
            images=f.Calls.Sum(c=>c.Images),folds=f.Folds.Count,fold_secs=Listed(f.Folds.Select(x=>$"{x.B-x.A:F0}")),
            first_fold=f.Folds.Count==0 ? "none" : f.Folds[0].Round==1 ? $"{(f.Folds[0].B-f.A)/60:F1} min" : "after round one",
            looks=looks.Count,looks_running=looks.Count(c=>c.Found=="running"),carried_looks=f.Calls.Count(c=>c.Also),
            look_input=Input(f.Steps.Where(s=>s.Trigger=="look")),cost=f.Cost,rated=((inp-cached)*8+outp*40)/1e6,
            shots=cast.Shots,named_shots=cast.NamedShots,cues=cast.Actions,named_cues=cast.Named,tuned_cues=cast.Tuned,
            cue_kinds=Listed(cast.Types.OrderByDescending(x=>x.Value).Select(x=>$"{x.Key} {x.Value}")),
            names=Listed(cast.Names.Select(x=>$"{x.Key} {x.Value}")),fixed_cameras=cast.Views.GetValueOrDefault("fixed"),
            moving_cameras=cast.Views.GetValueOrDefault("moving"),own_cameras=cast.Views.GetValueOrDefault("code"),
            actors=cast.Actors,placed_actors=cast.Placed,idle_actors=cast.Idle,lines=cast.Lines,takes=cast.Takes,seconds=f.Seconds,
            code=f.Code.Lines,copied=f.Code.Copied,new_code=f.Code.Lines-f.Code.Copied,engine=Listed(f.Code.Engine.Order(StringComparer.Ordinal)),
            patch_calls=f.Edits.Count,inline_calls=f.Inline.Count,programming_calls=own.Count,programming_output=code,
            programming_share=Ratio(code,outp),programming_first=Said(own.Where(c=>c.Round==1)),programming_min=Audit.Duration(own.Select(c=>c.Think))/60,
            directing_calls=f.Directing.Count,directing_output=Said(f.Directing)
        });
    }
}
