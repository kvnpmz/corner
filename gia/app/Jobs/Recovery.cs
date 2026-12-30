using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

/// Read one film's state. An approved movie stays frozen through every recovery path.
public static partial class Recovery
{
    public static bool Sha(string? text) => text is {Length:64} && text.All(char.IsAsciiHexDigit);

    public static string? Approved(Context ctx,int n)
    {
        var state=Jobs.Read(ReleaseFiles.Record(ctx,n,"state.json"));
        string? sha=state?["steps"]?["approve"]?["approved_sha256"]?.ToString().ToLowerInvariant();
        return Sha(sha) ? sha : null;
    }

    public static JsonObject Situation(Context ctx,int n)
    {
        ctx.Episode=n;
        var (word,why,next)=Contracts.State(ctx,n);
        JsonObject? delivery=ReleaseFiles.Last(ctx,n);
        if (delivery?.S("step") is "verified" or "withdrawn") delivery=null;
        string? contract=null,wiring=null,approved=null,candidate=null;
        bool known=true;
        if (word is "production" or "releasing" || delivery!=null)
        {
            string stamp=Contracts.Contract(ctx,n);
            var actual=Jobs.Read(stamp);
            known=!Path.Exists(stamp) || JsonNode.DeepEquals(actual,Contracts.Identity(n));
            contract=actual?["contract"]?.ToString();
            try { Contracts.Validate(ctx,n); }
            catch (Exception ex) when (ReviewFiles.Missing(ex)) { wiring=ex.Message; }
            approved=Approved(ctx,n);
            string file=ReleaseFiles.Candidate(ctx,n);
            if (Files.Regular(file)) candidate=Files.Sha(file);
            if (delivery!=null || Path.Exists(ReleaseFiles.Record(ctx,n,"state.json")) || Path.Exists(ReleaseFiles.Approval(ctx,n)))
                word="releasing";
        }
        if (word=="released")
            try { Durable.Complete(ctx,n); }
            catch (Exception ex) when (ReviewFiles.Missing(ex))
            {
                word="releasing";
                why=$"Part {n} has a film, but its release is incomplete. {ex.Message}";
            }
        return Object(new { episode=n,state=word,why,next,contract,known,wiring,candidate,approved,delivery,
            job=Jobs.Worker ? null : Jobs.Last(ctx,n) });
    }

    public static bool Running(JsonObject now) => now["job"] is JsonObject job && job.S("state")=="running";

    public static string Reopen(JsonObject now) => now["approved"]!=null && now["delivery"]==null
        ? $" Only the owner can take an approval back. If they do, gia release {now.I("episode")} --withdraw --sha {now.S("approved")} keeps the record and reopens the film." : "";

    public static (string Command,string Why) CarryOn(JsonObject now)
    {
        int n=now.I("episode");
        if (now["delivery"] is JsonObject delivery)
        {
            if (!Sha(delivery.S("sha"))) return ("","tell the owner that the delivery record is damaged.");
            return ($"gia release {n} --sha {delivery.S("sha")}",
                $"The delivery stopped after “{delivery.S("step")}”. The same command with the same SHA-256 carries on.");
        }
        string sha=now.S("approved");
        if (!Sha(sha)) return ($"gia release {n} --status","The release has begun and no movie is approved yet.");
        if (sha!=now.S("candidate"))
        {
            string there=Sha(now.S("candidate")) ? now.S("candidate")[..12]+" is there now" : "it is gone";
            return ("",$"tell the owner that they approved {sha[..12]} and {there}."+Reopen(now));
        }
        return ($"gia release {n} --sha {sha}","The same command continues the approved release. If it refuses again, stop and tell the owner what it says.");
    }

    public static string Sentence(JsonObject now)
    {
        var parts=new List<string>();
        if (now.S("state") is "production" or "releasing")
        {
            parts.Add($"Part {now.I("episode")} is in {(now.S("state")=="releasing" ? "release" : "production")}");
            parts.Add("rules "+now.S("contract","unknown")+(now.B("known") ? "" : ", different from the ones enforced here"));
            parts.Add(Sha(now.S("candidate")) ? "movie "+now.S("candidate")[..12] : "no review movie");
            if (Sha(now.S("approved"))) parts.Add("approved "+now.S("approved")[..12]);
        }
        else parts.Add(now.S("why"));
        if (now["job"] is JsonObject job) parts.Add(Jobs.Describe(job));
        return string.Join(" • ",parts);
    }

    public static (string Command,string Note) Hint(Context ctx,int n,string text)
    {
        var entry=Repairs.Match(text).FirstOrDefault(r=>r.Key!="traceback");
        if (entry==null) return ("","");
        var advice=Advise(ctx,entry.Key,Situation(ctx,n));
        return (advice.Fixes.FirstOrDefault() ?? "",advice.Stop.Length>0 ? "Stop, "+advice.Stop : "");
    }
}
