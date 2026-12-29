namespace Gia;

/// Maintain the shared source map or print it with the functions of one film.
public static class Workshop
{
    public static Result Run(Context ctx)
    {
        if (ctx.Arguments is ["cycle",..]) return Cycle.Run(ctx);
        var args = ctx.Parse("check");
        args.Require(1,2);
        if (args[0] != "map") throw Failure.Usage("Choose map or cycle");
        if (args.Count == 1) return SharedMap.Run(ctx,args.Has("check"));
        if (args.Has("check")) throw Failure.Usage("--check applies only to the shared map");
        int n = ctx.Select(args[1]);
        var map = RepoMap.Build(ctx,n);
        var result = new Result { Episode = n, MaxLines = int.MaxValue };
        result.Data["slot"] = map.Slot;
        result.Data["tokens"] = map.Tokens;
        result.Data["content"] = map.Text;
        if (!ctx.Json) result.Summary.AddRange(Symbols.Rows(map.Text));
        return result;
    }
}
