namespace Gia;

/// Retry a failed local source milestone without rebuilding the film.
public static class Save
{
    public static Result Run(Context ctx)
    {
        var args = ctx.Parse();
        args.Require(2);
        int n = ctx.Production(args[0]);
        string step = args[1];
        if (!Saves.Steps.Contains(step)) throw Failure.Usage("Choose approve, prep, workprint or candidate");
        using var held = Locks.Film(ctx,n);
        string path = Jobs.PathFor(ctx,n);
        var job = Files.Singular(path) ? Files.Load(path).Obj() : new();
        if (job.S("save_error").Length == 0 || job.S("mode") != step || job.S("cwd") != ctx.Root)
            throw Failure.Refuse($"No {step} milestone of Part {n} failed to save",$"gia status {n}");
        var commit = Saves.Save(ctx,n,step);
        var result = new Result { Episode=n }.Note($"Local milestone {commit}");
        result.Data["milestone"] = commit;
        return result;
    }
}
