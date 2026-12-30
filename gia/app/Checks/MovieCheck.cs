using System.Diagnostics;
using System.Runtime.ExceptionServices;
using System.Text.Json.Nodes;

namespace Gia;

/// Verify the delivered edit, video clock, decoded pictures and encoded sound in fixed reporting order.
public static partial class MovieCheck
{
    const string Levels = "Loudness or peak headroom", Delay = "PCM to AAC synchronization";

    /// Inspect each measurement independently so that one failure cannot obscure another.
    public static string[] Failures(JsonObject results)
    {
        var reasons = new List<string>();
        if (LevelIssues(results["integrated_LUFS"].Num(),results["true_peak_dBTP"].Num()).Length > 0) reasons.Add(Levels);
        if (results["sync_windows"].Arr().Select(Data.Obj).Any(w =>
            Math.Abs((long)w["delay_samples"].Int()) > 1 || w["correlation"].Num() < .90)) reasons.Add(Delay);
        reasons.AddRange(Ratchet.Flags.Where(key => results[key].Arr().Count > 0));
        return reasons.ToArray();
    }

    static int Readers()
    {
        string? setting = Environment.GetEnvironmentVariable("GIA_CHECK_READERS");
        if (string.IsNullOrEmpty(setting)) return 1;
        if (int.TryParse(setting,out int readers) && readers is >= 1 and <= 4) return readers;
        throw Failure.Usage("GIA_CHECK_READERS must be an integer from 1 to 4");
    }

    internal static (JsonObject Results,ReviewScan Seen) Read(MovieCheckInput input)
    {
        var results = Editorial(input);
        JsonObject container = [], audio = [], sound = [];
        string[] hashes = [];
        ReviewScan? seen = null;
        Action[] jobs =
        [
            () => container = Streams(input),
            () => (hashes,audio) = Decode(input),
            () => sound = Sync(input),
            () => { seen = Review.Scan(input); Review.Pages(input,seen); }
        ];
        int readers = Readers();
        if (readers == 1)
            foreach (var job in jobs) job();
        else
        {
            var errors = new ExceptionDispatchInfo?[jobs.Length];
            Parallel.For(0,jobs.Length,new ParallelOptions { MaxDegreeOfParallelism = readers,CancellationToken = input.Cancel },i =>
            {
                try { jobs[i](); }
                catch (Exception ex) { errors[i] = ExceptionDispatchInfo.Capture(ex); }
            });
            foreach (var error in errors) error?.Throw();
        }
        input.Cancel.ThrowIfCancellationRequested();
        return (results.Merge(container).Merge(audio).Merge(sound).Merge(Picture(input,seen!,hashes)),seen!);
    }

    internal static JsonObject Finish(MovieCheckInput input,JsonObject results,TimeSpan elapsed)
    {
        string[] failures = Failures(results);
        results["status"] = failures.Length == 0 ? "pass" : "fail";
        results["failures"] = Data.Array(failures);
        results["verification_seconds"] = Math.Round(elapsed.TotalSeconds,2);
        input.Cancel.ThrowIfCancellationRequested();
        string path = input.Output("checks.json");
        Files.Save(path,results);
        foreach (string key in new[] { "status","frames","integrated_LUFS","true_peak_dBTP",
                     "pcm_to_aac_delay_samples","noncut_extrema_frame_value","verification_seconds" })
            input.Log($"{key} {(results[key].IsString() ? results[key].Str() : results[key]?.ToJsonString(Files.Json))}");
        foreach (string reason in failures)
        {
            string detail = reason switch
            {
                Levels => $"{results.N("integrated_LUFS")} LUFS (-16.5 to -13.8), {results.N("true_peak_dBTP")} dBTP (max -1)",
                Delay => results.A("sync_windows").ToJsonString(Files.Json),
                _ => Pictured(input.Context.Episode!.Value,input.Count,reason,results.A(reason),input.Draft ? input.Name : null)
            };
            input.Log($"FAIL {reason} {detail}");
        }
        if (failures.Length != 0) throw new Failure($"Inspect {path} for {string.Join(", ",failures)}");
        return results;
    }

    /// Replace the incomplete record only after every reading and diagnostic has finished.
    public static JsonObject Verify(Context ctx,string path,bool draft=false,string? destination=null,
        Action<string>? log=null,CancellationToken cancel=default)
    {
        var clock = Stopwatch.StartNew();
        string folder = MovieCheckInput.Destination(ctx,destination);
        string source = ctx.PathTo(path), report = Files.Inside(folder,"checks.json");
        Need(report != source,"The checks report cannot replace the movie");
        Files.Save(report,new { status = "incomplete",file = Path.GetRelativePath(ctx.Root,source) });
        var input = new MovieCheckInput(ctx,source,draft,folder,log,cancel);
        var (results,_) = Read(input);
        return Finish(input,results,clock.Elapsed);
    }
}
