namespace Gia;

public static class Check
{
    /// Test the scene, go deeper with --deep or diagnose the saved failures with --replay.
    public static Result Run(Context ctx)
    {
        var args = ctx.Parse("deep replay dry-run detach force","wait");
        args.Require(1,1);
        bool deep = args.Has("deep"), replay = args.Has("replay");
        if (deep && replay) throw Failure.Usage("Choose either --deep or --replay");
        int n = ctx.Production(args[0]);
        if (!File.Exists(Files.Inside(ctx.Film,"scene.lua"))) throw Failure.Missing($"Missing films/{n}/scene.lua");
        string mode = replay ? "replay" : deep ? "deep" : "normal";
        var answer = new Result();
        answer.Data["mode"] = mode;
        if (!Jobs.Worker)
            return Jobs.Run(ctx,n,mode,["check",n.ToString(),..Jobs.ArgumentsFor("check",mode)],args);
        string summary = VideoCheck.Run(ctx,new(Deep:deep,Replay:replay,Force:!replay),Resources.Cancel);
        answer.Data["check"] = summary;
        return answer.Note("PASS "+summary);
    }
}
