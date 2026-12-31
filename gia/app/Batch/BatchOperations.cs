using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

/// Fold measured job intervals into the existing ten-film record. Missing observations stay null.
public static class BatchOperations
{
    public static long Bytes(Context ctx,int[] parts,string? subfolder=null)
    {
        var disk=new Storage(ctx);
        HashSet<(ulong,ulong)> seen=[];
        return parts.Sum(n=>disk.Measure(subfolder==null ? ReleaseFiles.Part(ctx,n) : ReleaseFiles.Work(ctx,n,subfolder),seen).allocated);
    }

    static double Time(string stamp) => BatchStore.When(stamp).ToUnixTimeMilliseconds()/1000.0;

    public static JsonObject Measure(Context ctx,JsonObject batch)
    {
        int[] parts=BatchPlans.Parse(batch.S("name"));
        double start=Time(batch.S("prepared")),end=Time(batch.S("finished_at"));
        var jobs=new List<AuditJob>();
        int covered=0;
        foreach (int n in parts)
        {
            var part=Audit.Logged(ReleaseFiles.Work(ctx,n,".")).Where(j=>j.Measured && j.A>=start &&
                j.B<=end+1 && j.A<=j.Start && j.Start<=j.B && j.Queued>=0 && j.Secs>=0).ToArray();
            if (part.Length>0) covered++;
            jobs.AddRange(part);
        }
        var activity=jobs.SelectMany(j=>j.Activity.OfType<JsonObject>()).ToArray();
        var draws=activity.Where(a=>a.S("stage")=="picture" && a["seconds"].IsNumber()).ToArray();
        var frames=draws.Where(a=>a.S("decision")=="render").ToArray();
        var checks=activity.Where(a=>a.S("stage")=="verification" && a["seconds"].IsNumber()).ToArray();
        var caches=activity.Where(a=>a.S("stage")=="cache" && a["hits"].IsInt() && a["misses"].IsInt()).ToArray();
        int repeats=frames.Where(a=>a.S("mode")=="candidate" && a.S("sha").Length==64)
            .GroupBy(a=>(a.I("episode"),a.S("sha"))).Sum(g=>g.Count()-1);
        long used=Bytes(ctx,parts);
        return Object(new {
            schema=1,parts=parts.Length,covered,jobs=jobs.Count,elapsed_seconds=end-start,
            active_job_seconds=jobs.Count==0 ? (double?)null : Audit.Clock(jobs.Select(j=>(j.Start,j.B))),
            queue_job_seconds=jobs.Count==0 ? (double?)null : jobs.Sum(j=>j.Queued+j.NestedWait),
            failed_jobs=jobs.Count==0 ? (int?)null : jobs.Count(j=>!j.Ok),
            picture_events=draws.Length,
            render_encode_seconds=draws.Length==0 ? (double?)null : frames.Sum(a=>a.N("seconds")),
            remix_seconds=draws.Length==0 ? (double?)null : draws.Where(a=>a.S("decision")=="remix").Sum(a=>a.N("seconds")),
            reused_pictures=draws.Length==0 ? (int?)null : draws.Length-frames.Length,
            rendered_pictures=draws.Length==0 ? (int?)null : frames.Length,
            repeated_candidates=draws.Length==0 ? (int?)null : repeats,
            verification_seconds=checks.Length==0 ? (double?)null : checks.Sum(a=>a.N("seconds")),
            checks_reused=checks.Length==0 ? (int?)null : checks.Sum(a=>a.I("reused")),
            cache_hits=caches.Length==0 ? (int?)null : caches.Sum(a=>a.I("hits")),
            cache_misses=caches.Length==0 ? (int?)null : caches.Sum(a=>a.I("misses")),
            film_bytes=used,film_growth_bytes=batch["initial_bytes"]?.IsNumber()==true ? used-batch.N("initial_bytes") : (double?)null,
            sampled_peak_work_bytes=batch["peak_work_bytes"],tokens=(long?)null,credits=(double?)null,cost=(double?)null,
            reclaimed_bytes=(long?)null,human_interventions=(int?)null,
            scope="Observed jobs only. Active time merges overlaps. Queue, render including encode and verification sum job seconds. Work samples exclude files between polls."
        });
    }

    public static string[] Advice(JsonObject current,JsonObject? previous,int retries)
    {
        List<string> notes=[];
        if (current["repeated_candidates"].IsInt() && current.I("repeated_candidates")>0)
            notes.Add($"Check identical candidate renders before another rebuild. {current.I("repeated_candidates")} repeated byte hashes.");
        if (current["queue_job_seconds"].IsNumber() && current.N("queue_job_seconds")>60 && current.I("jobs")>=2)
            notes.Add($"Review slot contention before increasing concurrency. {current.N("queue_job_seconds"):F0} queued job seconds.");
        if (retries>1) notes.Add($"Review the failed session steps before the next batch. {retries} retries.");
        if (previous!=null && current.I("schema")==1 && previous.I("schema")==1 && previous.I("parts")==current.I("parts") &&
            current.I("covered")==current.I("parts") && previous.I("covered")==previous.I("parts") &&
            previous["queue_job_seconds"].IsNumber() && current["queue_job_seconds"].IsNumber())
            notes.Add($"Change in recorded queue time from the prior batch of the same size • {current.N("queue_job_seconds")-previous.N("queue_job_seconds"):+0.0;-0.0;0} job seconds.");
        return notes.ToArray();
    }

    public static IEnumerable<string> Summary(JsonObject audit)
    {
        if (audit["operations"] is not JsonObject data) yield break;
        string Read(string key) => data[key].IsNumber() ? data.N(key).ToString("0.##") : "unavailable";
        yield return "## Production measurements";
        yield return "";
        yield return $"* {Read("elapsed_seconds")} elapsed seconds. {Read("covered")} films with job records. Active seconds {Read("active_job_seconds")}, queued job seconds {Read("queue_job_seconds")}.";
        yield return $"* Seconds drawing and encoding {Read("render_encode_seconds")}, remixing {Read("remix_seconds")}, verifying {Read("verification_seconds")}.";
        yield return $"* Picture passes reused {Read("reused_pictures")}, drawn {Read("rendered_pictures")}. Checks reused {Read("checks_reused")}. Measurement cache hits {Read("cache_hits")}, misses {Read("cache_misses")}.";
        yield return $"* Film growth in bytes {Read("film_growth_bytes")}. Sampled peak under out/work in bytes {Read("sampled_peak_work_bytes")}.";
        yield return $"* {audit.A("sessions").Count} film sessions, {audit.I("retries")} retries, {audit.I("owner_notes")} revision notes. Failed jobs {Read("failed_jobs")}.";
        yield return "* Tokens, credits, cost, total human interventions and reclaimed space unavailable. "+data.S("scope");
        foreach (var note in audit.A("operational_advice").Strings()) yield return "* "+note;
        yield return "";
    }
}
