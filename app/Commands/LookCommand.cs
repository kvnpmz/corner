using System.Text.Json.Nodes;

namespace Gia;

public static class LookCommand
{
    static void Spent(Result result,JsonObject? row)
    {
        result.Extra["sent"]=row?.I("shown") ?? 0;
        result.Extra["tokens"]=row?.O("tokens").Sum(p=>p.Value?.Int() ?? 0) ?? 0;
    }

    static Result Said(int n,string[] lines)
    {
        var result=new Result {Episode=n,MaxLines=lines.Length+2};
        result.Summary.AddRange(lines);
        return result;
    }

    /// Have a fresh viewer look for broken bodies and clothes, or report the kept findings.
    public static Result Run(Context ctx) => Run(ctx,new ViewingServices());

    public static Result Run(Context ctx,ViewingServices viewer)
    {
        var args=ctx.Parse("tell repair","movie fine by");
        args.Require(args.Has("fine") ? 2 : 1);
        if (new[] {"fine","tell","repair","movie"}.Count(args.Has)>1) throw Failure.Usage("choose one way to look");
        int n=ctx.Select(args[0]);
        if (args.Has("by") && !args.Has("movie")) throw Failure.Usage("--by goes with --movie");
        using var claim=args.Has("tell") || args.Has("repair") || args.Has("movie") ? null : Locks.Take(ctx,"look-"+n);
        var film=new ViewedFilm(ctx,n);
        if (args.Get("movie") is { } name)
        {
            var row=Viewing.Elsewhere(film,viewer,name,args.Get("by"));
            var lines=row.A("faults").Select(Data.Obj).Select(f=>
                $"{f.S("level"),-6} {Viewing.When(f)} in {Viewing.Listed(f.A("places").Select(p=>p.Obj().S("shot")))}: "+
                $"{Viewing.What(f)}. {f.S("wrong")}").ToList();
            lines.Add(string.Join(" • ",new[] { $"{row.I("shown")} pictures by {row.S("by","nobody")}" }.Concat(row.A("missed").Strings())));
            int count=Viewing.Broken(row).Count;
            var result=Said(n,lines.ToArray());
            result.Code=row.S("by").Length==0 ? 4 : count>0 ? 1 : 0;
            result.Data["look"]=row;
            result.Extra["broken"]=count;
            Spent(result,row);
            return result;
        }
        if (args.Has("tell")) return Said(n,Viewing.Tell(film));
        if (args.Has("repair"))
        {
            var result=Said(n,Viewing.Notes(film));
            result.Data["notes"]=string.Join('\n',result.Summary);
            return result;
        }
        if (args.Get("fine") is { } number) film.Settle(number,args[1]);
        var fresh=Viewing.Look(film,viewer);
        var response=Said(n,Viewing.Report(film));
        if (film.Closed) return response;
        Spent(response,fresh);
        var kept=film.Standing().Look ?? throw Failure.Refuse("No record of the viewer's answer.");
        if (kept.S("by").Length==0)
        {
            response.Code=4;
            response.Errors.AddRange(kept.A("missed").Strings());
            return response;
        }
        var left=film.Left();
        response.Errors.AddRange(left.Values.Select(f=>$"{Viewing.What(f)} at {Viewing.When(f)}: {f.S("wrong")}"));
        response.Data["look"]=kept;
        response.Extra["broken"]=left.Count;
        response.Code=left.Count>0 ? 1 : 0;
        return response;
    }
}
