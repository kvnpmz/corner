using System.Globalization;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

public sealed record SessionOpening(string Id,string Prompt,string Name="",double? Start=null,
    (string Backend,string Id)[]? Threads=null);

public interface ISessionReader
{
    IEnumerable<SessionOpening> Openings(Context ctx);
}

public interface ITranscriptReader : ISessionReader
{
    string? Locate(Context ctx,string id);
    JsonObject Summarize(string path,HashSet<string> seen);
    JsonObject Trace(string path,HashSet<string> seen);
}

/// Read only explicitly configured local session sources and link calls to their trace steps by array index.
public static class SessionSources
{
    static readonly Dictionary<string,string> Defaults = new()
    {
        ["goose_db"]="metrics/goose.sqlite", ["codex_dir"]="metrics/codex",
        ["codex_index"]="metrics/session_index.jsonl", ["claude_dir"]="metrics/claude",
        ["sessions"]="metrics/sessions.toml", ["baseline"]="metrics/baseline.json",
        ["episodes_jsonl"]="metrics/episodes.jsonl"
    };

    internal static string Source(Context ctx,string key)
    {
        string path=ctx.Settings.Text("metrics."+key,Defaults[key]);
        if (string.IsNullOrWhiteSpace(path)) throw Failure.Missing($"Set metrics.{key} first");
        if (key is "sessions" or "baseline" or "episodes_jsonl" || !Path.IsPathRooted(path)) return ctx.PathTo(path);
        return Path.GetFullPath(path);
    }

    internal static string Cutoff(Context ctx) => ctx.Settings.Text("metrics.goose_cutoff","2026-12-12 22:00");

    internal static bool Identifier(string id) => id.Length>0 && id is not ("." or "..") &&
        id.All(c=>char.IsAsciiLetterOrDigit(c) || c is '-' or '_' or '.');

    internal static ITranscriptReader Reader(string backend) =>
        Parts.SessionReaders.TryGetValue(backend,out var reader) && reader is ITranscriptReader source
            ? source : throw Failure.Usage($"Unknown transcript source {backend}");

    public static (string? Path,JsonObject? Trace) Trace(Context ctx,string backend,string id,HashSet<string> seen)
    {
        var reader=Reader(backend);
        string? path=reader.Locate(ctx,id);
        return (path,path==null ? null : reader.Trace(path,seen));
    }

    internal static IGooseReader Goose => (IGooseReader)Parts.SessionReaders["goose"];

    public static (int Said,double Cost,string[] Models) Spending(Context ctx,string[] ids,double start,double end) =>
        Goose.Spending(ctx,ids,start,end);

    public static double AstraCost(Context ctx,string[] ids) => Goose.AstraCost(ctx,ids);

    internal static IEnumerable<string> FilesIn(string directory,string pattern,bool nested)
    {
        if (!Directory.Exists(directory) || new DirectoryInfo(directory).LinkTarget!=null) yield break;
        var options=new EnumerationOptions { RecurseSubdirectories=nested, AttributesToSkip=FileAttributes.ReparsePoint,
            IgnoreInaccessible=true, MatchType=MatchType.Simple, MatchCasing=MatchCasing.CaseSensitive };
        foreach (var path in Directory.EnumerateFiles(directory,pattern,options))
            if (Files.Regular(path)) yield return path;
    }

    internal static IEnumerable<JsonObject> Records(string path,long max=long.MaxValue)
    {
        if (!Files.Regular(path)) yield break;
        long count=0;
        foreach (var line in File.ReadLines(path,Encoding.UTF8))
        {
            count+=line.Length+1;
            if (count>max) yield break;
            JsonNode? row;
            try { row=JsonNode.Parse(line,documentOptions:new JsonDocumentOptions { AllowDuplicateProperties=false }); }
            catch (JsonException) { continue; }
            if (row is JsonObject obj) yield return obj;
        }
    }

    public static double? Seconds(string? text)
    {
        if (text==null || text.Length<10 || text[4]!='-' || text[7]!='-') return null;
        return DateTimeOffset.TryParse(text,CultureInfo.InvariantCulture,DateTimeStyles.AssumeUniversal | DateTimeStyles.AdjustToUniversal,
            out var stamp) ? (stamp-DateTimeOffset.UnixEpoch).TotalSeconds : null;
    }

    internal static double? Time(JsonNode? node) => node.IsNumber() ? node.Num() : node.IsString() ? Seconds(node.Str()) : null;
    internal static string Iso(double seconds) =>
        DateTimeOffset.UnixEpoch.AddSeconds(seconds).ToString("yyyy-MM-dd'T'HH:mm:ss'Z'",CultureInfo.InvariantCulture);

    internal static double Round(double value,int digits) =>
        double.Parse(value.ToString("F"+digits,CultureInfo.InvariantCulture),CultureInfo.InvariantCulture);

    internal static string Text(JsonNode? value) => value.IsString() ? value.Str() : "";
    internal static JsonObject Row(JsonNode? value) => value as JsonObject ?? [];
    internal static IEnumerable<JsonObject> Blocks(JsonNode? value) => value is JsonArray items ? items.OfType<JsonObject>() : [];
    internal static long Count(JsonObject row,string key) => row[key].IsNumber() ? checked((long)row[key].Num()) : 0;
    internal static string Short(string text,int length) => string.Concat(Regex.Replace(text,@"\s+"," ").Trim()
        .EnumerateRunes().Take(length).Select(r=>r.ToString()));
}

sealed class SessionTrace
{
    public JsonArray Rounds { get; } = [];
    public JsonArray Calls { get; } = [];
    public JsonArray Steps { get; } = [];
    public JsonArray Shells { get; } = [];
    public JsonArray Patches { get; } = [];
    public JsonArray Folds { get; } = [];
    public JsonArray Notes { get; } = [];
    public JsonArray Asks { get; } = [];
    public JsonArray Meter { get; } = [];
    public JsonObject Start(double t)
    {
        var turn=new JsonObject { ["a"]=t, ["b"]=null, ["secs"]=null, ["reply"]="" };
        Rounds.Add(turn);
        return turn;
    }

    public static JsonObject Step(double t,int round) => new() { ["t"]=t, ["round"]=round, ["calls"]=new JsonArray() };

    public JsonObject Finish(bool foldSteps=true)
    {
        for (int i=0;i<Steps.Count;i++)
        {
            var step=Steps[i].Obj();
            foreach (var call in step.A("calls")) Calls[call.Int()].Obj()["step"]=i;
            step["kind"]=step.A("calls").Count>0 ? "call" :
                foldSteps && Folds.OfType<JsonObject>().Any(f=>Math.Abs(f.N("b")-step.N("t"))<.5) ? "fold" : "final";
        }
        return new JsonObject { ["rounds"]=Rounds, ["calls"]=Calls, ["steps"]=Steps, ["shells"]=Shells, ["patches"]=Patches,
            ["folds"]=Folds, ["notes"]=Notes, ["asks"]=Asks, ["meter"]=Meter };
    }
}
