using System.Text.RegularExpressions;
using System.Text.Json.Nodes;

namespace Gia;

/// Build or check a numbered brief and print the instructions for one working session.
public static class Prompt
{
    /// Compose the words of a new session without sending a message or acting on its instructions.
    public static string Fill(Context ctx,string kind,string? notes=null,string? sha=null,string? parts=null)
    {
        var source = Contracts.Text(Briefs.GuidePath(ctx,"Prompts.md")).Replace("\r\n","\n");
        var sections = Regex.Split(source,@"^## ([A-Za-z]+)[ \t]*$",RegexOptions.Multiline);
        for (int i = 1; i+1 < sections.Length; i += 2)
        {
            if (!sections[i].Equals(kind,StringComparison.OrdinalIgnoreCase)) continue;
            return Regex.Replace(sections[i+1].Trim(),@"\{([A-Z]+)\}",m => m.Groups[1].Value switch
            {
                "N" => ctx.Episode.ToString()!,
                "ROOT" => ctx.Root,
                "SERIES" => ctx.Settings.Text("series.name","GIA"),
                "SHA" => sha ?? "",
                "NOTES" => notes ?? "",
                "PARTS" => parts ?? "",
                _ => throw Failure.Refuse("Unknown field in Prompts.md "+m.Value)
            });
        }
        throw Failure.Refuse($"Restore the {kind} prompt in guides/Prompts.md");
    }

    private static string? Waiting(Context ctx,int n)
    {
        foreach (var path in new[] { Contracts.PathFor(ctx,n,"script.md"),ctx.PathTo("scripts",$"part{n}.md") })
            if (Files.Singular(path)) return path;
        return null;
    }

    private static string Input(Context ctx,string name)
    {
        try
        {
            string path = Path.GetFullPath(name);
            if (!Path.IsPathRooted(name) && !File.Exists(path)) path = ctx.PathTo(name);
            return Contracts.Text(Files.Inside(ctx.Home,path));
        }
        catch (Exception error) when (error is IOException or ArgumentException or UnauthorizedAccessException or Failure)
        {
            throw Failure.Usage($"Cannot read {name}. {error.Message}");
        }
    }

    private static Result Save(Context ctx,int n,Arguments args)
    {
        var raw = Input(ctx,args[2]).Trim();
        bool preview = args.Has("dry-run");
        var (text,sha,state,running) = Briefs.Save(ctx,n,raw,args.Get("title"),args.Get("replace"),preview);
        string path = Briefs.PathFor(ctx,n);
        var notes = Briefs.Cautions(ctx,n,text);
        var result = new Result { Episode=n }.Note($"Part {n} • {state} • {path}").Note($"Brief SHA-256 {sha}");
        foreach (var note in notes) result.Note("Look at "+note);
        if (running) result.Note($"The earlier brief is kept in films/{n}/out/briefs/");
        result.Suggest(running ? $"gia status {n} --resume" : $"gia prompt produce {n}");
        result.Artifacts["brief"] = path;
        result.Data["kind"] = "save";
        result.Data["state"] = state;
        result.Data["sha256"] = sha;
        result.Data["cautions"] = notes;
        result.Data["written"] = !preview;
        return result;
    }

    private static Result Check(Context ctx,int n)
    {
        var (word,why,hint) = Contracts.State(ctx,n);
        var result = new Result { Episode=n }.Note(why);
        string[] wrong = [], notes = [];
        var (text,sha) = word is "planned" or "interrupted" or "production" ? Briefs.Saved(ctx,n) : (null,null);
        if (text != null)
        {
            wrong = Briefs.Problems(ctx,text,n);
            notes = Briefs.Cautions(ctx,n,text);
            result.Note($"Brief SHA-256 {sha}");
            foreach (var line in wrong) result.Note("FIX "+line);
            foreach (var line in notes) result.Note("Look at "+line);
            if (wrong.Length != 0 && word == "planned") hint = $"gia prompt save {n} films/{n}/brief.md --replace {sha}";
        }
        if (word == "free" && Waiting(ctx,n) is string script) result.Note($"A chosen script waits for planning in {script}");
        result.Suggest(hint);
        result.Code = wrong.Length > 0 ? 1 : 0;
        result.Errors.AddRange(wrong);
        result.Data["kind"] = "check";
        result.Data["state"] = word;
        result.Data["sha256"] = sha;
        result.Data["problems"] = wrong;
        result.Data["cautions"] = notes;
        return result;
    }

    private static string Approval(Context ctx,int n,string raw)
    {
        string sha = raw.Trim().ToLowerInvariant();
        if (!Regex.IsMatch(sha,@"^[0-9a-f]{64}\z"))
            throw Failure.Refuse("--sha must be exactly 64 hex characters",$"gia prompt release {n} --sha <sha>");
        var path = Contracts.PathFor(ctx,n,"out","candidate.sha256");
        if (!Files.Singular(path)) throw Failure.Refuse($"Candidate sidecar is missing at films/{n}/out/candidate.sha256",$"gia prepare {n} --candidate");
        var recorded = CandidateSidecar.Read(n,path) ??
            throw Failure.Refuse($"Candidate sidecar is malformed at films/{n}/out/candidate.sha256",$"gia prepare {n} --candidate");
        if (sha != recorded)
            throw Failure.Refuse($"--sha {sha[..12]}… does not match films/{n}/out/candidate.sha256 ({recorded[..Math.Min(recorded.Length,12)]}…)");
        if (Files.Sha(Ratchet.Local(ReleaseFiles.Candidate(ctx,n)))!=sha)
            throw Failure.Refuse("Candidate sidecar does not match movie",$"gia status {n}");
        _ = Verification.Proof(ctx);
        _ = Packet.Insist(ctx,n,sha);
        return sha;
    }

    private static Result Audit(Context ctx,Arguments args)
    {
        var known = AuditBatches.Reports(ctx,true);
        var released = Contracts.Delivered(ctx,true);
        int done = known.Select(r => r.Last).DefaultIfEmpty().Max();
        int latest = released.LastOrDefault();
        var parts = AuditBatches.Parse(args.Count == 2 ? args[1] : null,"the batch")
            ?? (latest <= done ? [] : Enumerable.Range(done+1,latest-done).ToArray());
        if (parts.Length == 0) throw Failure.Refuse("no film has been released since the last audit",
            known.Length == 0 ? null : "gia prompt audit "+AuditBatches.Span([known[0].First,known[0].Last]));
        var waiting = parts.Except(released).ToArray();
        if (waiting.Length > 0)
        {
            var whole = parts.TakeWhile(part => part != waiting[0]).ToArray();
            throw Failure.Refuse(string.Join(", ",waiting.Select(n => $"Part {n}"))+" not released yet",
                whole.Length > 0 ? "gia prompt audit "+AuditBatches.Span(whole) : null);
        }
        string report = AuditBatches.Report(ctx,parts);
        int? marks = AuditBatches.Unwritten(report);
        string text = Fill(ctx,"audit",parts:AuditBatches.Named(parts));
        var result = new Result().Note(text);
        if (marks is int count) result.Note(count > 0 ? $"{report} was started, {count} WRITE marks are open" : $"{report} is finished already");
        result.Data["kind"] = "audit";
        result.Data["prompt"] = text;
        result.Data["parts"] = parts;
        result.Data["report"] = report;
        result.Data["open"] = marks;
        return result;
    }

    /// Check the request before reading or writing a film.
    public static Arguments Parse(Context ctx)
    {
        var kind = ctx.Arguments.FirstOrDefault();
        var args = kind switch
        {
            "save" => ctx.Parse("dry-run","title replace"),
            "plan" => ctx.Parse("","decision"),
            "iterate" => ctx.Parse("","notes"),
            "release" => ctx.Parse("","sha"),
            "audit" or "write" or "keep" or "check" or "produce" => ctx.Parse(),
            _ => throw Failure.Usage("Choose write, plan, save, check, produce, iterate, keep, release or audit")
        };
        if (kind == "audit") { args.Require(1,2); return args; }
        args.Require(kind switch { "write" => 1,"save" => 3,_ => 2 });
        if (kind=="iterate" && !args.Has("notes")) throw Failure.Usage("Give the owner's notes with --notes");
        if (kind=="release" && !args.Has("sha")) throw Failure.Usage("Give the full SHA-256 with --sha");
        return args;
    }

    public static Result Run(Context ctx)
    {
        var args = Parse(ctx);
        string kind = args[0];
        if (kind == "audit") return Audit(ctx,args);
        var result = new Result();
        result.Data["kind"] = kind;
        Result Answer(string text)
        {
            result.Data["prompt"] = text;
            return result.Note(text);
        }
        if (kind == "write") return Answer(Fill(ctx,kind));
        int n = ctx.Select(args[1]);
        result.Episode = n;
        if (kind == "save") return Save(ctx,n,args);
        if (kind == "check") return Check(ctx,n);
        if (kind == "keep")
        {
            _ = Contracts.Released(ctx,n);
            return Answer($"Review the Part {n} card, the archived review notes and gia ratchet {n}. "+
                "Choose one reusable improvement and test it between films, on the same shots before and after. "+
                "Describe the differences and what nobody could judge. Propose a named version or keep the current style, "+
                "then wait for the owner to accept it in so many words. No film approval or planning in this session.");
        }
        var (word,why,hint) = Contracts.State(ctx,n);
        if (kind == "plan")
        {
            if (word is not ("free" or "planned")) throw Failure.Refuse(why,hint);
            var parts = new List<string> { Fill(ctx,kind) };
            if (word == "free" && Waiting(ctx,n) is string script) parts.Add($"Its draft script is saved in {script}.");
            parts.AddRange(args.All("decision"));
            result.Data["state"] = word;
            Answer(string.Join("\n\n",parts));
            if (word == "planned") result.Note($"This revises a saved brief. Read films/{n}/brief.md first, then save with --replace {Briefs.Saved(ctx,n).Digest}");
            return result;
        }
        if (kind == "produce")
        {
            if (word is not ("planned" or "interrupted" or "production"))
                throw Failure.Refuse(word == "free" ? $"Part {n} has no brief yet, films/{n}/brief.md" : why,hint);
            var (text,digest) = Briefs.Saved(ctx,n);
            if (text == null) throw Failure.Refuse($"Part {n} has no brief, restore films/{n}/brief.md",hint);
            var wrong = Briefs.Problems(ctx,text,n);
            if (wrong.Length != 0) throw Failure.Refuse("The brief is not finished. "+string.Join(". ",wrong),$"gia prompt check {n}");
            result.Data["brief_sha256"] = digest;
            result.Data["state"] = word;
            Answer(Fill(ctx,kind));
            if (word == "production") result.Note($"Production already started. An interrupted session recovers with gia status {n} --resume");
            return result;
        }
        if (kind == "iterate")
        {
            string notes = args.Get("notes")!;
            if (word != "production") throw Failure.Refuse(why+", there is no cut to continue",hint);
            Contracts.Guard(ctx,n);
            var now = Recovery.Situation(ctx,n);
            if (Recovery.Running(now) || now["delivery"] != null)
                throw Failure.Refuse("Work still in progress",$"gia status {n} --brief");
            if (notes.StartsWith('@')) notes = Input(ctx,notes[1..]);
            var (lines,data) = Status.ResumeLines(ctx,n,now,now["candidate"]?.Str(),true);
            result.Data["resume"] = data;
            return Answer(Fill(ctx,kind,notes)+"\n\n"+string.Join("\n",lines));
        }
        var approved = Approval(ctx,n,args.Get("sha")!);
        result.Data["sha"] = approved;
        return Answer(Fill(ctx,"release",sha:approved)).Note("Text for the owner to send. Printing it approves nothing.");
    }
}
