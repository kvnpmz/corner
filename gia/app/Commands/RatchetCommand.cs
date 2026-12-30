using System.Text.Json.Nodes;

namespace Gia;

public static class RatchetCommand
{
    static int Latest(Context ctx)
    {
        int[] choices = [..Contracts.Live(ctx).Where(n => Files.Regular(ctx.PathTo("films",n.ToString(),"out","candidate.mp4")))];
        if (choices.Length > 1) throw Failure.Refuse("several candidates, use gia ratchet N");
        return choices.Length == 1 ? choices[0] : Contracts.Delivered(ctx,true).LastOrDefault();
    }

    static void Beside(Context ctx,int n,int? chosen,JsonObject current,Result result)
    {
        var (baseline,facts) = Ratchet.Comparison(ctx,n,chosen);
        result.Data["comparison"] = facts;
        if (baseline == null) result.Note($"Nothing to compare with, {facts.S("why")}");
        else
        {
            var delta = Ratchet.Difference(current,baseline);
            result.Data["baseline"] = baseline;
            result.Data["delta"] = delta;
            result.Note($"Compared with Part {facts.I("part")}, {facts.S("why")}");
            string changes = string.Join(", ",delta.Where(p => p.Value.Num() != 0)
                .Select(p => $"{p.Key} {p.Value.Num():+0.######;-0.######}"));
            result.Note("Differences to look at  "+(changes.Length > 0 ? changes : "none in the tracked values"));
        }
        foreach (var row in facts.A("passed_over").Select(Data.Obj))
        {
            string line = $"Passed over Part {row.I("part")}, {row.S("why")}";
            result.Note(line[..Math.Min(200,line.Length)]);
        }
    }

    /// Measure a candidate beside a verified release or record a delivered benchmark once.
    public static Result Run(Context ctx)
    {
        var args = ctx.Parse("record dry-run","against");
        args.Require(0,1);
        bool record = args.Has("record"), dry = args.Has("dry-run");
        if (record && args.Count == 0 || dry && !record) throw Failure.Usage("use gia ratchet N --record [--dry-run]");
        int? chosen = args.Has("against") ? args.Integer("against",0) : null;
        int n = args.Count == 1 ? ctx.Select(args[0]) : Latest(ctx);
        ctx.Episode = n;
        if (n < 15) throw Failure.Refuse("Parts 1 to 14 have no comparable measurements");
        if (record && Path.Exists(ctx.PathTo("benchmarks",$"part{n}.json")))
            throw Failure.Refuse($"preserving the existing Part {n} benchmark");
        bool candidate = !Path.Exists(ctx.PathTo("masters",$"part{n}.mp4")) &&
            (File.Exists(Files.Inside(ctx.Out,"candidate.mp4")) || Contracts.State(ctx,n).Word is "production" or "releasing");
        bool delivered = !candidate && File.Exists(Contracts.Master(ctx,n));
        var result = new Result { Episode = n };
        JsonObject current;
        if (delivered)
        {
            result.Data["contract"]=Contracts.Released(ctx,n);
            current = Ratchet.Baseline(ctx,n);
            result.Note($"Part {n} verified against release evidence");
        }
        else
        {
            if (record) throw Failure.Refuse("a benchmark requires a released film");
            result.Data["contract"]=Contracts.Current;
            Verification.Proof(ctx);
            var (checks,render) = Ratchet.CandidateRecord(ctx,n);
            var (metrics,errors) = Ratchet.Measure(checks,render,n);
            current = metrics;
            result.Errors.AddRange(errors);
            result.Note($"Part {n} candidate");
        }
        if (!delivered || chosen != null) Beside(ctx,n,chosen,current,result);
        result.Data["measurements"] = current;
        result.Note($"Part {n}  {current.S("sha256")}")
            .Note($"{current.I("frames")} frames / {current.N("seconds"):G6}s / {current.I("shots")} shots / {current.I("lines")} lines")
            .Note($"{current.N("LUFS"):G6} LUFS / {current.N("dBTP"):G6} dBTP / max lag {current.I("max_lag_samples")} samples / min correlation {current.N("min_correlation"):F6}")
            .Note($"{current.O("flags").Sum(p => p.Value.Int())} picture flags / {current.I("zero_motion_noncut_frames")} still non-cut frames / {current.I("internal_width")} px internal / {current.I("msaa")}x MSAA / {current.I("map_taps")} taps / {current.S("preset")}");
        if (result.Errors.Count > 0)
        {
            result.Code = 1;
            result.Note("Failed  "+string.Join(", ",result.Errors));
        }
        else if (record)
        {
            string path = Ratchet.Save(ctx,n,current,dry);
            result.Data["record"] = current;
            result.Note((dry ? "Would create " : "Created ")+path);
        }
        else if (delivered && args.Count == 0 && !ctx.Json)
        {
            result.Summary.Clear();
            result.Note($"Part {n} verified  ·  {current.N("seconds"):G6}s  ·  {current.I("shots")} shots  ·  {current.N("LUFS"):G6} LUFS");
        }
        if (!delivered) result.Note("Evidence only. Review motion and sound. Release requires separate approval.");
        return result;
    }
}
