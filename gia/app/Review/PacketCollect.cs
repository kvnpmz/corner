using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Packet
{
    static JsonObject Comparison(Context ctx,int n,JsonObject current)
    {
        try
        {
            var (baseline,facts) = Ratchet.Comparison(ctx,n);
            return baseline == null ? facts : facts.Merge(Object(new {difference=Ratchet.Difference(current,baseline)}));
        }
        catch (Exception e) when (ReviewFiles.Missing(e))
        {
            return Object(new {part=(int?)null,why="the comparison failed, "+e.Message,passed_over=new JsonArray()});
        }
    }

    static JsonObject? Previous(Context ctx,string sha)
    {
        try
        {
            string movie = Candidate(ctx);
            string? old = Previews.Earlier(ctx.Out,sha,movie);
            if (old == null) return null;
            var board = Ratchet.Read(Files.Inside(ctx.Out,"shots.json"));
            string before = Files.Sha(old);
            var found = Previews.Changes(movie,sha,old,before,Previews.Shots(board),board.I("frames"),
                Files.Inside(ctx.Out,"cache","review"));
            if (before != Files.Sha(old)) throw Failure.Refuse("The earlier cut changed during review.");
            found.Remove("hash_lists_reused");
            return Object(new {path=Rel(ctx,old),sha256=before}).Merge(found);
        }
        catch (Exception e) when (ReviewFiles.Missing(e)) { return Object(new {unknown=e.Message[..Math.Min(200,e.Message.Length)]}); }
    }

    static JsonArray Sights(JsonArray samples)
    {
        var rows = new Dictionary<(string,string),JsonObject>();
        foreach (var s in samples.Select(Data.Obj))
        {
            string actor = s.S("actor"),at = s.S("at");
            if (!rows.TryGetValue((actor,at),out var row))
                rows[(actor,at)] = row = Object(new {actor,at,frames=new JsonArray(),worst=0,limit=s.N("limit")});
            row.A("frames").Add(s.I("frame"));
            row["worst"] = Math.Round(Math.Max(row.N("worst"),s.N("angle")),1);
            row["limit"] = Math.Max(row.N("limit"),s.N("limit"));
        }
        return Data.Array(rows.Values);
    }

    static JsonObject Coverage(Context ctx)
    {
        JsonObject Report(string key) => Ratchet.Read(ReviewFiles.Check(ctx,key+".json"));
        var checks = Report("checks");
        var match = Report("matched");
        var eyes = Report("eyes");
        var acting = Report("performance");
        var clearance = Report("clearance");
        var lips = acting["lines"] as JsonObject ?? [];
        var left = clearance["skipped"] as JsonObject ?? [];
        var seen = clearance["visible"] as JsonObject ?? [];
        var watched = eyes["watched"] as JsonObject ?? [];
        var behind = acting["covered"] as JsonArray ?? [];
        return Object(new
        {
            matched = match["frames"].Obj().Keys().Select(int.Parse).Order(),
            held = checks["intentional_holds"] as JsonArray ?? [],
            still = match["still"] as JsonArray ?? [],
            poses = Report("poses/validation")["poses"].Int(),
            eyes = (eyes["measurements"] as JsonObject ?? []).Select(p => new {shot=p.Key,who=watched[p.Key],frames=p.Value.Arr().Count}),
            unwatched_eyes = eyes["unwatched"] as JsonObject ?? [],
            lips = lips.ToDictionary(p => p.Key,p => p.Value.Obj()["samples"].Int()),
            unseen_faces = acting["hidden"] as JsonObject ?? [],
            covered_lips = behind,covered_eyes=eyes["covered"] as JsonArray ?? [],
            offscreen_lines = (checks["offscreen_lines"] as JsonArray ?? []).Strings().Where(k => !lips.ContainsKey(k) && !behind.Strings().Contains(k)),
            subtitles = Report("subtitles")["cues"].Arr().Count,
            sights = Sights(Report("sightlines")["samples"] as JsonArray ?? []),
            clearance = new
            {
                frames=clearance.I("frames"),floor=clearance["floor"],
                figures=(clearance["figures"] as JsonObject ?? []).ToDictionary(p => p.Key,p => p.Value.Obj()["on"].Arr()),
                pairs=clearance["declared"] as JsonArray ?? [],
                not_measured=left.Where(p => seen.ContainsKey(p.Key)).ToDictionary(p => p.Key,p => p.Value)
            }
        });
    }

    public static JsonObject Write(Context ctx,int n,JsonObject? index = null)
    {
        using var claim = Locks.Take(ctx,"packet-"+n,wait:-1);
        Writable(ctx,n);
        var data = Collect(ctx,n,index ?? Verification.Proof(ctx));
        string reference=Files.Inside(ctx.Out,"batch-reference.json");
        if (Files.Regular(reference)) data["batch_reference"]=Files.Load(reference);
        Store(ctx,data);
        OpenNotes(ctx,data.O("candidate").S("sha256"));
        return data;
    }

    static JsonObject History(Context ctx,JsonObject index)
    {
        var rows = Attempts.Rounds(ctx);
        var now = Attempts.Sweep(ctx);
        return Object(new {rounds=rows.Count,settled=rows.Count > 0 && now != null ? Attempts.Settled(rows,index,now) : []});
    }

    static JsonObject Collect(Context ctx,int n,JsonObject index)
    {
        var (checks,render) = Ratchet.CandidateRecord(ctx,n);
        var (measured,_) = Ratchet.Measure(checks,render,n);
        string sha = measured.S("sha256"),movie = Candidate(ctx);
        if (index.S("sha256") != sha) throw Failure.Refuse("the evidence belongs to another movie");
        var proof = Evidence(ctx);
        var plan = Verification.Plan(ctx,["standard","episode","release"])["steps"].Arr().Select(Data.Obj);
        var speech = Ratchet.Read(ReviewFiles.Check(ctx,"audio-review.json"));
        int frames = measured.I("frames");
        string[] properties = ["LUFS","dBTP","max_lag_samples","min_correlation"];
        string[] flags = ["id","text","heard","reasons"];
        return Object(new
        {
            packet=1,episode=n,title=Card.Read(ctx,File.ReadAllText(Files.Inside(ctx.Film,"card.md")),n).Title,
            candidate = new {path=Rel(ctx,movie),sha256=sha,bytes=new FileInfo(movie).Length,frames,
                seconds=Math.Round(measured.N("seconds"),3),shots=measured.I("shots"),lines=measured.I("lines")},
            evidence = proof.Merge(Object(new {verified=index["verified"],passed=index["passed"].Arr(),
                skipped=plan.Where(s => s.S("skip").Length > 0).ToDictionary(s => s.S("name"),s => s.S("skip")),own=Verification.Own(ctx)})),
            measurements=properties.ToDictionary(k => k,k => measured[k]), warnings=index["warnings"] as JsonArray ?? [],
            speech=Dialogue.Flagged(speech,frames).Select(row => flags.ToDictionary(k => k,k => row[k])),
            comparison=Comparison(ctx,n,measured),previous=Previous(ctx,sha),coverage=Coverage(ctx),
            listening=ListeningRecord(ctx,sha),history=History(ctx,index)
        });
    }
}
