namespace Gia;

/// Report production fitness, including pending checks, or enforce it with --strict.
public static class Lint
{
    public static Result Run(Context ctx)
    {
        var args = ctx.Parse("strict");
        args.Require(0,1);
        int? n = args.Count == 0 ? null : ctx.Select(args[0]);
        if (n == null)
        {
            var live = Contracts.Live(ctx);
            if (live.Length > 1) throw Failure.Usage("Several episodes in progress, use gia lint N for "+string.Join(", ",live));
            if (live.Length == 1) n = ctx.Episode = live[0];
        }
        var data = Fitness.Inspect(ctx,n);
        var result = new Result { Episode=n }.Note(n == null ? "No episode in progress • shared guides and map" :
            $"Part {n} • {data.I("loc")} authored, {data.O("lines").I("raw")} total Lua lines");
        foreach (var (key,value) in data.O("checks"))
        {
            var row = value.Obj();
            var reasons = row.A("reasons").Select(Data.Obj).ToArray();
            string line = key+" "+row.S("state")+" "+(reasons.FirstOrDefault()?.S("message") ?? "");
            result.Note(line[..Math.Min(180,line.Length)]);
            if (args.Has("strict"))
                foreach (var error in reasons.Where(issue => issue.S("level") == "failure"))
                    result.Errors.Add(key+" "+error.S("message"));
        }
        result.Code = result.Errors.Count != 0 ? 1 : 0;
        foreach (var (name,value) in data) result.Data[name] = value;
        return result;
    }
}
