namespace Gia;

public static class Prepare
{
    static void Active(Context ctx,int n)
    {
        Contracts.Validate(ctx,n);
        Contracts.Guard(ctx,n);
        RenderCut.Writable(ctx);
    }

    /// Commit this film's sources, prepare the cut and record the generated edit before drawing.
    public static Result Run(Context ctx)
    {
        var args = ctx.Parse("candidate detach dry-run","wait until");
        args.Require(1);
        int n = ctx.Production(args[0]);
        bool candidate = args.Has("candidate");
        if (args.Get("until") is string until && (!candidate || until is not ("drawing" or "movie")))
            throw Failure.Usage("use gia prepare N --candidate --until drawing or movie");
        Active(ctx,n);
        BatchStory.Before(ctx,n,candidate);
        if (Jobs.Worker) return Execute(ctx,n,candidate,Console.WriteLine,Resources.Cancel);
        string[] command = ["prepare",n.ToString(),..candidate ? new[] { "--candidate" } : Array.Empty<string>()];
        return Jobs.Run(ctx,n,candidate ? "--candidate" : "",command,args);
    }

    public static Result Execute(Context ctx,int n,bool candidate,Action<string>? log=null,CancellationToken cancel=default)
    {
        using var owner = Locks.Film(ctx,n,cancel:cancel);
        Active(ctx,n);
        var result = new Result { Episode = n };
        void Report(string text)
        {
            result.Note(text);
            log?.Invoke(text);
        }
        Record(ctx,n,() => Directed.Prepare(ctx,log:Report),Report,cancel);
        if (!candidate) return result;
        cancel.ThrowIfCancellationRequested();
        var movie = RenderCut.Run(ctx,"candidate",cancel);
        movie.Summary.InsertRange(0,result.Summary);
        return movie;
    }

    /// Share Git only for the two short, path-limited commits, keeping other films free to work between them.
    public static void Record(Context ctx,int n,Action prepare,Action<string> log,CancellationToken cancel=default)
    {
        using var owner = Locks.Film(ctx,n,cancel:cancel);
        Active(ctx,n);
        void Commit(bool outputs)
        {
            using var change = Locks.Take(ctx,"release",-1,cancel);
            log(Repository.Commit(ctx,n,outputs));
        }
        Commit(false);
        cancel.ThrowIfCancellationRequested();
        prepare();
        Commit(true);
        Repository.Committed(ctx,n);
    }
}
