using System.Text.Json.Nodes;

namespace Gia;

/// Keep questions and uncertain answers on record for the actual sound heard, separately from checks.
public static class Hearing
{
    public const string Name = "listening.jsonl";
    public const string Limits = "The listener hears one mixed-down channel and gives an opinion. It cannot judge stereo, acting or taste.";

    public static int? Film(Context ctx,string path)
    {
        var parts = Path.GetRelativePath(ctx.PathTo("films"),path).Split(Path.DirectorySeparatorChar);
        return parts.Length > 1 && int.TryParse(parts[0],out int n) && n > 0 && n.ToString() == parts[0] ? n : null;
    }

    public static string? Sound(string path)
    {
        if (Path.GetExtension(path) != ".mp4" || !Files.Regular(path)) return null;
        var tool = ProcessTool.Run("ffmpeg",["-v","error","-nostdin","-protocol_whitelist","file,pipe","-i",path,
            "-map","0:a:0","-c","copy","-f","framehash","-hash","sha256","-"]);
        return tool.Code == 0 ? Files.Digest(tool.Stdout) : null;
    }

    static string Outcome(JsonObject report)
    {
        string verdict = report.S("verdict");
        if (verdict == "identical samples") return "identical";
        return report.O("tally").Count > 0 && verdict is "" or Enquiry.Same or Enquiry.Unsure ? "unsure" : "answered";
    }

    public static string Spoken(JsonObject report) => report.S("verdict").Length > 0 ? report.S("verdict") :
        string.Join(" / ",report.A("answers").Select(Data.Obj)
            .Select(a => (a.S("order").Length > 1 ? a.S("order")+": " : "")+a.S("heard")));

    public static bool Note(Context ctx,IReadOnlyList<Recording> clips,IReadOnlyList<JsonObject>? reports = null,
                            IReadOnlyList<string>? says = null,string? line = null,string? error = null)
    {
        if (!Directory.Exists(ReviewFiles.Check(ctx,".")) || ReviewFiles.Released(ctx) ||
            File.Exists(ctx.PathTo("masters",$"part{ctx.Episode}.mp4"))) return false;
        reports ??= [];
        var sound = clips.Select(c => c.Path).Distinct().ToDictionary(p => p,Sound);
        foreach (var clip in clips) clip.Unchanged();
        var states = reports.Select(Outcome).ToHashSet();
        var row = Data.Object(new
        {
            at = ReviewFiles.At(),line,error=error?[..Math.Min(300,error.Length)],
            clips = clips.Select(c => new {path=c.Path,file=c.FileSha,sound=sound[c.Path],start=c.Start,end=c.End,samples=c.Sha256}),
            state = error != null ? "unavailable" : new[] {"unsure","answered","identical"}.First(states.Contains),
            fresh = reports.SelectMany(r => r.A("answers")).Any(a => !a.Obj().B("reused")),
            says = says?.Count > 0 ? says : reports.Select(Spoken),
            answers = reports.Select(r => new {question=r["question"],verdict=r["verdict"],
                heard=r.A("answers").Select(a => a.Obj().S("heard")),at=r.A("answers").Select(a => a.Obj().S("at")).Max()})
        });
        Contracts.Guard(ctx,ctx.Episode!.Value);
        ReviewFiles.Append(ctx,Name,row);
        return true;
    }

    /// Keep the latest answer per question without letting a failed attempt hide an earlier answer.
    public static (JsonObject[] Rows,string[] Never) About(Context ctx,string sha,IEnumerable<string> lines,string? heard = null)
    {
        List<(string Subject,string Asked,JsonObject Row)> kept = [];
        foreach (var row in ReviewFiles.Records(ReviewFiles.Check(ctx,Name)).Select(Data.Obj))
        {
            var clips = row.A("clips").Select(Data.Obj).ToArray();
            if (!clips.Any(c => c.S("file") == sha))
            {
                if (row["error"] != null || string.IsNullOrEmpty(heard) || !clips.Any(c => c.S("sound") == heard)) continue;
                row["earlier"] = true;
                foreach (var clip in clips)
                    if (clip.S("sound") == heard) clip["file"] = sha;
            }
            string subject = row.S("line");
            if (subject.Length == 0) subject = Data.Array(clips.Select(c => new[] {c["path"],c["start"],c["end"]})).ToJsonString();
            string asked = Data.Array(row.A("answers").Select(a => a.Obj().S("question"))).ToJsonString();
            if (row["error"] != null && kept.Any(k => k.Subject == subject && k.Row["error"] == null)) continue;
            kept.RemoveAll(k => k.Subject == subject && (k.Asked == asked || k.Row["error"] != null));
            kept.Add((subject,asked,row));
        }
        var done = kept.Where(k => k.Row["error"] == null).Select(k => k.Row.S("line")).ToHashSet();
        return (kept.Select(k => k.Row).ToArray(),lines.Where(id => !done.Contains(id)).ToArray());
    }

    public static string Where(JsonObject row,string sha)
    {
        if (row.S("line").Length > 0) return row.S("line");
        return string.Join(" beside ",row.A("clips").Select(Data.Obj).Select(c =>
        {
            string name = c.S("file") == sha ? "this movie" : Path.GetFileName(c.S("path"));
            return c["end"] == null ? name : $"{name} {c.N("start"):g6} to {c.N("end"):g6} s";
        }));
    }

    public static string Describe(JsonObject row,string sha)
    {
        string where = Where(row,sha);
        if (row["error"] != null) return $"{where}: nobody could listen, {row.S("error").TrimEnd('.')}.";
        var answers = row.A("answers");
        string kind = row.S("state") switch
        {
            "identical" => "nothing was asked, the samples are identical",
            "unsure" => answers.Count == 1 ? "it left the question open" : "it left part of this open",
            _ => ""
        };
        string age = row.S("state") == "identical" ? "" : row.B("fresh") ? "new answer" : "saved answer to the same question and sound";
        string question = row.S("line").Length > 0 && answers.Count != 1 ? "" : $" \"{answers[0].Obj().S("question")}\"";
        string said = string.Join(", ",row.A("says").Strings().Select(s => s.TrimEnd('.')));
        string cut = row.B("earlier") ? "about an earlier cut with exactly this sound" : "";
        return $"{where}:{question} {said} ({string.Join(", ",new[] {age,cut,kind}.Where(s => s.Length > 0))}).";
    }
}
