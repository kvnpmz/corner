using System.Text;
using System.Text.Json.Nodes;
using static Gia.SessionSources;

namespace Gia;

public sealed partial class ClaudeSessions
{
    static string Quoted(string text)
    {
        var result=new StringBuilder(text.Length+2).Append('"');
        foreach (char c in text)
        {
            if (c is >= ' ' and <= '~' && c is not ('"' or '\\')) { result.Append(c); continue; }
            result.Append(c switch
            {
                '"' => "\\\"", '\\' => "\\\\", '\b' => "\\b", '\f' => "\\f",
                '\n' => "\\n", '\r' => "\\r", '\t' => "\\t", _ => "\\u"+((int)c).ToString("x4")
            });
        }
        return result.Append('"').ToString();
    }

    static string SourceText(JsonNode? value) => value switch
    {
        JsonObject table => "{"+string.Join(", ",table.Select(kv=>Quoted(kv.Key)+": "+SourceText(kv.Value)))+"}",
        JsonArray list => "["+string.Join(", ",list.Select(SourceText))+"]",
        null => "null",
        _ => value.IsString() ? Quoted(value.Str()) : value.ToJsonString()
    };

    /// Keep blocks from a streamed answer on one step and attach a task notification to the active round.
    public JsonObject Trace(string path,HashSet<string> seen)
    {
        var trace=new SessionTrace();
        var steps=new Dictionary<string,JsonObject>();
        var named=new Dictionary<string,int>();
        double? last=null;
        foreach (var row in Messages(path))
        {
            if (Time(row["timestamp"]) is not double t) continue;
            var msg=Row(row["message"]);
            var blocks=Blocks(msg["content"]);
            int here=trace.Rounds.Count;
            if (Text(row["subtype"])=="compact_boundary")
            {
                double duration=Count(Row(row["compactMetadata"]),"durationMs")/1000d;
                trace.Folds.Add(Data.Object(new {a=t-duration,b=t,round=here}));
            }
            else if (Text(row["type"])=="user")
            {
                string text=Prompt(row);
                bool alarm=text.StartsWith("<task-notification>",StringComparison.Ordinal);
                var turn=here==0 ? null : trace.Rounds[^1].Obj();
                if (alarm && turn!=null && (turn["b"]==null || t-turn.N("b")<900)) turn["b"]=null;
                else if (text.Length>0)
                {
                    if (turn!=null && turn["b"]==null) turn["b"]=last;
                    trace.Start(t);
                    if (!alarm) trace.Asks.Add(Data.Object(new {t,round=here+1,text}));
                }
                if (text.Length>0) last=t;
                foreach (var block in blocks)
                {
                    if (!named.TryGetValue(Text(block["tool_use_id"]),out int index)) continue;
                    bool error=Flag(block,"is_error");
                    var call=trace.Calls[index].Obj();
                    double a=call.N("a");
                    call["b"]=t;
                    call["wait"]=t-a;
                    last=t;
                    call["out"]=Conversation(block["content"]);
                    call["images"]=Blocks(block["content"]).Count(c=>Text(c["type"])=="image");
                    var args=call.O("args");
                    int round=call.I("round");
                    if (call.S("name")=="Bash")
                        trace.Shells.Add(Data.Object(new {a,b=t,round,cmd=Text(args["command"]),rc=error?1:0,@out=call.S("out"),call=index}));
                    else if (call.S("name") is "Edit" or "Write" or "MultiEdit" or "NotebookEdit")
                    {
                        var files=new JsonObject { [Text(args["file_path"])]=args.DeepClone() };
                        trace.Patches.Add(Data.Object(new {a,b=t,round,ok=!error,files,call=index}));
                    }
                }
            }
            else if (Text(row["type"])=="assistant")
            {
                string mid=Text(msg["id"]);
                if (mid.Length==0 || seen.Contains(mid) || Text(msg["model"])=="<synthetic>") continue;
                if (!steps.TryGetValue(mid,out var step)) steps[mid]=step=SessionTrace.Step(t,here);
                var use=Row(msg["usage"]);
                step["t"]=t;
                step["cached"]=Count(use,"cache_read_input_tokens");
                step["input"]=Input(use);
                step["output"]=Count(use,"output_tokens");
                step["reasoning"]=Thinking(use);
                foreach (var block in blocks.Where(b=>Text(b["type"])=="tool_use"))
                {
                    var args=Row(block["input"]);
                    double think=step.A("calls").Count>0 ? 0 : t-(last ?? t);
                    var call=Data.Object(new {a=t,b=(double?)null,think,wait=0,round=here,name=Text(block["name"]),args,
                        src=SourceText(block["input"]),@out="",images=0,step=(int?)null});
                    named[Text(block["id"])]=trace.Calls.Count;
                    step.A("calls").Add(trace.Calls.Count);
                    trace.Calls.Add(call);
                }
                if (Text(msg["stop_reason"])=="end_turn" && here>0)
                {
                    var turn=trace.Rounds[^1].Obj();
                    turn["b"]=t;
                    turn["reply"]=Conversation(msg["content"]);
                }
                else if (blocks.Any() && here>0 && step.A("calls").Count==0)
                    trace.Notes.Add(Data.Object(new {t,round=here,text=Conversation(msg["content"])}));
            }
        }
        seen.UnionWith(steps.Keys);
        foreach (var step in steps.Values.OrderBy(s=>s.N("t"))) trace.Steps.Add(step);
        foreach (var turn in trace.Rounds.OfType<JsonObject>())
        {
            turn["b"]??=last ?? turn.N("a");
            turn["secs"]=turn.N("b")-turn.N("a");
        }
        return trace.Finish(false);
    }
}
