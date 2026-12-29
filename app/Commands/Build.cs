namespace Gia;

public static class Build
{
    /// Build one part of the film, keeping voice selection separate from release approval.
    public static Result Run(Context ctx)
    {
        var args = ctx.Parse("dry-run");
        args.Require(2,int.MaxValue);
        int number = ctx.Select(args[0]);
        var mode = args[1];
        if (mode is not ("turn" or "fit" or "clip") && args.Count != (mode == "beat" ? 3 : 2)
            && !(mode is "listen" or "dialogue" or "screen" && args.Count == 3))
            throw Failure.Usage("Supply one ID for beat only");
        if (!File.Exists(Files.Inside(ctx.Film,"scene.lua")))
            throw Failure.Missing($"Missing films/{number}/scene.lua");
        if (args.Has("dry-run")) return new Result().Note($"dry-run: would run gia build {number} {mode}");
        if (mode is "turn" or "fit" or "clip") return Proof.Sheet(ctx,args.Words.Skip(2).ToArray());
        if (mode == "review") mode = "screen";
        if (mode is "models" or "gates" or "sidecar" or "listen" or "dialogue" or "screen")
            return Production.Check(ctx,mode,args.Count == 3 ? args[2] : null);
        RenderCut.Writable(ctx);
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
                var prepared = Directed.Prepare(ctx,log:text=>result.Note(text));
                var mix = prepared.Mix!;
                var film = prepared.Show;
                result.Data["reused"] = prepared.Reused;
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
