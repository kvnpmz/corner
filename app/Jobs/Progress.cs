using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.Data;

namespace Gia;

/// Measure progress from this job and estimate what remains from its most recent successful run.
public sealed class Progress
{
    public static readonly string[] Stages=["scene","drawing","movie"];
    static readonly string[] Doing=["checking the scene","drawing the movie","checking the finished movie"];
    public JsonObject Began { get; } = new();
    int latest=-1;
    long seen;
    string pending="";

    public bool Advance(string name,double elapsed)
    {
        int index=System.Array.IndexOf(Stages,name);
        if (index<=latest) return false;
        Began[name]=Math.Round(elapsed,1);
        latest=index;
        return true;
    }

    /// Read whole new lines only, including a marker split between two updates.
    public bool Update(string path,double elapsed)
    {
        if (!Files.Singular(path)) return false;
        using var stream=File.Open(path,FileMode.Open,FileAccess.Read,FileShare.ReadWrite);
        stream.Seek(seen,SeekOrigin.Begin);
        using var reader=new StreamReader(stream);
        string[] lines=(pending+reader.ReadToEnd()).Split('\n');
        seen=stream.Position;
        pending=lines[^1];
        int before=latest;
        for (int i=0;i<lines.Length-1;i++)
        {
            string line=lines[i].TrimEnd('\r');
            if (line=="Verifying standard,episode") Advance("scene",elapsed);
            else if (line.StartsWith("PASS clearance ",StringComparison.Ordinal)) Advance("drawing",elapsed);
            else if (Regex.IsMatch(line,@"^PASS (?:reuse )?(?:workprint|look|candidate) .+\.mp4\b")) Advance("movie",elapsed);
        }
        return latest!=before;
    }

    static JsonObject? LastGood(Context ctx,JsonObject job)
    {
        string events=Jobs.Events(ctx,ctx.Episode!.Value);
        if (!Files.Singular(events)) return null;
        JsonObject? previous=null;
        foreach (string line in File.ReadLines(events))
        {
            try
            {
                if (JsonNode.Parse(line) is JsonObject entry && entry.S("cmd")==job.S("kind") &&
                    entry.S("mode")==job.S("mode") && entry.S("result")=="ok" && entry["stages"] is JsonObject)
                    previous=entry;
            }
            catch (Exception e) when (e is JsonException or Failure) {}
        }
        return previous;
    }

    public static int? Left(JsonObject? before,string? stage,double elapsed,double inside)
    {
        if (before==null) return null;
        var began=before.O("stages");
        string[] marks=Stages.Where(began.ContainsKey).ToArray();
        double seconds=before.N("secs");
        if (stage==null)
        {
            double first=marks.Length==0 ? seconds : began.N(marks[0]);
            return (int)(Math.Max(0,first-elapsed)+seconds-first);
        }
        int i=System.Array.IndexOf(marks,stage);
        if (i<0) return null;
        double end=i==marks.Length-1 ? seconds : began.N(marks[i+1]);
        return (int)(Math.Max(0,end-began.N(stage)-inside)+seconds-end);
    }

    static string? Checks(Context ctx,double since)
    {
        var dir=Jobs.Cli(ctx,ctx.Episode!.Value,".");
        if (!Directory.Exists(dir)) return null;
        var files=Directory.EnumerateFiles(dir,"*.json").Where(p=>Regex.IsMatch(Path.GetFileName(p),@"^(verify|build|prepare)-"))
            .Select(p=>new FileInfo(p)).Where(file=>(file.LastWriteTimeUtc-DateTime.UnixEpoch).TotalSeconds>=since)
            .OrderByDescending(file=>file.LastWriteTimeUtc);
        foreach (var file in files)
        {
            if (Jobs.Read(file.FullName) is not JsonObject report || report["steps"] is not JsonArray steps) continue;
            var rows=steps.OfType<JsonObject>().ToArray();
            string? name=rows.FirstOrDefault(row=>row.S("status")=="running")?.S("name");
            return name==null ? null : $"{rows.Count(row=>row.S("status") is "pass" or "skip")} of {report.I("total")} passed, now {name}";
        }
        return null;
    }

    static string? Drawn(Context ctx,string log)
    {
        if (!Files.Singular(log)) return null;
        using var stream=File.Open(log,FileMode.Open,FileAccess.Read,FileShare.ReadWrite);
        stream.Seek(Math.Max(0,stream.Length-4096),SeekOrigin.Begin);
        using var reader=new StreamReader(stream);
        var match=Regex.Match(reader.ReadToEnd(),@"^(\d+) \d+(?:\.\d+)?\r?$",RegexOptions.Multiline|RegexOptions.RightToLeft);
        if (!match.Success) return null;
        var board=Jobs.Read(Files.Inside(ctx.Out,"shots.json"));
        return board==null ? null : $"frame {match.Groups[1].Value} of {board.I("frames")}";
    }

    public static JsonObject Look(Context ctx,JsonObject job,double? now=null)
    {
        double elapsed=Math.Max(0,(now ?? Telemetry.Now)-job.N("started"));
        if (job.S("waiting_for").Length>0)
            return Object(new {stage="queued",doing=job["waiting_for"],detail=(string?)null,elapsed=(int)elapsed,left=(int?)null});
        var began=job.O("stages");
        string? stage=Stages.LastOrDefault(began.ContainsKey);
        string? doing=stage==null ? null : Doing[System.Array.IndexOf(Stages,stage)];
        string? detail=null;
        if (stage is "scene" or "movie" || job.S("kind")=="verify") detail=Checks(ctx,job.N("started"));
        else if (stage=="drawing" && job.S("log").Length!=0)
            detail=Drawn(ctx,Files.Inside(ctx.Root,job.S("log")));
        if (job.S("nested_wait") is { Length:>0 } waiting)
            detail=(detail==null ? "" : detail+", ")+"recognition "+waiting;
        int? left=Left(LastGood(ctx,job),stage,elapsed,elapsed-began.N(stage ?? ""));
        return Object(new {stage,doing,detail,elapsed=(int)elapsed,left});
    }

    public static string Describe(JsonObject seen)
    {
        string text=string.Join(", ",new[]{seen.S("doing"),seen.S("detail")}.Where(s=>s.Length>0));
        string line=$"{(text.Length==0 ? "working" : text)}, {seen.I("elapsed")} s so far";
        return line+(seen["left"]==null ? "" : seen.I("left")>=5 ? $", about {seen.I("left")} s left" : ", nearly done");
    }
}
