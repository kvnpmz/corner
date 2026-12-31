using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

/// Diagnose a message again in the selected film. Show a repair only if it still applies.
public static class Explain
{
    static Result Catalogue(Context ctx)
    {
        var items=Repairs.Catalogue;
        var result=new Result().Note($"{items.Length} known failures • gia explain KEY --episode N says what is safe now");
        string line="";
        foreach (var entry in items)
        {
            if (line.Length+entry.Key.Length+2>140) { result.Note(line); line=""; }
            line+=(line.Length>0 ? ", " : "")+entry.Key;
        }
        if (line.Length>0) result.Note(line);
        result.Extra["known"]=items.Length;
        result.Data["catalogue"]=items.Select(e=>new {key=e.Key,title=Repairs.Fill(e.Title,ctx,null)});
        return result;
    }

    static (bool? True,string Says,JsonObject? Instead) Live(Context ctx,JsonObject? now,Repair entry,string? named)
    {
        if (now==null || now.S("state") is not ("production" or "releasing") || Recovery.Running(now)) return (null,"",null);
        string? broken=Recovery.Trouble(now);
        if (broken!=null && broken!=entry.Key && !entry.Anytime)
        {
            var (fixes,note,stop)=Recovery.Advise(ctx,broken,now,live:true);
            return (false,$"First comes {broken} • {now.S("wiring")}",Object(new { key=broken,fixes,note,stop }));
        }
        if (entry.Probe=="wrapper") return broken!=null ? (true,now.S("wiring"),null) : (false,"GIA accepts the files of this film now",null);
        if (entry.Probe==null || !now.B("known") || entry.Key=="sha-mismatch" && named==null) return (null,"",null);
        string[] first=entry.Probe switch
        {
            "production" or "engine"=>["candidate"],
            "review"=>["candidate","production"],
            _=>[]
        };
        var report=Preflight.Run(ctx,now.I("episode"),named,[..first,entry.Probe]);
        var found=report.A("findings").Select(Data.Obj).Where(f=>f.S("level")=="fail" || f.S("key")==entry.Key).ToArray();
        if (found.FirstOrDefault(f=>f.S("key")==entry.Key) is JsonObject ours) return (true,ours.S("message"),null);
        if (found.Length>0) return (false,$"The check now says {found[0].S("key")} • {found[0].S("message")}",found[0]);
        return (false,"That check passes now",null);
    }

    public static Result Run(Context ctx)
    {
        var args=ctx.Parse(values:"episode");
        string text=string.Join(" ",args.Words);
        if (args.Words is ["changes"]) return Changes.Report(ctx,ctx.Select(args.Get("episode")));
        if (args.Words is ["-"])
        {
            var chars=new char[256*1024];
            text=new string(chars,0,Console.In.ReadBlock(chars,0,chars.Length));
        }
        if (string.IsNullOrWhiteSpace(text)) return Catalogue(ctx);
        var entries=Repairs.Lookup(text);
        int? n=args.Get("episode") is string value ? ctx.Select(value) : Repairs.Episode(text);
        ctx.Episode=n;
        JsonObject? now=null;
        string reason="";
        if (n is int number)
            try { now=Recovery.Situation(ctx,number); reason="Now • "+Recovery.Sentence(now); }
            catch (Exception ex) when (ReviewFiles.Missing(ex)) { reason=$"Cannot read Part {number} • "+ex.Message; }
        var result=new Result {Episode=n};
        result.Data["now"]=now;
        result.Extra["match"]=entries.FirstOrDefault()?.Key ?? "none";
        if (entries.Length==0)
        {
            string hint="gia status "+(n?.ToString() ?? "N");
            result.Data["match"]=null;
            result.Data["fixes"]=new[]{hint};
            result.Note("No known cause matches this text");
            if (reason.Length>0) result.Note(reason);
            return result.Suggest(hint);
        }
        var entry=entries[0];
        (bool? truth,string live,JsonObject? instead)=(null,"",null);
        try { (truth,live,instead)=Live(ctx,now,entry,Repairs.Digest(text)); }
        catch (Exception ex) when (ReviewFiles.Missing(ex)) { live="The live check is unavailable • "+ex.Message; }
        var (commands,note,stop)=Recovery.Advise(ctx,entry.Key,now,live:truth==true);
        if (instead!=null) (commands,note,stop)=(instead.A("fixes").Strings(),instead.S("note"),instead.S("stop"));
        else if (truth==false) (commands,note,stop)=([$"gia status {n}"],"Nothing to repair here. Run the command that failed again.","");
        string title=Repairs.Fill(entry.Title,ctx,n),cause=Repairs.Fill(entry.Cause,ctx,n);
        var also=entries.Skip(1).Select(e=>e.Key).ToArray();
        result.Note(entry.Key+" • "+title).Note("Cause • "+cause);
        if (reason.Length>0) result.Note(reason);
        if (live.Length>0) result.Note("Live • "+live);
        foreach (string command in commands) result.Note("Fix • "+command);
        if (stop.Length>0) result.Note("Stop • "+stop);
        if (note.Length>0) result.Note("Note • "+note);
        if (also.Length>0) result.Note("Also matches • "+string.Join(", ",also.Take(4)));
        if (n==null) result.Note("Use --episode N to check the film and see what is safe now");
        result.Data["match"]=entry.Key;
        result.Data["title"]=title;
        result.Data["cause"]=cause;
        result.Data["live"]=new {@true=truth,says=live,instead=instead?["key"]};
        result.Data["fixes"]=commands;
        result.Data["stop"]=stop.Length>0 ? stop : null;
        result.Data["note"]=note.Length>0 ? note : null;
        result.Data["also"]=also;
        if (truth.HasValue) result.Extra["live"]=truth.Value ? "yes" : "no";
        result.Next.AddRange(commands.Take(2));
        return result;
    }
}
