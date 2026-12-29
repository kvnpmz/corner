using System.Text.Json.Nodes;

namespace Gia;

public static partial class Verification
{
    public static string Next(Context ctx,bool? verified=null) => Upcoming(ctx,verified).Hint;

    /// Point to the next usable command, or say whose decision is needed. Never certify a film from this hint.
    public static (string? Owner,string Hint) Upcoming(Context ctx,bool? verified=null)
    {
        int n=ctx.Episode!.Value;
        string here=$"films/{n}";
        string FileAt(string name) => Files.Inside(ctx.Film,name);
        bool Have(string name) => Files.Singular(FileAt(name));
        try { Contracts.Validate(ctx,n); }
        catch (Exception e) when (ReviewFiles.Missing(e)) { return (null,$"gia explain wiring-changed --episode {n} • {Jobs.Clip(e.Message,105)}"); }
        if (!Have("script.md")) return ("filmmaker",$"write {here}/script.md, then set actors in scene.lua and readings in voices.lua");
        var options=Voicebank.Options(ctx);
        if (!Have("out/saved-times.json"))
        {
            if (!Files.Singular(options)) return (null,$"gia build {n} voices");
            var audition=("filmmaker",$"gia direct {n} takes • audition, set pick and why, then gia build {n} approve");
            var decisions=Jobs.Read(FileAt("out/take-decisions.json"));
            if (!Have("out/approved.json") || decisions==null || decisions.S("options")!=Files.Sha(options)) return audition;
            if (Have("out/voices.json") && Jobs.Read(FileAt("out/voices.json")) is JsonObject voices)
                foreach (var (id,value) in voices.O("lines"))
                {
                    var row=value.Obj();
                    if (!JsonNode.DeepEquals(decisions.O("choices")[id],Data.Array(new[]{row["pick"],row["why"]}))) return audition;
                }
        }
        if (!Have("out/direction.json")) return ("filmmaker",$"finish the scene and mix, then gia prepare {n}");
        try
        {
            var receipt=Files.Load(FileAt("out/direction.json")).Obj();
            foreach (var (name,value) in receipt.O("inputs"))
            {
                if (name.Contains('/') && !name.StartsWith("out/") && !name.StartsWith("media/")) continue;
                if (!Have(name) || Files.Sha(FileAt(name))!=value.Str()) return (null,$"gia prepare {n} • after any new takes, audition and lock them first");
            }
            if (!Have("out/prepared.json") || !JsonNode.DeepEquals(Directed.Binding(ctx),Files.Load(FileAt("out/prepared.json"))))
                return (null,$"gia prepare {n}");
        }
        catch (Exception ex) when (ReviewFiles.Missing(ex)) { return (null,$"gia prepare {n} • after any new takes, audition and lock them first"); }
        if (!Have("set.lua")) return ("filmmaker",$"write {here}/set.lua with the ready-made stage, see gia help helpers, then rehearse one shot");
        string early="out/work/early/night/workprint.mp4";
        if (!Have(early)) return (null,$"gia build {n} workprint");
        if (!Have("out/candidate.mp4")) return ("filmmaker",$"review the early cut {here}/{early}, then gia prepare {n} --candidate");
        string sha;
        string[] missing;
        try
        {
            var report=Files.Load(FileAt("out/checks/render.json")).Obj();
            var prepared=Files.Load(FileAt("out/prepared.json")).Obj();
            if (report.S("direction")!=prepared.S("direction") || report.S("audio")!=prepared.S("mix"))
                return (null,$"gia prepare {n} --candidate • the movie is older than the prepared film");
            sha=report.S("movie");
            if (!Have("out/candidate.sha256") || File.ReadAllText(FileAt("out/candidate.sha256")).Trim()!=$"{sha}  {here}/out/candidate.mp4" ||
                sha!=Files.Sha(FileAt("out/candidate.mp4")))
                return (null,$"gia prepare {n} --candidate • the movie has not passed every check, fix what failed first");
            if (verified==false || (verified==null ? Proof(ctx) : Jobs.Read(FileAt("out/checks/evidence-index.json")))?.S("sha256")!=sha)
                return (null,$"gia verify {n} • evidence missing or stale");
            missing=Packet.Problems(ctx,n,sha).Select(p=>p.Key).ToArray();
        }
        catch (Exception ex) when (ReviewFiles.Missing(ex)) { return (null,$"gia verify {n} • evidence missing or stale"); }
        if (missing.Contains("packet-stale")) return (null,$"gia evidence {n} --packet • write the review packet for this movie");
        var steps=new List<string>();
        if (missing.Contains("notes-missing")) steps.Add($"watch {here}/out/candidate.mp4 and write what you saw and heard under its heading in {here}/notes.md");
        if (missing.Contains("card-unfinished")) steps.Add($"finish {here}/card.md");
        string gate=$"gia gate {n} --sha {sha}";
        if (steps.Count>0) return ("filmmaker",string.Join(", ",steps)+", then "+gate);
        return ("owner",gate+" • then show the owner the movie and wait");
    }
}
