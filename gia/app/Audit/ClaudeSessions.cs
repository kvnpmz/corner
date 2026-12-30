using System.Text;
using System.Text.Json.Nodes;
using static Gia.SessionSources;

namespace Gia;

/// Count each assistant message once, keeping the final usage and all distinct tool requests.
public sealed partial class ClaudeSessions : ITranscriptReader
{
    static IEnumerable<string> Paths(Context ctx) =>
        FilesIn(Source(ctx,"claude_dir"),"*.jsonl",false).Where(p=>Identifier(Path.GetFileNameWithoutExtension(p)));

    public string? Locate(Context ctx,string id)
    {
        if (!Identifier(id)) return null;
        var hits=Paths(ctx).Where(p=>Path.GetFileNameWithoutExtension(p).StartsWith(id,StringComparison.Ordinal)).Take(2).ToArray();
        return hits.Length==1 ? hits[0] : null;
    }

    static bool Flag(JsonObject row,string key) => row[key] is JsonValue v && v.TryGetValue<bool>(out bool enabled) && enabled;

    static IEnumerable<JsonObject> Messages(string path) => Records(path)
        .Where(r=>!Flag(r,"isSidechain") && Text(r["type"]) is "user" or "assistant" or "system");

    static string Conversation(JsonNode? content) => content.IsString() ? content.Str() :
        string.Join("\n",Blocks(content).Where(b=>Text(b["type"])=="text").Select(b=>Text(b["text"])));

    static string Prompt(JsonObject row)
    {
        if (Text(row["type"])!="user" || Flag(row,"isCompactSummary") || Flag(row,"isMeta")) return "";
        var content=Row(row["message"])["content"];
        if (Blocks(content).Any(b=>Text(b["type"])=="tool_result")) return "";
        string text=Conversation(content);
        return text.StartsWith("<local-command-",StringComparison.Ordinal) || text.StartsWith("<command-name>",StringComparison.Ordinal) ? "" : text;
    }

    public IEnumerable<SessionOpening> Openings(Context ctx)
    {
        foreach (var path in Paths(ctx))
        {
            string id=Path.GetFileNameWithoutExtension(path);
            var first=Messages(path).Select(r=>(Row:r,Words:Prompt(r))).FirstOrDefault(p=>p.Words.Length>0);
            yield return new(id,first.Words ?? "",Start:Time(first.Row?["timestamp"]));
        }
    }

    static long Input(JsonObject u) =>
        Count(u,"input_tokens")+Count(u,"cache_read_input_tokens")+Count(u,"cache_creation_input_tokens");

    static long Thinking(JsonObject u) => Count(Row(u["output_tokens_details"]),"thinking_tokens");

    public JsonObject Summarize(string path,HashSet<string> seen)
    {
        var usage=new Dictionary<string,JsonObject>();
        var tools=new Dictionary<string,(string Name,bool Read)>();
        var triggered=new HashSet<string>();
        var models=new SortedSet<string>(StringComparer.Ordinal);
        var intervals=new List<double?[]>();
        var gaps=new List<double[]>();
        var background=new HashSet<string>();
        double? start=null,previous=null;
        double waiting=0;
        string? endId=null;
        long bytes=0;
        int compactions=0;
        bool lastRead=false;
        foreach (var row in Messages(path))
        {
            if (Time(row["timestamp"]) is not double t) continue;
            if (Text(row["subtype"])=="compact_boundary")
            {
                if (start!=null) compactions++;
                continue;
            }
            var msg=Row(row["message"]);
            var blocks=Blocks(msg["content"]);
            if (Text(row["type"])=="user")
            {
                string text=Prompt(row);
                if (text.Length>0)
                {
                    if (text.StartsWith("<task-notification>",StringComparison.Ordinal) && intervals.Count>0 && start==null &&
                        t-intervals[^1][1]!.Value is >=0 and <900 &&
                        background.Any(job=>text.Contains($"<task-id>{job}</task-id>",StringComparison.Ordinal)))
                    {
                        waiting+=t-intervals[^1][1]!.Value;
                        start=intervals[^1][0];
                        intervals.RemoveAt(intervals.Count-1);
                    }
                    else
                    {
                        if (start!=null && previous!=null) intervals.Add([start,previous,null]);
                        start=previous=t;
                    }
                    lastRead=false;
                    background.Clear();
                }
                foreach (var block in blocks.Where(b=>Text(b["type"])=="tool_result"))
                {
                    if (Text(Row(row["toolUseResult"])["backgroundTaskId"]) is { Length:>0 } job) background.Add(job);
                    if (tools.GetValueOrDefault(Text(block["tool_use_id"])).Read)
                    {
                        lastRead=true;
                        bytes+=Encoding.UTF8.GetByteCount(Conversation(block["content"]));
                    }
                }
            }
            else if (Text(row["type"])=="assistant")
            {
                string mid=Text(msg["id"]),model=Text(msg["model"]);
                if (mid.Length==0 || seen.Contains(mid) || model=="<synthetic>") continue;
                if (model.Length>0) models.Add(model);
                if (msg["usage"] is JsonObject { Count:>0 } use) usage[mid]=use;
                if (lastRead) { triggered.Add(mid); lastRead=false; }
                foreach (var block in blocks.Where(b=>Text(b["type"])=="tool_use"))
                {
                    string name=Text(block["name"]);
                    bool read=name is "Read" or "Grep" or "Glob" ||
                        name=="Bash" && CodexSessions.ReadCommand(Text(Row(block["input"])["command"]));
                    tools[Text(block["id"])]=(name,read);
                }
                if (Text(msg["stop_reason"])=="end_turn")
                {
                    if (start!=null) { intervals.Add([start,t,null]); start=null; }
                    else if (intervals.Count>0 && mid==endId) intervals[^1][1]=t;
                    endId=mid;
                }
            }
            else continue;
            if (previous!=null && t-previous>=900 && (start!=null || intervals.Count>0 && intervals[^1][1]==t))
                gaps.Add([previous.Value,t]);
            previous=t;
        }
        if (start!=null && previous>start) intervals.Add([start,previous,null]);
        seen.UnionWith(usage.Keys);
        var inputs=usage.ToDictionary(k=>k.Key,k=>Input(k.Value));
        long Total(string key) => usage.Values.Sum(u=>Count(u,key));
        return Data.Object(new { cached_tokens=Total("cache_read_input_tokens"),cache_write_tokens=Total("cache_creation_input_tokens"),
            output_tokens=Total("output_tokens"),reasoning_tokens=usage.Values.Sum(Thinking),calls=inputs.Count,models,
            input_tokens=inputs.Values.Sum(),peak_context=inputs.Values.DefaultIfEmpty().Max(),compactions,intervals,
            long_gaps=gaps,incomplete=start!=null,waiting,tool_calls=tools.Values.GroupBy(k=>k.Name).ToDictionary(g=>g.Key,g=>g.Count()),
            read_calls=tools.Values.Count(k=>k.Read),read_bytes=bytes,read_tokens=triggered.Sum(id=>inputs.GetValueOrDefault(id)),
            poll_calls=0,poll_tokens=0 });
    }
}
