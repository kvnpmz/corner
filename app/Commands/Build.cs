namespace Gia;

public static class Build
{
    /// Build one part of the film, keeping voice selection separate from release approval.
    public static Result Run(Context ctx)
    {
        var args = ctx.Parse("dry-run");
        args.Require(2, 3);
        int number = ctx.Select(args[0]);
        var mode = args[1];
        if (args.Count != (mode == "beat" ? 3 : 2)) throw Failure.Usage("Supply one ID for beat only");
        if (!File.Exists(Files.Inside(ctx.Film,"scene.lua")))
            throw Failure.Missing($"Missing films/{number}/scene.lua");
        if (args.Has("dry-run")) return new Result().Note($"dry-run: would run gia build {number} {mode}");
        if (mode == "beat") return RenderCut.Preview(ctx,args[2]);
        if (mode is "workprint" or "look" or "candidate") return RenderCut.Run(ctx,mode);
        using var lua = new FilmLua(ctx.Film,ctx.House);
        var result = new Result();
        switch (mode)
        {
            case "voices":
                var session = Voicebank.Audition(ctx,lua);
                result.Note($"PASS {session.Bank.Count} lines, {session.Measured} measured, {session.Reused} reused.");
                result.Note($"Compare with gia direct {number} takes, add --timing to try the edit.");
                result.Artifacts["options"] = Voicebank.Options(ctx);
                result.Data["audition"] = new { lines = session.Bank.Count, pending = session.Measured, reused = session.Reused, asked = session.Asked };
                break;
            case "approve":
                var selected = Voicebank.Conform(ctx,lua,true);
                result.Note($"PASS take lock only {selected.Count}");
                result.Artifacts["approved"] = Files.Inside(ctx.Out,"approved.json");
                break;
            case "prep":
                var mix = Directed.Prep(ctx);
                var film = Directed.Prepared(ctx);
                result.Note($"PASS direction {film.Plan.Frames} frames {film.Plan.Beats.Count} actions");
                result.Note($"PASS {film.Captions.Count} subtitles, {film.Plan.Events.Count} lines");
                result.Note($"PASS audio {mix.Loudness:F1} LUFS {mix.Peak:F1} dBTP");
                result.Artifacts["prepared"] = Files.Inside(ctx.Out,"prepared.json");
                result.Artifacts["mix"] = mix.Master;
                result.Artifacts["subtitles"] = Files.Inside(ctx.Out,"candidate.srt");
                result.Data["levels"] = new { loudness = mix.Loudness, peak = mix.Peak, spoken = mix.Spoken, pauses = mix.Pauses };
                break;
            default: throw Failure.Usage("Choose voices, approve, prep, beat, workprint, look or candidate");
        }
        return result;
    }
}
