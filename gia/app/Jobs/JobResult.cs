using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

public static partial class Jobs
{
    public static string Clip(string text,int width=180)
    {
        string line=string.Join(' ',text.Split((char[]?)null,StringSplitOptions.RemoveEmptyEntries));
        return line.Length<=width ? line : line[..(width-1)]+"…";
    }

    public static string Size(long bytes) => bytes>=1048576 ? $"{bytes/1048576.0:F1} MiB" :
        bytes>=1024 ? $"{bytes/1024.0:F1} KiB" : $"{bytes} B";

    static IEnumerable<string> Risks(Context ctx,int n,string log)
    {
        if (!Files.Singular(log)) yield break;
        var risks=new List<string>();
        var exposures=new HashSet<string>();
        foreach (var line in File.ReadLines(log))
        {
            if (line.StartsWith("WARN sampled exposure ") && exposures.Add(line)) yield return Clip(line,300);
            var match=Regex.Match(line,@"^WARN .+'s eyes in ([\w-]+): encoded risk,");
            if (match.Success && !risks.Contains(match.Groups[1].Value)) risks.Add(match.Groups[1].Value);
        }
        if (risks.Count>0) yield return $"Recheck {risks.Count} encoded eye risks • gia direct {n} eyes {string.Join(',',risks)}";
    }

    static Result Finish(Context ctx,int n,JsonObject job,bool attached)
    {
        string kind=job.S("kind"),mode=job.S("mode"),log=Log(ctx,n,job);
        string again=Resume(kind,n,mode,job.A("command").Strings());
        int rc=job.I("exit_code",1);
        double secs=job.N("secs");
        Result result=new();
        if (Files.Singular(Answer(log)))
        {
            try { result=JsonSerializer.Deserialize<Result>(File.ReadAllBytes(Answer(log)),Files.Json) ?? result; }
            catch (JsonException) {}
        }
        result.Log=log;
        result.Run=job.O("resources").S("id");
        result.Episode=n;
        result.Code=rc==0 ? 0 : 1;
        result.Token=rc==0 ? "ok" : "fail";
        if (job.B("stopped"))
        {
            string line=$"{again[4..]} was stopped after {secs:F0} s. Nothing failed";
            result.Summary.Clear();
            result.Errors.Clear();
            result.Errors.Add(line);
            result.Next.Clear();
            result.Next.AddRange([$"gia status {n} --brief",again]);
            return result.Note(line).Note($"NEXT {result.Next[0]}, or {again} to start it again");
        }
        if (kind=="verify" && result.Data.ContainsKey("verify"))
        {
            if (attached && result.Summary.Count>0) result.Summary[0]+=" (attached)";
            return result;
        }
        int budget=Math.Max(3,ctx.Settings.Number("limits.output_lines",15)-1);
        var summary=result.Summary;
        string[] lines=Files.Singular(log) ? File.ReadAllLines(log) : summary.ToArray();
        var original=summary.ToArray();
        summary.Clear();
        result.Note($"{kind} {n}{(mode.Length==0 ? "" : " "+mode)} {(rc==0 ? "ok" : "failed")} exit={rc} secs={secs:F1}"+
            (attached ? " (attached)" : ""));
        if (kind!="direct")
            foreach (var name in new[]{ReleaseFiles.ReviewName(ctx.Out,n),"candidate.sha256","contact_sheet.jpg"})
            {
                string path=Files.Inside(ctx.Out,name);
                if (Files.Singular(path)) result.Artifacts[Path.GetRelativePath(ctx.Root,path)]=path;
            }
        if (rc==0)
        {
            if (kind is "build" or "prepare") summary.AddRange(Risks(ctx,n,log));
            var digest=lines.Where(line=>Regex.IsMatch(line,@"^(PASS|FAIL|VERIFY|WARN)\b|Error|\b[0-9a-f]{64}\b|verification_seconds"))
                .Where(line=>!Regex.IsMatch(line,@"^PASS \d+/\d+ |^WARN sampled exposure "))
                .Distinct().OrderBy(line=>!line.StartsWith("WARN ")).ToArray();
            if (digest.Length==0) digest=original.Length>0 ? original : ["log clean, no digest lines"];
            summary.AddRange(digest.Take(Math.Max(0,budget-2-summary.Count)).Select(s=>Clip(s)));
            var files=result.Artifacts.Where(p=>p.Key.StartsWith("films/")).Select(p=>$"{p.Key} ({Size(new FileInfo(p.Value!.ToString()!).Length)})").ToArray();
            if (files.Length>0) summary.Add("artifacts: "+string.Join(", ",files));
            if (kind is "build" or "prepare") result.Suggest(Verification.Next(ctx));
            else if (result.Next.Count==0) result.Next.Add($"gia status {n}");
        }
        else
        {
            result.Errors.Insert(0,$"{again[4..]} exited {rc}");
            int count=Math.Min(ctx.Settings.Number("limits.error_excerpt_lines",20),Math.Max(1,budget-3));
            int room=ctx.Settings.Number("limits.error_excerpt_bytes",2048);
            int problem=Array.FindIndex(lines,line=>Regex.IsMatch(line,@"Traceback|Error|AssertionError|^FAIL\b"));
            foreach (var line in lines.Skip(Math.Max(0,problem<0 ? lines.Length-count : problem-3)).Take(count))
            {
                string clean=Clip(line,200);
                if (clean.Length==0) continue;
                room-=clean.Length+1;
                if (room<0) break;
                result.Note(clean);
            }
            if (summary.Count==1) summary.Add("no output captured");
            if (result.Next.Count==0)
            {
                var hint=Recovery.Hint(ctx,n,string.Join("\n",summary.Skip(1)));
                if (hint.Note.Length>0) result.Note(hint.Note);
                result.Next.Add(hint.Command.Length>0 ? hint.Command : "inspect "+log);
            }
            if (!result.Next.Contains(again)) result.Next.Add(again);
            result.Note("NEXT "+result.Next[0]);
        }
        if (job.S("save_error").Length>0)
        {
            string retry=$"gia save {n} {mode}";
            summary.InsertRange(0,["Local save failed: "+job.S("save_error"),"NEXT "+retry]);
            result.Next.Insert(0,retry);
            result.Code=1;
            result.Token="fail";
        }
        if (job.S("milestone").Length>0) summary.Insert(1,"Local milestone "+job.S("milestone"));
        if (summary.Count>budget) summary.RemoveRange(budget-1,summary.Count-budget);
        var newer=Overtaken(ctx,n,job);
        if (newer.Length!=0)
        {
            summary[0]+=$". {string.Join(", ",newer.Take(4))}{(newer.Length>4 ? " and more" : "")} changed after this began, so run it again for the new version";
            result.Data["overtaken"]=newer;
        }
        return result;
    }
}
