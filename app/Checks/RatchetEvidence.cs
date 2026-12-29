using System.Text.Json.Nodes;

namespace Gia;

public static partial class Ratchet
{
    public static string Local(string path) => Files.Regular(path) ? Path.GetFullPath(path)
        : throw Failure.Refuse($"need a regular local evidence file at {path}");

    public static JsonObject Read(string path) => Evidence(() =>
        Files.Load(Local(path)) as JsonObject ?? throw Failure.Refuse($"expected an object in {path}"));

    static bool Size(JsonObject checks,string path)
    {
        long bytes = new FileInfo(path).Length;
        return bytes > 0 && checks["bytes"] is JsonValue value &&
               (value.TryGetValue<long>(out long l) && l == bytes || value.TryGetValue<int>(out int i) && i == bytes);
    }

    /// Bind the candidate, its digest sidecar and the reported path to the selected film.
    public static (JsonObject Checks,JsonObject Render) CandidateRecord(Context ctx,int n) => Evidence(() =>
    {
        Need(ctx.Episode == n && Contracts.Heading(Local(Files.Inside(ctx.Film,"card.md"))) == n,
            $"expected Part {n} in card.md");
        var checks = Read(Files.Inside(ctx.Out,"checks","checks.json"));
        var render = Read(Files.Inside(ctx.Out,"checks","render.json"));
        string path = Local(Files.Inside(ctx.Out,"candidate.mp4"));
        string sha = Files.Sha(path), name = Path.GetRelativePath(ctx.Root,path);
        Need(checks.S("sha256") == sha && Size(checks,path),"checks do not describe the current candidate");
        string sidecar = File.ReadAllText(Local(Files.Inside(ctx.Out,"candidate.sha256")));
        Need(sidecar.Split((char[]?)null,StringSplitOptions.RemoveEmptyEntries).SequenceEqual([sha,name]) &&
             checks.S("file") == name,"candidate path or sidecar mismatch");
        return (checks,render);
    });

    /// Recheck the sidecar approval and assemble only the delivery settings needed by a later verifier.
    public static JsonObject ReleaseRecord(Context ctx,int n,JsonObject verified) => Evidence(() =>
    {
        var (checks,render) = CandidateRecord(ctx,n);
        var approval = Read(Files.Inside(ctx.Out,"checks","release","approval.json"));
        Need(approval.S("candidate_sidecar_sha256") == Files.Sha(Local(Files.Inside(ctx.Out,"candidate.sha256"))),
            "approval does not match candidate sidecar");
        var summary = new JsonObject();
        foreach (string field in new[] { "movie", "frames", "internalWidth", "mapTaps", "msaa", "preset" })
            summary[field] = render[field]?.DeepClone();
        string name = Path.Combine("masters",$"part{n}.mp4");
        checks["file"] = name;
        var record = Data.Object(new { episode = n, approval, verified, checks, render = summary });
        Validate(record,n,Files.Inside(ctx.Out,"candidate.mp4"),name);
        return record;
    });

    /// A delivered film must match approval, verification and all production thresholds.
    public static JsonObject Validate(JsonObject record,int n,string path,string name,bool historical=false) => Evidence(() =>
    {
        if (record.ContainsKey("schema") || record.ContainsKey("contract"))
        {
            string hash = record.S("manifest_sha256");
            Need(record.I("schema") == 2 && JsonNode.DeepEquals(record["contract"],Contracts.Identity(n,historical))
                 && hash.Length == 64 && hash.All(char.IsAsciiHexDigitLower),
                "unsupported release evidence, use source checkout");
        }
        string sha = Files.Sha(Local(path));
        var checks = record.O("checks");
        var approval = record.O("approval");
        var verified = record.O("verified");
        Need(record.I("episode") == n && approval.I("episode") == n && verified.S("status") == "ok"
             && Size(checks,path) && checks.S("file") == name && sha == checks.S("sha256")
             && sha == verified.S("master_sha256") && sha == approval.S("approved_sha256")
             && sha == approval.S("candidate_sha256"),$"Part {n} approval, film and checks disagree");
        var (metrics,failures) = Measure(checks,record["render"].Obj(),n);
        Need(failures.Length == 0,$"Part {n} failed checks: {string.Join(", ",failures)}");
        return metrics;
    });

    /// Prefer local delivery evidence as a unit, falling back to the read-only history only when absent.
    public static JsonObject Baseline(Context ctx,int n) => Evidence(() =>
    {
        string movie = ctx.PathTo("masters",$"part{n}.mp4"), record = ctx.PathTo("masters",$"part{n}.checks.json");
        string pin = ctx.PathTo("benchmarks",$"part{n}.json"), root = ctx.Root;
        string corner = ctx.Settings.Text("paths.corner");
        bool historical = !Path.Exists(movie) && !Path.Exists(record) && n <= 56 && corner.Length > 0;
        if (historical)
        {
            root = Path.GetFullPath(corner);
            movie = Files.Inside(root,"films",$"part{n}.mp4");
            record = Files.Inside(root,"films",$"part{n}.checks.json");
            if (!Path.Exists(pin)) pin = Files.Inside(root,"benchmarks",$"part{n}.json");
        }
        if (n == 15 && !Path.Exists(record))
        {
            var benchmark = Read(pin);
            Need(benchmark.I("episode") == n && benchmark.S("sha256") == Files.Sha(Local(movie)),
                "Part 15 differs from its recorded benchmark");
            return benchmark;
        }
        var metrics = Validate(Read(record),n,movie,Path.GetRelativePath(root,movie),historical);
        if (Path.Exists(pin))
            Need(JsonNode.DeepEquals(Read(pin),metrics),$"Part {n} evidence differs from its recorded benchmark");
        return metrics;
    });

    /// Save a new benchmark once, after delivery and an explicit record request.
    public static string Save(Context ctx,int n,JsonObject record,bool dryRun=false) => Evidence(() =>
    {
        string path = ctx.PathTo("benchmarks",$"part{n}.json");
        Need(!Path.Exists(path),$"preserving existing benchmark or linked path at {path}");
        if (!dryRun)
        {
            Need(Directory.Exists(Path.GetDirectoryName(path)),"create the benchmarks directory first");
            Files.Save(path,Sorted(record)!,replace: false);
        }
        return Path.GetRelativePath(ctx.Root,path);

        static JsonNode? Sorted(JsonNode? data) => data switch
        {
            JsonObject map => new JsonObject(map.OrderBy(p => p.Key,StringComparer.Ordinal)
                .Select(p => KeyValuePair.Create(p.Key,Sorted(p.Value)))),
            JsonArray array => new JsonArray(array.Select(Sorted).ToArray()),
            _ => data?.DeepClone()
        };
    });
}
