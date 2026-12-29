using System.Text;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.SessionSources;

namespace Gia;

/// Read Codex rollouts, using the backend's turn duration in preference to elapsed wall time.
public sealed partial class CodexSessions : ITranscriptReader
{
    static readonly RegexOptions Patterns=RegexOptions.IgnoreCase | RegexOptions.CultureInvariant | RegexOptions.NonBacktracking;
    static readonly Regex Poll=new("""load\(['"]poll['"]\)|tail -\d+ out/|write_stdin|yield_time_ms":\s*\d{4,}""",Patterns);
    static readonly (string Category,Regex Match)[] Categories =
    [
        ("release",new(@"corner-release|release\.py|package\.py|rebuild\.py|deliver\.py|publication\.py|render_proof|\brelease\b",Patterns)),
        ("voice",new(@"\bvoices?\b|audition|mix_part|tts|speech",Patterns)),
        ("render",new(@"\brender|play\.py|print\.py|ffmpeg|blender|encode|film",Patterns)),
        ("check",new(@"video_check|check\.py|\btests?_|gates?\.py|\bgates\b|exhaustive|smoke|preflight",Patterns)),
        ("media",new(@"\.jpg|\.png|\.mp4|ffprobe|image|frame|crop|contact",Patterns)),
        ("write",new("""cat\s*>|tee |write_text|open\([^)]*['"]w|apply_patch|touch |cp |mv |mkdir|python.*-c""",Patterns)),
        ("read",new(@"\brg\b|\bsed\b|\bcat\b|\bhead\b|\btail\b|\bls\b|read_file|grep",Patterns))
    ];
    static readonly Regex Reading=new("""(?:^|[;&`'"\n(])\s*(?:rg|grep|cat|sed|head|tail|ls|wc|(?:corner|gia) inspect)\b|\b(?:read_file|read_text)\b""",RegexOptions.NonBacktracking);
    static readonly Regex Writing=new(@"\bcat\s*>|apply_patch|write_text",RegexOptions.NonBacktracking);

    public static string Classify(string text) => Categories.FirstOrDefault(pair=>pair.Match.IsMatch(text)).Category ?? "other";
    public static bool ReadCommand(string text) => Reading.IsMatch(text) && !Writing.IsMatch(text);

    internal static string Id(string path)
    {
        string stem=Path.GetFileNameWithoutExtension(path);
        return stem.Length>=36 ? stem[^36..] : stem;
    }

    internal static IEnumerable<string> Rollouts(Context ctx) =>
        FilesIn(Source(ctx,"codex_dir"),"rollout-*.jsonl",true).Where(p=>Identifier(Id(p)));

    public string? Locate(Context ctx,string id)
    {
        if (!Identifier(id)) return null;
        var hits=Rollouts(ctx).Where(p=>Id(p).StartsWith(id,StringComparison.Ordinal)).Take(2).ToArray();
        return hits.Length==1 ? hits[0] : null;
    }

    internal static IEnumerable<SessionOpening> Index(Context ctx)
    {
        string path=Source(ctx,"codex_index");
        foreach (var row in Records(path))
            if (Text(row["id"]) is var id && Identifier(id)) yield return new(id,Text(row["thread_name"]));
    }

    static string Content(JsonObject item) => string.Concat(Blocks(item["content"]).Select(c=>Text(c["text"])));

    internal static string First(string path)
    {
        foreach (var row in Records(path,16*1024*1024))
        {
            string type=Text(row["type"]);
            if (type=="token_usage_record") break;
            var p=Row(row["payload"]);
            if (type=="event_msg" && Text(p["type"])=="item_completed" && p["item"] is JsonObject item &&
                Text(item["type"])=="UserMessage") return Content(item);
        }
        return "";
    }

    public IEnumerable<SessionOpening> Openings(Context ctx)
    {
        foreach (var row in Index(ctx)) yield return row;
        foreach (string path in Rollouts(ctx)) yield return new(Id(path),First(path));
    }

    readonly Lock sync=new();
    (string Path,long Bytes,long Ticks) previous;
    JsonObject? cached;

    public JsonObject Summarize(string path,HashSet<string> seen)
    {
        var file=new FileInfo(path);
        var key=(file.FullName,file.Length,file.LastWriteTimeUtc.Ticks);
        lock (sync)
        {
            if (cached!=null && previous==key) return cached.DeepClone().AsObject();
            var summary=Read(path);
            previous=key;
            cached=summary.DeepClone().AsObject();
            return summary;
        }
    }

    static JsonObject Read(string path)
    {
        var calls=new Dictionary<string,(bool Function,string Name,string Source)>();
        var tools=new Dictionary<string,int>();
        var attr=new Dictionary<string,long[]>();
        var turns=new List<double?[]>();
        var gaps=new List<double[]>();
        var current=new List<double[]>();
        var models=new SortedSet<string>(StringComparer.Ordinal);
        var lines=new Queue<string>();
        int reads=0,compactions=0,records=0,polls=0;
        long readBytes=0,readTokens=0,reasoning=0,writes=0,input=0,cached=0,output=0,peak=0,pollTokens=0;
        bool read=false,poll=false;
        string trigger="prompt",lastEvent="unknown",command="";
        string? first=null;
        double? start=null,activity=null;
        foreach (var row in Records(path))
        {
            string type=Text(row["type"]);
            var p=Row(row["payload"]);
            string kind=Text(p["type"]),id=Text(p["call_id"]);
            var t=Time(row["timestamp"]);
            if (t is double at)
            {
                if (start!=null && activity is double last && at-last>=900) current.Add([last,at]);
                activity=at;
            }
            switch (type,kind)
            {
                case ("event_msg","task_started"):
                    start=t;
                    current.Clear();
                    trigger="prompt";
                    read=poll=false;
                    lastEvent=kind;
                    break;
                case ("event_msg","task_complete" or "turn_aborted"):
                    if (start!=null && t!=null)
                    {
                        double? duration=p["duration_ms"].IsNumber() && p["duration_ms"].Num()>=0 ? p["duration_ms"].Num()/1000 : null;
                        turns.Add([start,t,duration]);
                        if (duration==null) gaps.AddRange(current);
                    }
                    start=null;
                    lastEvent=kind;
                    break;
                case ("event_msg","item_completed"):
                    if (p["item"] is JsonObject item && Text(item["type"])=="UserMessage") first??=Content(item);
                    break;
                case ("response_item","custom_tool_call" or "function_call"):
                {
                    bool function=kind=="function_call";
                    string name=Text(p["name"]),src=Text(p[function?"arguments":"input"]);
                    calls[id]=(function,name,src);
                    command=function ? name+" "+src : src;
                    break;
                }
                case ("response_item","custom_tool_call_output" or "function_call_output"):
                {
                    var (function,name,src)=calls.GetValueOrDefault(id,(false,"?",""));
                    poll=name=="wait" || !function && Poll.IsMatch(src);
                    string category=poll ? "wait" : function ? "fn:"+name : Classify(src);
                    tools[category]=tools.GetValueOrDefault(category)+1;
                    trigger=poll ? "poll_wait" : category.Replace(':','_');
                    read=!poll && ReadCommand(src);
                    if (read)
                    {
                        reads++;
                        string result=p["output"] is JsonArray a ? string.Concat(a.OfType<JsonObject>().Select(c=>Text(c["text"]))) : Text(p["output"]);
                        readBytes+=Encoding.UTF8.GetByteCount(result);
                    }
                    break;
                }
                case ("token_usage_record",_):
                {
                    var use=Row(p["usage"]);
                    long amount=Count(use,"input_tokens");
                    records++;
                    input+=amount;
                    peak=Math.Max(peak,amount);
                    cached+=Count(use,"cached_input_tokens");
                    output+=Count(use,"output_tokens");
                    reasoning+=Count(use,"reasoning_output_tokens");
                    writes+=Count(use,"cache_write_input_tokens");
                    if (Text(p["model"]) is { Length:>0 } model) models.Add(model);
                    if (read) readTokens+=amount;
                    read=false;
                    if (poll) { polls++; pollTokens+=amount; }
                    if (!attr.TryGetValue(trigger,out var totals)) attr[trigger]=totals=[0,0];
                    totals[0]++;
                    totals[1]+=amount;
                    break;
                }
                case ("compacted",_): compactions++; break;
                case ("response_item","message") when Text(p["role"])=="assistant":
                    string line=Short(string.Join(" ",Blocks(p["content"]).Select(c=>Text(c["text"]))),160);
                    if (line.Length>0)
                    {
                        lines.Enqueue(line);
                        if (lines.Count>3) lines.Dequeue();
                    }
                    break;
            }
        }
        double[] durations=turns.Select(row=>row[2] ?? (row[1]!.Value-row[0]!.Value)).ToArray();
        double active=durations.Sum();
        return Data.Object(new { path, intervals=turns,models,long_gaps=gaps,read_calls=reads,read_bytes=readBytes,read_tokens=readTokens,
            reasoning_tokens=reasoning,cache_write_tokens=writes,incomplete=start!=null,calls=records,input_tokens=input,
            input_M=Round(input/1e6,2),cached_tokens=cached,cached_M=Round(cached/1e6,2),output_tokens=output,output_k=Round(output/1000d,1),
            peak_context=peak,active_seconds=Round(active,1),active_min=Round(active/60,1),turns=turns.Count,
            turn_minutes=durations.Select(s=>Round(s/60,1)),compactions,poll_tokens=pollTokens,poll_calls=polls,
            poll_share=input==0 ? 0 : Round((double)pollTokens/input,4),attr,tool_calls=tools,first_user=first ?? "",
            last_event=lastEvent,last_activity=activity,last_tool_call=Short(command,120),assistant_lines=lines });
    }
}
