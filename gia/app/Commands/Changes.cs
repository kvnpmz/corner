using System.Text.Json.Nodes;

namespace Gia;

/// Explain the real edit, scene and render decisions without producing a cut or certifying a review.
public static class Changes
{
    static string Impact(string path) => path switch
    {
        "script.md" or "voices.lua" or "out/approved.json" or "out/saved-times.json" => "dialogue, timing, animation, captions and sound",
        "sound.lua" => "mix and assembly, compare the compiled picture before reuse",
        "scene.lua" or "set.lua" => "staging, cameras, continuity and affected picture checks",
        _ when path.StartsWith("library/music/") => "sound and assembly",
        _ when path.StartsWith("library/vo/") => "selected recording, performance and sync",
        _ when path.StartsWith("library/") || path.StartsWith("shaders/") => "geometry, materials, light or rendering",
        _ => "shared or undeclared effects, recheck the full cut"
    };

    public static Result Report(Context ctx,int n)
    {
        var result=new Result().Note($"Part {n} • compared with the last preparation");
        if (Path.Exists(ReleaseFiles.Master(ctx,n)) || Path.Exists(ReleaseFiles.Finished(ctx,n)))
            return result.Note("Released film. Inspect the original pins and delivery record only.").Suggest($"gia library {n} --json");
        if (Path.Exists(ReleaseFiles.Approval(ctx,n)) || Path.Exists(ReleaseFiles.Record(ctx,n,"state.json")))
            return result.Note("Release in progress. Keep the reviewed bytes frozen.").Suggest($"gia release {n} --status");
        string file=Files.Inside(ctx.Out,"direction.json");
        if (!Files.Regular(file)) return result.Note("No prepared edit. Compile and check all stages.").Suggest($"gia build {n} prep");
        var before=Files.Load(file).Obj().O("inputs");
        var now=Inputs.Fingerprint(ctx);
        var changes=before.Keys().Union(now.Keys()).Order(StringComparer.Ordinal).Where(k=>before.S(k)!=now.S(k))
            .Select(k=>new {path=k,change=!before.ContainsKey(k) ? "added" : !now.ContainsKey(k) ? "removed" : "edited",impact=Impact(k)}).ToArray();
        result.Data["changes"]=changes;
        foreach (var c in changes.Take(5)) result.Note($"{c.change} {c.path} • {c.impact}");
        if (changes.Length>0)
            return result.Note("Recompile and verify. Reuse requires matching output and evidence after prep.").Suggest($"gia build {n} prep");
        try
        {
            var show=Directed.Prepared(ctx);
            var scene=SceneReuse.Keys(ctx,Verification.Plan(ctx,Verification.Before),Verification.Runtime(ctx));
            var kept=SceneReuse.Matches(ctx,scene);
            var (_,shots)=CutChecks.Plan(ctx,show);
            var cut=Cut.At(ctx,"candidate");
            var binding=Directed.Binding(ctx);
            var engine=RenderCut.Hashes(ctx);
            bool current=RenderCut.Current(cut,binding,engine,show.Plan.Frames);
            var prior=current ? null : RenderCut.ReusablePicture(cut,scene.S("picture"),engine,show.Plan.Frames);
            string decision=current ? "reuse the matching candidate encode" : prior==null ?
                "render the candidate again, no matching checked picture" : prior.S("audio")==binding.S("mix") ?
                "retain checked bytes and renew evidence" : "copy checked video and remix audio";
            result.Data["kept"]=kept;
            result.Data["shot_checks"]=shots;
            result.Data["candidate"]=decision;
            return result.Note($"Candidate • {decision}").Note($"Reusable checks • timing {kept.Timing}, clearance {kept.Clearance!=null}, poses {kept.Poses!=null}")
                .Note("Changed shot checks • "+(shots?.Length>0 ? string.Join(", ",shots) : "none identified"))
                .Note("Assembly, evidence and owner review still apply.");
        }
        catch (Exception e) when (ReviewFiles.Missing(e))
        { return result.Note($"Cannot establish reuse • {e.Message}").Suggest($"gia build {n} prep"); }
    }
}
