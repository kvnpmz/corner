namespace Gia;

public static class Build
{
    /// Build one part of the film, keeping voice selection separate from release approval.
    public static Result Run(Context ctx)
    {
        var args = ctx.Parse("dry-run detach","wait until");
        args.Require(2,int.MaxValue);
        int number = ctx.Production(args[0]);
        var mode = args[1];
        bool valid=mode switch
        {
            "turn" or "fit" or "clip"=>true,
            "beat" or "delivery" or "rendered" or "engine-check"=>args.Count==3,
            "test"=>args.Count==3 && !args[2].StartsWith("review_") || args.Count==4 && args[2].StartsWith("review_"),
            "listen" or "dialogue" or "screen" or "review"=>args.Count is 2 or 3,
            _=>args.Count==2
        };
        if (!valid) throw Failure.Usage($"Wrong number of arguments for build {mode}");
        if (!File.Exists(Files.Inside(ctx.Film,"scene.lua")))
            throw Failure.Missing($"Missing films/{number}/scene.lua");
        if (!Jobs.Worker)
            return Jobs.Run(ctx,number,Jobs.Join(args.Words.Skip(1)),["build",number.ToString(),..args.Words.Skip(1)],args);
        if (mode is "turn" or "fit" or "clip") return Proof.Sheet(ctx,args.Words.Skip(2).ToArray(),Resources.Cancel);
        if (mode is "ready" or "verify-direction" or "rendered" or "delivery" or "engine-check" or "test")
            return CheckStep.One(ctx,args.Words.Skip(1).ToArray());
        if (mode == "review") mode = "screen";
        if (mode is "models" or "gates" or "sidecar" or "listen" or "dialogue" or "screen")
            return Production.Check(ctx,mode,args.Count == 3 ? args[2] : null,Resources.Cancel);
        RenderCut.Writable(ctx);
        BatchStory.Before(ctx,number,mode=="candidate");
        if (mode == "beat") return RenderCut.Preview(ctx,args[2],Resources.Cancel);
        if (mode is "workprint" or "look" or "candidate") return RenderCut.Run(ctx,mode,Resources.Cancel);
        using var lua = new FilmLua(ctx.Film,ctx.House);
        var result = new Result();
        switch (mode)
        {
            case "voices":
                var session = Voicebank.Audition(ctx,lua,log:Console.WriteLine);
                result.Note($"PASS {session.Bank.Count} lines, {session.Measured} measured, {session.Reused} reused.");
                result.Note($"Compare with gia direct {number} takes, add --timing to try the edit.");
                result.Artifacts["options"] = Voicebank.Options(ctx);
                result.Data["audition"] = new { lines = session.Bank.Count, pending = session.Measured, reused = session.Reused, asked = session.Asked };
                break;
            case "approve":
                Inputs.CaptureLarge(ctx);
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
