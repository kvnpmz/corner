namespace Gia;

public static class StorageCommand
{
    public static Result Run(Context ctx)
    {
        var args=ctx.Parse();
        args.Require(0,1);
        var disk=new Storage(ctx);
        var films=disk.Films();
        var parts=args.Count==0 ? films.Keys.ToArray() : BatchPlans.Parse(args[0]);
        var batch=films.Where(row=>parts.Contains(row.Key)).ToDictionary();
        var budget=new BatchTen(new BatchStore(ctx)).Budget();
        var plan=disk.Plan(10,budget.I("parallel"),budget.I("tries"),films);
        long total=batch.Values.Sum(u=>u.allocated);
        var library=disk.Measure(ctx.PathTo("library"));
        var masters=disk.Measure(ctx.PathTo("masters"));
        var cache=disk.Measure(Files.Inside(ctx.Home,".build/cache/speech"));
        var result=new Result().Note(plan.Describe()).Note($"Measured {batch.Count} films • {Storage.Size(total)} • library {Storage.Size(library.allocated)}, masters {Storage.Size(masters.allocated)}")
            .Note($"Decoded speech {Storage.Size(cache.allocated)} • limit {disk.Policy("speech_mib",512)} MiB • retain {disk.Policy("retain_days",30)} days");
        result.Data["films"]=batch;
        result.Data["selected_allocated"]=total;
        result.Data["masters"]=masters;
        result.Data["library"]=library;
        result.Data["speech"]=cache;
        result.Data["estimate"]=plan;
        foreach (var (n,u) in batch.OrderByDescending(k=>k.Value.allocated).Take(5))
            result.Note($"Part {n} • {Storage.Size(u.allocated)} • {u.shared} shared, {u.excluded} excluded");
        return result.Note("gia cleanup --preview • gia storage PARTS --json for all measurements");
    }
}
