using System.Text.Json.Nodes;

namespace Gia;

public static class Listen
{
    /// Transcribe a clip locally or explicitly send a question about a recording or takes.
    public static Result Run(Context ctx) => Run(ctx,null,null);

    static Result Local(Context ctx,Func<Context,IListener> open)
    {
        var args=ctx.Parse("local");
        args.Require(1);
        if (!args.Has("local")) throw Failure.Usage("Use gia listen FILE --local");
        var (clip,mono)=Recording.Local(args[0],[Directory.GetCurrentDirectory(),ctx.Root]);
        using var slot=Resources.Reserve(ctx,"transcribe",ctx.Settings.Number("limits.transcribe_slots"),
            ctx.Settings.Number("limits.queue_timeout_seconds",1800),()=>Resources.Cancel.IsCancellationRequested,_=>{});
        using var ears=open(ctx);
        var heard=ears.Hear(mono);
        clip.Unchanged();
        var result=new Result().Note($"Local transcription • {ears.Backend} • {clip.Seconds:F2}s")
            .Note(heard.Text.Length>0 ? heard.Text : "No speech recognised");
        result.Data["source"]=clip.Source;
        result.Data["local"]=true;
        result.Data["backend"]=ears.Backend;
        result.Data["seconds"]=clip.Seconds;
        result.Data["start"]=clip.Start;
        result.Data["heard"]=heard.Text;
        result.Data["words"]=heard.Words.Select(w=>new {text=w.Text,start=clip.Start+w.Start,end=clip.Start+w.End}).ToArray();
        result.Data["usage"]=new {asked=0,reused=0,sent="0.0s",tokens=0};
        return result;
    }

    public static Result Run(Context ctx,Func<Context,CancellationToken,IHearingJudge>? judge,TextWriter? notice,
                             Func<Context,IListener>? transcribe=null)
    {
        if (ctx.Arguments.Contains("--local")) return Local(ctx,transcribe ?? Parts.Listener);
        var args = ctx.Parse("fresh ours","ask choices effort wait");
        args.Require(1,Enquiry.Takes.Length);
        string ask = args.Get("ask") ?? throw Failure.Usage("--ask needs a question");
        if (ask.Trim().Length == 0) throw Failure.Usage("--ask needs a question");
        int limit = ctx.Settings.Number("limits.max_wait_seconds",280),wait = args.Integer("wait",240);
        if (wait < 1 || wait > limit) throw Failure.Usage($"expected --wait 1..{limit}");
        string[] bases = [Directory.GetCurrentDirectory(),ctx.Root];
        var clips = args.Words.Select(name => new Recording(name,bases)).ToArray();
        string[]? choices = args.Get("choices")?.Split(',',StringSplitOptions.TrimEntries|StringSplitOptions.RemoveEmptyEntries);
        var ears = new Listening(ctx,args.Has("fresh"),wait,args.Has("ours"),judge,notice);
        ctx.Episode = clips.Select(clip => Hearing.Film(ctx,clip.Path)).FirstOrDefault(n => n.HasValue);
        JsonObject report;
        try { report = ears.Ask(new Enquiry(ask,clips,choices,args.Get("effort") ?? "medium"))[0]; }
        catch (Failure error) when (error.Code == 4)
        {
            if (ctx.Episode != null) Hearing.Note(ctx,clips,error:error.Message);
            throw;
        }
        if (ctx.Episode != null && Hearing.Note(ctx,clips,[report])) Packet.Refresh(ctx);
        var result = new Result();
        foreach (var take in report.A("takes").Select(Data.Obj))
            result.Note($"{take.S("id")} {ReviewFiles.Shorten(take.S("source"),150)} {take.N("seconds"):F2}s");
        string verdict=report.S("verdict");
        var tally=report.O("tally");
        if (verdict.Length > 0) result.Note($"Verdict {verdict} • "+(tally.Count > 0 ? "same answer every time" : "nothing to ask"));
        else if (tally.Count > 0) result.Note("Inconclusive • "+string.Join(", ",tally.Select(kv => $"{kv.Key} ×{kv.Value}")));
        foreach (var row in report.A("answers").Select(Data.Obj))
        {
            string order = clips.Length > 1 ? string.Join(" then ",row.S("order").ToCharArray())+" • " : "";
            foreach (string line in (order+row.S("heard")).ReplaceLineEndings("\n").Split('\n'))
            {
                string remaining=line.Trim();
                while (remaining.Length > 180)
                {
                    int space=remaining.LastIndexOf(' ',180);
                    int cut=space <= 0 ? 180 : space;
                    result.Note(remaining[..cut]);
                    remaining=remaining[cut..].TrimStart();
                }
                if (remaining.Length>0) result.Note(remaining);
            }
        }
        result.Note(clips.Length > 1 ? Listening.Compared : Listening.Alone);
        if (verdict.Length>0 || tally.Count>0) result.Extra["verdict"] = verdict.Length>0 ? verdict.Replace(' ','-') : "inconclusive";
        foreach (var (key,value) in report) result.Data[key] = value;
        result.Data["usage"] = ears.Fields();
        foreach (var (key,value) in ears.Fields()) result.Extra[key]=value;
        return result;
    }
}
