using System.Text.Json.Nodes;
using static Gia.ReleaseFiles;
using static Gia.Repository;

namespace Gia;

public static class Release
{
    /// Report release readiness and the next safe action without changing the film.
    public static Result Preflight(Context ctx,int n,string? sha=null)
    {
        var report = Gia.Preflight.Run(ctx,n,sha);
        var result = new Result { Episode = n };
        result.Data["preflight"] = report;
        if (report.S("stage") == "released")
        {
            result.Extra["preflight"] = "released";
            return result.Note($"preflight part {n}: already released").Suggest($"gia status {n} --brief");
        }
        var now = Recovery.Situation(ctx,n);
        var findings = report.A("findings").Select(Data.Obj).ToArray();
        var failures = findings.Where(f => f.S("level") == "fail").ToArray();
        int warnings = findings.Length-failures.Length;
        result.Code = failures.Length > 0 ? 1 : 0;
        result.Extra["preflight"] = result.Code == 0 ? "ok" : "fail";
        result.Extra["failures"] = failures.Length;
        result.Extra["warnings"] = warnings;
        result.Errors.AddRange(failures.Select(f => f.S("key")+": "+f.S("message")));
        var bits = new List<string>();
        string candidate = report.O("facts").S("candidate_sha256");
        if (candidate.Length >= 12) bits.Add("candidate "+candidate[..12]);
        if (report.S("stage") == "releasing") bits.Add("next step "+report.S("next_step"));
        string label = bits.Count > 0 ? " ("+string.Join(", ",bits)+")" : "";
        string verdict = result.Code == 0 ? "ok" : "FAIL";
        result.Note($"preflight part {n} {verdict}: {failures.Length} problems, {warnings} warnings, {report.A("checked").Count} probes{label}");
        var shown = new HashSet<string>();
        int budget = ctx.Settings.Number("limits.output_lines",15)-2;
        void Show(string text) { if (result.Summary.Count < budget) result.Note(text); }
        foreach (var item in findings.OrderBy(i => i.S("level")))
        {
            Show($"{item.S("level").ToUpperInvariant()} {item.S("key")}: {item.S("message")}");
            foreach (string fix in item.A("fixes").Strings())
                if (shown.Add(fix)) Show("  fix: "+fix);
            if (item.A("fixes").Count > 0) continue;
            if (item["stop"] != null) Show("  stop: "+item.S("stop").Split(". ")[0]);
            if (item["note"] != null) Show("  note: "+item.S("note"));
        }
        string command = "",next;
        JsonObject? first = failures.Length == 0 ? null : Gia.Preflight.Leading(failures);
        if (Recovery.Running(now))
        {
            command = now.O("job").S("command");
            next = command+" • "+Jobs.Describe(now.O("job"));
        }
        else if (now.S("state") == "releasing")
        {
            var (resume,why) = Recovery.CarryOn(now);
            string reason = first?.S("stop") ?? "";
            if (reason.Length == 0) command = resume;
            next = command.Length > 0 ? command : "stop, "+(reason.Length > 0 ? reason : why);
        }
        else if (first != null)
        {
            if (first["stop"] != null) next = "stop, "+first.S("stop");
            else
            {
                command = first.A("fixes").Strings().FirstOrDefault() ?? $"gia explain {first.S("key")} --episode {n}";
                next = command+$", then gia release {n} --preflight";
            }
        }
        else next = command = report["sha"] != null ? $"gia gate {n} --sha {report.S("sha")}" : $"gia prepare {n} --candidate";
        if (command.Length != 0) result.Next.Add(command);
        return result.Note("NEXT "+next);
    }

    /// Inspect the current operation, including an interrupted delivery or detached worker.
    public static Result Status(Context ctx,int n)
    {
        var state = ReleaseSteps.Read(ctx,n);
        var steps = state.O("steps");
        string? next = ReleaseSteps.Order.FirstOrDefault(s => steps.O(s).S("status") != "ok");
        var last = Last(ctx,n);
        bool interrupted = last != null && last.S("step") is not ("verified" or "withdrawn");
        bool running = Locks.Held(ctx,Locks.FilmKey(n),out string holder);
        bool complete = !interrupted && (Path.Exists(Master(ctx,n)) || !Directory.Exists(ctx.Film) && File.Exists(Contracts.Master(ctx,n)));
        if (complete)
        {
            Durable.Complete(ctx,n);
            next = null;
        }
        else if (interrupted) next = "deliver";
        else if (next == null) throw Failure.Refuse("release says complete but the master is missing");
        else Contracts.Validate(ctx,n);
        string token = running ? "running" : complete ? "released" : "incomplete";
        var result = new Result { Episode = n,Token = token };
        result.Note($"STATUS part {n} {token}"+(running ? " pid "+holder : ""));
        result.Data["next_step"] = next;
        result.Data["step"] = next;
        result.Data["running"] = running ? new { pid = int.TryParse(holder,out int pid) ? pid : 0 } : null;
        result.Data["steps"] = steps;
        result.Data["state"] = Relative(ctx,Record(ctx,n,"state.json"));
        if (complete)
        {
            result.Data["film"] = Path.GetRelativePath(ctx.Root,Contracts.Master(ctx,n));
            return result;
        }
        foreach (string name in ReleaseSteps.Order)
        {
            var step = steps.O(name);
            string at = step.S("at");
            result.Note($"STEP {name} {step.S("status","-")} {at[..Math.Min(19,at.Length)]}".TrimEnd());
        }
        result.Note("STATE "+result.Data["state"]);
        if (!running) result.Note("WAITING at "+next);
        string logs = Record(ctx,n,"logs");
        string? log = !Directory.Exists(logs) ? null : Directory.EnumerateFiles(logs,"detached-*.log")
            .Where(Files.Regular).Order(StringComparer.Ordinal).LastOrDefault();
        string? error = null;
        if (log != null)
        {
            result.Log = Relative(ctx,log);
            result.Note("LOG "+result.Log);
            string[] lines = File.ReadLines(log).Where(s => s.Trim().Length > 0).TakeLast(30).ToArray();
            if (!running && lines.LastOrDefault()?.Split(' ') is ["RESULT","error" or "fail" or "refused",..])
            {
                string message = lines.LastOrDefault(s => s.StartsWith("ERROR",StringComparison.Ordinal)) ?? lines[^1];
                error = message[..Math.Min(message.Length,160)];
                result.Note("LAST "+error);
            }
        }
        result.Data["last_error"] = error;
        if (running) return result.Suggest($"gia release {n} --status");
        if (!steps.ContainsKey("approve")) return result.Suggest($"gia release {n} --preflight");
        var (command,why) = Recovery.CarryOn(Recovery.Situation(ctx,n));
        return command.Length > 0 ? result.Suggest(command) : result.Note("NEXT stop, "+why);
    }

    static JsonObject Identity(Context ctx,int n,string sha,string? from,string? until,string token) =>
        Data.Object(new { root = ctx.Root,episode = n,sha,from,until,token });

    static Result Detach(Context ctx,int n,string sha,string? from,string? until)
    {
        using var claim = Locks.TryLock(ctx,Locks.FilmKey(n),Environment.ProcessId.ToString(),out var holder,inherit:true)
            ?? throw Failure.Refuse($"Part {n} is in use (pid {holder})");
        var steps = ReleaseSteps.Read(ctx,n).O("steps");
        string next = from ?? ReleaseSteps.Order.FirstOrDefault(s => steps.O(s).S("status") != "ok")
            ?? throw Failure.Refuse("already released",$"gia status {n}");
        string token = Guid.NewGuid().ToString("N"),id = Record(ctx,n,"logs/"+token+".json");
        string log = Record(ctx,n,"logs/detached-"+DateTime.UtcNow.ToString("yyyyMMddTHHmmssfffffffZ")+"-"+token+".log");
        Write(ctx,log,"");
        Write(ctx,id,Text(Identity(ctx,n,sha,from,until,token)));
        var command = new List<string> { "release",n.ToString(),"--sha",sha,"--lock-fd",claim.DangerousGetHandle().ToString(),
            "--release-run",token };
        if (from != null) command.AddRange(["--from",from]);
        if (until != null) command.AddRange(["--until",until]);
        int pid = Jobs.Detach(ctx,[..command],log);
        var result = new Result { Episode = n,Token = "detached",Log = Relative(ctx,log) };
        result.Data["step"] = next;
        result.Data["pid"] = pid;
        result.Data["detached_log"] = result.Log;
        return result.Note($"DETACHED part {n} pid {pid}").Note("LOG "+result.Log).Suggest($"gia release {n} --status");
    }

    /// Release only the movie explicitly approved by its owner, resuming at the first unfinished step.
    public static Result Run(Context ctx)
    {
        var args = ctx.Parse("status preflight dry-run detach withdraw","sha from until scratch lock-fd release-run");
        args.Require(1);
        int n = ctx.Select(args[0]);
        string? sha = args.Get("sha")?.Trim().ToLowerInvariant(),from = args.Get("from"),until = args.Get("until");
        bool dry = args.Has("dry-run"),detach = args.Has("detach"),worker = args.Has("lock-fd") || args.Has("release-run");
        string? scratch = args.Get("scratch");
        if (args.All("sha").Length > 1) throw Failure.Usage("name one approved SHA");
        if (args.Has("preflight"))
        {
            if (args.Has("status") || dry || detach || args.Has("withdraw") || from != null || until != null || scratch != null || worker)
                throw Failure.Usage("--preflight takes only N and an optional --sha");
            return Preflight(ctx,n,sha);
        }
        if (args.Has("withdraw") && (args.Has("status") || dry || detach || from != null || until != null || scratch != null || worker))
            throw Failure.Usage("--withdraw takes only --sha");
        if (args.Has("status") && (dry || detach || from != null || until != null || scratch != null || worker))
            throw Failure.Usage("--status reports only");
        if (detach && dry || worker && (dry || detach)) throw Failure.Usage("choose one release mode");
        if (scratch != null && !dry) throw Failure.Usage("--scratch is for dry runs only");
        if (from != null && !ReleaseSteps.Order.Contains(from) || until != null && !ReleaseSteps.Order.Contains(until))
            throw Failure.Usage("choose approve, promote, verify, card or deliver");
        var situation = Contracts.State(ctx,n);
        if (situation.Word == "free" && !(args.Has("status") && File.Exists(Contracts.Master(ctx,n))))
            throw Failure.Refuse($"Part {n} is free, so there is nothing to release",situation.Hint);
        if (args.Has("status")) return Status(ctx,n);
        if (Environment.GetEnvironmentVariable(ReleaseAuthority.Worker)=="1")
            throw Failure.Refuse("Batch workers stop at review. Release requires the owner's separate approval.");
        if (sha == null) throw Failure.Usage("--sha is required");
        Insist(Recovery.Sha(sha),"--sha must be exactly 64 hex characters");
        var run = new ReleaseSteps(ctx,n,sha,c => Verification.Proof(c));
        if (args.Has("withdraw")) return run.Withdraw();
        using var held = worker ? Locks.Adopt(ctx,n,args.Integer("lock-fd",-1),true) : null;
        if (worker)
        {
            string token = args.Get("release-run") ?? "";
            Insist(token.Length == 32 && token.All(char.IsAsciiHexDigitLower),"invalid release identity");
            string path = Record(ctx,n,"logs/"+token+".json");
            Insist(Files.Singular(path) && JsonNode.DeepEquals(Ratchet.Read(path),Identity(ctx,n,sha,from,until,token)),
                "unexpected release identity");
            File.Delete(path);
        }
        if (!Path.Exists(Master(ctx,n)) && !Path.Exists(Approval(ctx,n)))
        {
            Contracts.Validate(ctx,n);
            var index = Verification.Proof(ctx);
            Insist(index.S("sha256") == sha,"verification belongs to another movie");
        }
        if (detach) return Detach(ctx,n,sha,from,until);
        try
        {
            var result=run.Execute(from,until,dry,scratch);
            if (!dry && scratch==null && result.Code==0 && File.Exists(Master(ctx,n))) BatchLedger.AfterRelease(ctx,n,result);
            return result;
        }
        catch (Failure error) when (error.Code == 1 && !error.Message.StartsWith("missing candidate check",StringComparison.Ordinal))
        {
            throw Failure.Refuse(error.Message,$"gia release {n} --preflight");
        }
    }
}
