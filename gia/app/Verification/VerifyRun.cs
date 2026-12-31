using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Verification
{
    /// Only a proof already checked at this scope can excuse a step. Preflight and preparation are always live.
    public static HashSet<string> Reusable(JsonObject prior,JsonObject allowed,bool full,bool candidateBuild=false)
    {
        if (Kept.Fresh) return [];
        var names=allowed.A("steps").Select(Data.Obj).Where(step=>step["skip"]==null && step["blocked"]==null)
            .Select(step=>step.S("name")).ToHashSet(StringComparer.Ordinal);
        names.IntersectWith(prior.A("passed").Strings());
        names.Remove("preflight");
        names.ExceptWith(CheckCatalog.Rules.Where(r=>!r.Reusable).Select(r=>r.Name));
        if (candidateBuild && full) names.Add("candidate-sidecar");
        return names;
    }

    static JsonObject Store(Context ctx,JsonObject report,bool whole,JsonObject initial,string signature,string? movieBefore,
        JsonObject? prior,bool validated,JsonObject scene)
    {
        int n=ctx.Episode!.Value;
        if (!JsonNode.DeepEquals(initial,Sources(ctx))) throw Failure.Refuse($"Inputs changed during verification, run gia build {n} prep");
        var movie=whole ? Movie(ctx) : null;
        if (whole && (movie==null || movie!=report.S("sha") || movie!=movieBefore))
            throw Failure.Refuse("Candidate changed during verification");
        var plan=Plan(ctx,whole ? Groups : Before);
        Require(signature==VerificationInputs(ctx,plan),"inputs","changed during verification");
        var evidence=Evidence(ctx,movie);
        if (prior!=null && report.I("reused")>0)
            foreach (var (name,digest) in prior.O("evidence"))
                Require(JsonNode.DeepEquals(digest,evidence[name]),name,"verified evidence changed while reusing checks");
        var passed=report.A("steps").Select(Data.Obj).Where(s=>s.S("status")=="pass").Select(s=>s.S("name")).ToArray();
        var needed=plan.A("steps").Select(Data.Obj).Where(s=>s["skip"]==null).Select(s=>s.S("name")).ToArray();
        Require(needed.All(passed.Contains) && Standard.All(passed.Contains),"verification","a required check never passed");
        var warnings=Concerns(report,prior);
        var index=Object(new {episode=n,sha256=movie,sources=initial,verified=ReleaseFiles.Stamp(),verification_inputs=signature,
            passed,evidence,warnings});
        if (!validated) Files.Save(Receipt(ctx,whole),SceneReuse.Seal(index,scene));
        var current=Proof(ctx,whole);
        if (whole && !validated)
        {
            var before=Plan(ctx,Before);
            var early=before.A("steps").Select(Data.Obj).Where(s=>s["skip"]==null).Select(s=>s.S("name")).Where(passed.Contains).ToArray();
            var runtime=Runtime(ctx);
            var pre=Object(new {episode=n,sha256=(string?)null,sources=initial,verified=index["verified"],
                verification_inputs=VerificationInputs(ctx,before,runtime),passed=early,evidence=Evidence(ctx,null),
                warnings=warnings.Select(Data.Obj).Where(w=>early.Contains(w.S("check")))});
            Files.Save(Receipt(ctx,false),SceneReuse.Seal(pre,SceneReuse.Keys(ctx,before,runtime)));
            Proof(ctx,false);
        }
        return current;
    }

    /// Run the chosen plan. A partial pass or a development cache hit can never write a production receipt.
    public static Result Run(Context ctx,string[] groups,bool full=false,bool changed=false,CancellationToken cancel=default,
        bool candidateBuild=false,Action<string>? log=null)
    {
        int n=ctx.Episode!.Value;
        Contracts.Guard(ctx,n);
        bool certify=!changed && Before.All(groups.Contains),whole=groups.Contains("release");
        if ((full || candidateBuild) && (!groups.SequenceEqual(Groups) || changed))
            throw Failure.Usage("A candidate build or --full needs all groups and fresh checks");
        if (changed && whole) throw Failure.Usage("Release checks require fresh verification");
        using var fresh=Kept.RequireFresh(full);
        var plan=Plan(ctx,groups,candidateBuild);
        var round=new CheckRound(ctx,plan,changed,certify,cancel,log);
        var report=round.Report;
        var steps=plan.A("steps").Select(Data.Obj).ToArray();
        bool validated=false;
        JsonObject initial=[],scene=[];
        JsonObject? prior=null,current=null;
        string signature="";
        string? movieBefore=null;
        HashSet<string> reuse=[];
        Retained partial=new();
        if (certify)
        {
            try
            {
                initial=Sources(ctx);
                var runtime=Runtime(ctx);
                signature=VerificationInputs(ctx,plan,runtime);
                if (whole) movieBefore=Movie(ctx) ?? throw new Failure("No candidate movie. Make and review the early cut first.");
                else scene=SceneReuse.Keys(ctx,plan,runtime);
            }
            catch (Exception e) when (Missing(e))
            {
                steps[0]["blocked"]??=Object(new {key="direction-stale",level="fail",message=e.Message,fixes=new[]{$"gia build {n} prep"}});
            }
            if (!Kept.Fresh && steps.All(s=>s["blocked"]==null))
                foreach (bool scope in whole ? new[]{true,false} : new[]{false})
                {
                    try { prior=Proof(ctx,scope); }
                    catch (Failure) { continue; }
                    reuse=Reusable(prior,scope ? plan : Plan(ctx,Before),scope,candidateBuild);
                    validated=scope==whole;
                    break;
                }
            if (reuse.Count==0)
            {
                if (!whole && !Kept.Fresh) partial=SceneReuse.Matches(ctx,scene);
                File.Delete(Receipt(ctx,false));
            }
            if (whole && !validated) File.Delete(Receipt(ctx));
        }
        round.Evaluate(prior,reuse,partial,step=>step.Execute(),()=>Preflight.Run(ctx,n,movieBefore,
            skip:["lock","sources","production","review"]));
        cancel.ThrowIfCancellationRequested();
        if (certify && report["failed"]==null)
        {
            try { current=Store(ctx,report,whole,initial,signature,movieBefore,prior,validated,scene); }
            catch (Exception e) when (Missing(e))
            {
                File.Delete(Receipt(ctx,whole));
                round.FailEvidence(e.Message);
            }
        }
        if (report["failed"] is JsonObject failure)
        {
            File.Delete(Receipt(ctx));
            if (failure.S("group")!="release" && !steps.Any(s=>s.S("name")==failure.S("name") && s.B("movie_review")))
                File.Delete(Receipt(ctx,false));
        }
        round.Finish();
        if (Resources.RunId is string run)
            Telemetry.Note(ctx,run,"verification",new {seconds=report.N("secs"),reused=report.I("reused"),checks=report.I("passed")});
        try { Attempts.Record(ctx,report); }
        catch (Exception e) when (Missing(e)) { log?.Invoke($"WARN checks/{Attempts.Name} did not get this round • "+e.Message); }
        if (whole && current!=null)
            try
            {
                Packet.Write(ctx,n,current);
                log?.Invoke($"PASS review packet films/{n}/out/checks/{Packet.Page}");
            }
            catch (Exception e) when (Missing(e)) { log?.Invoke($"WARN review packet not written, gia evidence {n} --packet retries • "+e.Message); }
        var result=Verify.Describe(ctx,report,whole && current!=null ? true : null);
        result.Artifacts["report"]=round.PathToReport;
        if (current?["scene"]?["picture"] is JsonValue key) result.Data["picture_key"]=key.Str();
        return result;
    }
}
