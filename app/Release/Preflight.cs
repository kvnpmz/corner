using System.Text.Json.Nodes;
using static Gia.ReleaseFiles;

namespace Gia;

/// Predict the release checks from existing evidence without rebuilding, approving or writing anything.
public static class Preflight
{
    public static IReadOnlyList<string> Probes { get; } = ["state","lock","wrapper","candidate","direction","master","config","engine",
        "checker","reviews","delivery","sources","production","review"];
    static readonly HashSet<string> Wrappers = ["contract-unknown","managed-changed","wiring-changed","linked-file",
        "starter-missing","source-refused","install-interrupted"];

    public static JsonObject Leading(JsonObject[] failures) =>
        failures.FirstOrDefault(f => Wrappers.Contains(f.S("key"))) ??
        failures.FirstOrDefault(f => f.S("key") is "uncommitted-shared" or "changed-after-approval") ?? failures[0];

    static void Direction(Context ctx,int n,string? movie)
    {
        var receipt = Ratchet.Read(Work(ctx,n,"direction.json"));
        var prepared = Ratchet.Read(Work(ctx,n,"prepared.json"));
        Repository.Insist(JsonNode.DeepEquals(prepared,Directed.Binding(ctx)),"preparation changed");
        if (movie != null)
        {
            var report = Ratchet.Read(Work(ctx,n,"checks/render.json"));
            int frames = Ratchet.Read(Work(ctx,n,"shots.json")).I("frames");
            Repository.Insist(report.S("movie") == movie && report.S("direction") == prepared.S("direction") &&
                report.S("audio") == prepared.S("mix") && report.I("frames") == frames,
                "render predates the current edit or mix");
            Movie.CheckPipeline(report.O("pipeline"),frames);
        }
        var hashes = Inputs.Fingerprint(ctx);
        Repository.Insist(JsonNode.DeepEquals(hashes,receipt["inputs"]),"the set or contents of the inputs changed");
        Inputs.Verify(ctx,receipt);
        foreach (var (name,hash) in receipt.O("outputs"))
            Repository.Insist(Files.Sha(Ratchet.Local(Local(ctx.Out,name))) == hash.Str(),name+" changed");
    }

    public static JsonObject Run(Context ctx,int n,string? sha=null,string[]? probes=null,string[]? skip=null)
    {
        ctx.Episode = n;
        string? named = string.IsNullOrWhiteSpace(sha) ? null : sha.Trim().ToLowerInvariant();
        string? movie = null,sidecar = null,approved = null,next = null;
        var findings = new List<JsonObject>();
        var seen = new List<string>();
        var notes = new List<string>();
        (string Name,bool Missing,bool Required)[]? reviews=null;
        var facts = new JsonObject();
        var now = Recovery.Situation(ctx,n);
        string stage = "pre-approval";
        string? Current() => named ?? approved ?? sidecar ?? movie;
        bool Failed(string key) => findings.Any(item => item.S("key") == key && item.S("level") == "fail");
        bool Blocked() => findings.Any(item => Wrappers.Contains(item.S("key")));
        void Add(string key,string message,string[]? fixes=null,string level="fail")
        {
            var finding = Data.Object(new { key,level,message });
            var advice = Recovery.Advise(ctx,key,now,fixes,true);
            if (advice.Fixes.Length != 0) finding["fixes"] = Data.Array(advice.Fixes);
            if (advice.Note.Length > 0) finding["note"] = advice.Note;
            if (advice.Stop.Length > 0) finding["stop"] = advice.Stop;
            findings.Add(finding);
        }
        JsonObject Report()
        {
            int failures = findings.Count(p => p.S("level") == "fail");
            facts["stage"] = stage;
            facts["next_step"] = next;
            return Data.Object(new { episode = n,ok = failures == 0,stage,next_step = next,sha = Current(),failures,
                warnings = findings.Count-failures,findings,@checked = seen,notes,facts });
        }
        if (File.Exists(Master(ctx,n)))
        {
            facts["release_steps_ok"] = new JsonArray();
            try { Durable.Complete(ctx,n); stage = "released"; }
            catch (Exception error) when (ReviewFiles.Missing(error))
            {
                stage = "releasing";
                Add("delivery-incomplete",error.Message);
            }
            return Report();
        }
        if (now.S("state") == "free")
            throw Failure.Refuse($"Part {n} is free, so there is nothing to release",now.S("next"));
        var state = ReleaseSteps.Read(ctx,n);
        string[] done = [..ReleaseSteps.Order.Where(s => state.O("steps").O(s).S("status") == "ok")];
        approved = Recovery.Approved(ctx,n);
        next = ReleaseSteps.Order.FirstOrDefault(s => !done.Contains(s));
        if (done.Length != 0) stage = "releasing";
        facts["release_steps_ok"] = Data.Array(done);
        seen.Add("state");
        if (next == null)
        {
            Add("delivery-incomplete","The release record is complete but the master is missing");
            return Report();
        }
        if (!Directory.Exists(ctx.Film))
        {
            Add("episode-missing",$"films/{n}/ does not exist");
            return Report();
        }
        void CandidateInfo()
        {
            string path = Candidate(ctx,n),sum = Sidecar(ctx,n),expected = Relative(ctx,path);
            bool film = Files.Regular(path),side = Files.Regular(sum);
            if (!film && !side)
            {
                Add("candidate-missing",expected+" and candidate.sha256 are missing (no candidate yet)");
                return;
            }
            if (!film) Add("candidate-missing",expected+" is missing");
            else facts["candidate_sha256"] = movie = Files.Sha(path);
            if (!side)
            {
                Add("sidecar-missing","missing "+Relative(ctx,sum));
                return;
            }
            string text = File.ReadAllText(sum).TrimEnd('\r','\n');
            var words = text.Split((char[]?)null,StringSplitOptions.RemoveEmptyEntries);
            if (words.Length > 0 && Recovery.Sha(words[0])) sidecar = words[0];
            facts["sidecar_sha256"] = sidecar;
            if (sidecar == null || !sidecar.All(char.IsAsciiHexDigitLower) || text != sidecar+"  "+expected)
            {
                Add("sidecar-format",$"candidate.sha256 must read \"<64 hex>  {expected}\"");
                if (movie == null || sidecar != movie) return;
            }
            if (movie != null && sidecar != null && movie != sidecar)
            {
                Add("sidecar-stale",$"candidate hashes to {movie[..12]}, sidecar says {sidecar[..12]}");
                return;
            }
            string? current = movie ?? sidecar;
            if (named != null && !Recovery.Sha(named)) Add("sha-format","--sha must be exactly 64 hex characters");
            else if (named != null && current != null && named != current)
                Add("sha-mismatch",$"named SHA {named[..12]} does not match {expected} ({current[..12]})");
            if (approved != null && current != null && approved != current)
                Add("approval-stale",$"release approved {approved[..12]} but the candidate is now {current[..12]}");
        }
        void Engine()
        {
            string path = Work(ctx,n,"checks/candidate-engine.json");
            var tree = RenderCut.Hashes(ctx);
            facts["engine_files"] = tree.Count;
            if (!File.Exists(path))
            {
                if (File.Exists(Candidate(ctx,n))) Add("engine-unrecorded","candidate-engine.json is missing",level:"warn");
                return;
            }
            var recorded = Ratchet.Read(path);
            var changed = recorded.Keys().Union(tree.Keys()).Where(k => !JsonNode.DeepEquals(recorded[k],tree[k]))
                .Order(StringComparer.Ordinal).ToArray();
            if (changed.Length == 0) return;
            string label = string.Join(", ",changed.Take(4).Select(s => s+(!recorded.ContainsKey(s) ? " added" :
                !tree.ContainsKey(s) ? " removed" : " changed")));
            Add("engine-stale",$"{changed.Length} engine source files changed after the candidate: {label}");
        }
        var wanted = (probes ?? Probes).Except(skip ?? []).ToList();
        if (!wanted.Contains("config") && wanted.Any(s => s is "checker" or "reviews")) wanted.Insert(0,"config");
        if (!wanted.Contains("candidate") && Files.Regular(Sidecar(ctx,n)))
        {
            string? candidate = File.ReadAllText(Sidecar(ctx,n)).Split(' ').FirstOrDefault();
            if (Recovery.Sha(candidate)) sidecar = candidate;
        }
        foreach (string probe in wanted.Where(s => s != "state"))
        {
            try
            {
                switch (probe)
                {
                    case "lock":
                        if (Recovery.Running(now)) Add("job-running",Jobs.Describe(now.O("job")),level:"warn");
                        break;
                    case "wrapper":
                        if (Recovery.Trouble(now) is string key && Wrappers.Contains(key)) Add(key,now.S("wiring"));
                        else if (now["wiring"] != null) Add("wiring-changed",now.S("wiring"));
                        break;
                    case "candidate": CandidateInfo(); break;
                    case "direction":
                        if (!Blocked() && (!wanted.Contains("candidate") || movie != null && movie == sidecar) &&
                            (File.Exists(Work(ctx,n,"direction.json")) || movie != null)) Direction(ctx,n,movie);
                        break;
                    case "master":
                        string path=Master(ctx,n);
                        if (Directory.Exists(path)) Add("master-conflict",$"{Relative(ctx,path)} already exists as a folder");
                        else if (File.Exists(path))
                        {
                            string actual=Files.Sha(Ratchet.Local(path));
                            string? expected=done.Contains("promote") ? approved : Current();
                            if (expected!=null && actual!=expected)
                                Add("master-conflict",$"{Relative(ctx,path)} already exists with {actual[..12]}, not the approved {expected[..Math.Min(12,expected.Length)]}");
                            else notes.Add($"master {Relative(ctx,path)} present ({actual[..12]})");
                        }
                        break;
                    case "config":
                        facts["contract"] = Contracts.Current;
                        reviews=Verification.Extra(ctx).ToArray();
                        break;
                    case "engine": Engine(); break;
                    case "checker":
                        facts["checker"] = typeof(VideoCheck).FullName;
                        if (!Parts.Checks.ContainsKey("video-normal") || !Parts.Checks.ContainsKey("video-deep"))
                            Add("checker-missing","The normal and deep scene checks must both be registered");
                        break;
                    case "reviews":
                        foreach (var extra in reviews ?? [])
                            if (extra.Missing && extra.Required) Add("review-missing",$"Restore checks.review_{extra.Name} in checks.lua");
                        break;
                    case "delivery":
                        foreach (string target in new[] { Finished(ctx,n),Master(ctx,n,".md"),Master(ctx,n,".checks.json") })
                            if (Path.Exists(target)) { Add("delivery-exists","delivery target already exists: "+target); break; }
                        if (Durable.Homes(ctx,n) is string trouble) Add("no-place",trouble);
                        break;
                    case "sources":
                        if (!Blocked() && (!wanted.Contains("candidate") || movie != null))
                        {
                            string? commit = Path.Exists(Approval(ctx,n)) ? Ratchet.Read(Approval(ctx,n)).S("commit") :
                                done.Contains("approve") ? state.O("steps").O("approve").S("commit") : null;
                            Repository.Revision(ctx,n,commit);
                        }
                        break;
                    case "production":
                        if (movie != null && !Blocked()) Verification.Proof(ctx);
                        break;
                    case "review":
                        if (done.Contains("approve") || movie == null || Blocked() || Failed("production-stale") ||
                            Failed("sidecar-stale") || Failed("sidecar-missing")) break;
                        foreach (var (problem,message) in Packet.Problems(ctx,n,movie)) Add(problem,message);
                        break;
                    default: throw Failure.Usage("unknown preflight probe "+probe);
                }
            }
            catch (Exception error) when (ReviewFiles.Missing(error))
            {
                string message = error.Message;
                string key = probe switch
                {
                    "config" => "config-toml",
                    "direction" => "direction-stale",
                    "engine" => message.Contains("link",StringComparison.OrdinalIgnoreCase) ? "engine-symlink" : "engine-unrecorded",
                    "sources" when approved != null => "changed-after-approval",
                    "sources" when message.StartsWith("shared files",StringComparison.Ordinal) => "uncommitted-shared",
                    "sources" => "uncommitted-own",
                    "production" => "production-stale",
                    _ => "preflight-error"
                };
                Add(key,key == "direction-stale" ? "candidate directions need attention: "+message : message,
                    key == "direction-stale" && movie != null ? [$"gia prepare {n} --candidate"] : null);
            }
            seen.Add(probe);
        }
        return Report();
    }
}
