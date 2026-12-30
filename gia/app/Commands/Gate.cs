using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

public static class Gate
{
    /// Identify the one review movie the owner is being asked to watch. This command grants no approval.
    public static Result Run(Context ctx) => Run(ctx,(a,n,sha)=>Preflight.Run(a,n,sha),Packet.Insist);

    public static Result Run(Context ctx,Func<Context,int,string,JsonObject> preflight,Func<Context,int,string,JsonObject> packet)
    {
        var args=ctx.Parse("","sha");
        args.Require(1);
        string sha=(args.Get("sha") ?? throw Failure.Usage("--sha is required")).Trim().ToLowerInvariant();
        int n=ctx.Production(args[0]);
        string movie=ReleaseFiles.Candidate(ctx,n),sidecar=ReleaseFiles.Sidecar(ctx,n);
        string relative=Path.GetRelativePath(ctx.Root,movie);
        Failure Refuse(string message)
        {
            var (command,note)=Recovery.Hint(ctx,n,message);
            return Failure.Refuse(message+(note.Length>0 ? ". "+note : ""),command.Length>0 ? command : $"gia status {n}");
        }
        if (!Recovery.Sha(sha)) throw Refuse("--sha must be exactly 64 hex characters");
        if (!Files.Singular(sidecar)) throw Refuse("Candidate sidecar is missing at "+Path.GetRelativePath(ctx.Root,sidecar));
        string line=File.ReadAllText(sidecar);
        var token=Regex.Match(line,@"\A([0-9a-f]{64})  ([^\r\n]+)\n?\z");
        if (!token.Success) throw Refuse("Candidate sidecar is malformed at "+Path.GetRelativePath(ctx.Root,sidecar));
        if (token.Groups[2].Value!=relative) throw Refuse("Sidecar must name "+relative);
        if (!Files.Regular(movie)) throw Refuse("Candidate file is missing at "+relative);
        string recorded=token.Groups[1].Value;
        if (recorded!=sha) throw Refuse($"Named SHA {sha[..12]}… does not match sidecar {recorded[..12]}…");
        string actual=Files.Sha(movie);
        if (sha!=actual) throw Refuse($"Candidate bytes hash to {actual[..12]}… and the named SHA begins {sha[..12]}…");
        var report=preflight(ctx,n,sha);
        var failures=report.A("findings").Select(Data.Obj).Where(f=>f.S("level")=="fail").ToArray();
        if (failures.Length!=0)
        {
            string? fix=failures.Prepend(Preflight.Leading(failures)).SelectMany(f=>f.A("fixes").Strings()).FirstOrDefault();
            string? stop=failures.Select(f=>f.S("stop")).FirstOrDefault(s=>s.Length>0);
            var lines=failures.Take(4).Select(f=>f.S("key")+": "+f.S("message").TrimEnd('.')).ToList();
            if (stop!=null) lines.Add("Stop, "+stop);
            throw Failure.Refuse(string.Join(". ",lines),stop!=null || fix==null ? $"gia release {n} --preflight" : fix);
        }
        if (BatchStory.Active(ctx,n)) new BatchStory(new BatchStore(ctx),n).Check("review");
        var facts=packet(ctx,n,sha);
        var heavy=Durable.Bulky(ctx,n,sha);
        if (facts.O("candidate").S("sha256")!=sha || Files.Sha(movie)!=sha || File.ReadAllText(sidecar)!=line)
            throw Refuse("The candidate or its record changed during the gate");
        var result=new Result {Episode=n}.Note("PASS "+sha)
            .Note($"{relative} {new FileInfo(movie).Length} bytes match the sidecar and the named SHA")
            .Note($"{report.A("checked").Count} release probes and {facts.O("evidence").A("passed").Count} checks are current, the card and the notes belong to this movie");
        result.Summary.AddRange(Viewing.Tell(ctx,n));
        string page=Files.Inside(ctx.Out,"checks",Packet.Page);
        result.Note("Packet "+Path.GetRelativePath(ctx.Root,page));
        if (heavy.Length>0) result.Note("The archive would keep "+string.Join(" and ",heavy.Select(p=>$"{p.Name} ({Jobs.Size(p.Size)})"))+
            $". Trials nobody needs later can move to films/{n}/out/work first.");
        result.Note("Stop here. Show the owner the movie, this SHA-256 and what is still open. Only their clear yes to this SHA-256 allows a release.")
            .Note($"For revisions in a fresh chat, gia prompt iterate {n} --notes @FILE carries the cut and decisions.")
            .Note($"The owner can reply with “approve part{n} {sha}”");
        result.Data["packet"]=facts;
        result.Artifacts["candidate"]=movie;
        result.Artifacts["sidecar"]=sidecar;
        result.Artifacts["packet"]=page;
        return result;
    }
}
