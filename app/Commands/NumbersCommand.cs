using System.Text.Json.Nodes;
using static Gia.NumbersStore;

namespace Gia;

/// Collect missing channels, refresh one platform or read a completed review offline.
public static class NumbersCommand
{
    public static Result Run(Context ctx)
    {
        var desktop=new NumbersDesktop(ctx);
        var options=ctx.Parse("","platform date");
        if (options.Count!=0 && options[0] is not ("daily" or "pull")) return Run(ctx,desktop,Parts.VideoPlatforms,Console.Out);
        using var stop=CancellationTokenSource.CreateLinkedTokenSource(Resources.Cancel);
        desktop.Cancel=stop.Token;
        void Interrupt(object? sender,ConsoleCancelEventArgs args)
        {
            args.Cancel=true;
            stop.Cancel();
        }
        Console.CancelKeyPress+=Interrupt;
        try { return Run(ctx,desktop,Parts.VideoPlatforms,Console.Out); }
        finally { Console.CancelKeyPress-=Interrupt; }
    }

    public static Result Run(Context ctx,INumbersDesktop desktop,IReadOnlyDictionary<string,IVideoPlatform> platforms,TextWriter? progress=null)
    {
        var args=ctx.Parse("","platform date");
        args.Require(0,1);
        string action=args.Count==0 ? "daily" : args[0];
        if (action is not ("daily" or "pull" or "report" or "path" or "history" or "reindex"))
            throw Failure.Usage("Choose daily, pull, report, path, history or reindex");
        string? only=args.Get("platform"),date=args.Get("date");
        if (only!=null && action!="pull") throw Failure.Usage("--platform is for pull");
        if (only!=null && !Parts.VideoPlatforms.ContainsKey(only)) throw Failure.Usage("Choose youtube, instagram or tiktok");
        if (date!=null && action is not ("report" or "path")) throw Failure.Usage("--date is for report or path");
        if (date!=null) date=Date(Day(date));
        if (action=="reindex") return NumbersIndex.Refill(ctx);
        List<string> lines=[];
        int printed=0;
        void Say(string text)
        {
            lines.Add(text);
            if (progress==null || ctx.Json || ctx.Quiet) return;
            progress.WriteLine(text);
            progress.Flush();
            printed++;
        }
        var store=new NumbersStore(ctx,desktop,Say);
        var result=new Result();
        switch (action)
        {
            case "history":
                foreach (var run in store.Runs())
                {
                    var saved=State(run);
                    string list=string.Join(' ',Sites.Select(site=>site+"="+saved.O(site).S("status","—")));
                    var ig=saved.O("instagram");
                    string note=ig.I("account_days")>0 ? $" (Instagram {ig.I("account_days")}d, {ig.I("missing_saves")} saves missing)" : "";
                    lines.Add($"{Path.GetRelativePath(store.Root,run)} {list}{note}");
                }
                if (Has(store.At("ANALYSIS.md"))) lines.Add(Baseline+" original baseline");
                break;
            case "report" or "path":
            {
                bool initial=date==Baseline && Has(store.At("ANALYSIS.md"));
                string run=initial ? store.Root : store.Runs(date).FirstOrDefault() ?? throw Failure.Usage("No capture for this date.");
                result.Data["path"]=run;
                if (action=="path") lines.Add(run);
                else
                {
                    var report=store.At(run,initial ? "ANALYSIS.md" : "REPORT.md");
                    if (!Has(report)) throw Failure.Usage("Last capture interrupted. Run gia numbers to retry.");
                    lines.Add(Read(report));
                }
                break;
            }
            default:
                using (store.Claim())
                {
                    var (run,code,message)=NumbersCollection.Collect(store,platforms,action=="pull",only);
                    result.Code=code;
                    result.Data["path"]=run;
                    lines.Add(message);
                }
                break;
        }
        string[] all=[..lines.SelectMany(line=>line.ReplaceLineEndings("\n").Split('\n'))];
        result.Data["lines"]=all;
        result.Data["text"]=all.Length>0 ? string.Join('\n',all)+"\n" : "";
        result.Summary.AddRange(lines.Skip(printed).SelectMany(line=>line.ReplaceLineEndings("\n").Split('\n')));
        result.MaxLines=result.Summary.Count+1;
        return result;
    }
}
