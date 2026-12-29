using System.Text.Json.Nodes;
using static Gia.SessionSources;

namespace Gia;

public sealed partial class CodexSessions
{
    /// Preserve the order of tool calls, returned work, usage steps and corrections in a Codex thread.
    public JsonObject Trace(string path,HashSet<string> seen)
    {
        var trace=new SessionTrace();
        var named=new Dictionary<string,JsonObject>();
        JsonArray pending=[];
        double? last=null;
        foreach (var row in Records(path))
        {
            if (Time(row["timestamp"]) is not double t) continue;
            var p=Row(row["payload"]);
            string kind=Text(p["type"] ?? row["type"]),id=Text(p["call_id"]);
            int here=trace.Rounds.Count;
            switch (kind)
            {
                case "task_started":
                    trace.Start(t);
                    last=t;
                    pending=[];
                    break;
                case "task_complete" or "turn_aborted" when here>0:
                {
                    var turn=trace.Rounds[^1].Obj();
                    turn["b"]=t;
                    turn["secs"]=p["duration_ms"].IsNumber() && p["duration_ms"].Num()!=0 ? p["duration_ms"].Num()/1000 : t-turn.N("a");
                    turn["reply"]=Text(p["last_agent_message"]);
                    break;
                }
                case "item_completed":
                {
                    var item=Row(p["item"]);
                    double At(string name) => p[name].IsNumber() && p[name].Num()!=0 ? p[name].Num()/1000 : t;
                    double a=At("started_at_ms"), b=At("completed_at_ms");
                    switch (Text(item["type"]))
                    {
                        case "ContextCompaction":
                            trace.Folds.Add(Data.Object(new {a,b,round=here}));
                            break;
                        case "CommandExecution":
                            var cmd=item["command"] is JsonArray { Count:>0 } args ? Text(args[^1]) : Text(item["command"]);
                            trace.Shells.Add(Data.Object(new {a,b,round=here,cmd,rc=item["exit_code"],@out=Text(item["aggregated_output"])}));
                            break;
                        case "FileChange":
                            trace.Patches.Add(Data.Object(new {a,b,round=here,files=Row(item["changes"]),ok=Text(item["status"])=="completed"}));
                            break;
                        case "UserMessage":
                            trace.Asks.Add(Data.Object(new {t,round=here,text=Content(item)}));
                            break;
                    }
                    break;
                }
                case "custom_tool_call" or "function_call":
                {
                    string src=Text(p["input"]);
                    if (src.Length==0) src=Text(p["arguments"]);
                    var call=Data.Object(new {a=t,b=(double?)null,think=t-(last ?? t),wait=0,round=here,name=Text(p["name"]),src,
                        @out="",images=0,step=(int?)null});
                    pending.Add(trace.Calls.Count);
                    trace.Calls.Add(call);
                    named[id]=call;
                    break;
                }
                case "custom_tool_call_output" or "function_call_output" when named.ContainsKey(id):
                {
                    var call=named[id];
                    call["b"]=t;
                    call["wait"]=t-call.N("a");
                    last=t;
                    var body=p["output"];
                    call["out"]=body.IsString() ? body.Str() : string.Join("\n",Blocks(body).Select(c=>Text(c["text"])));
                    call["images"]=Blocks(body).Count(c=>Text(c["type"])=="input_image");
                    break;
                }
                case "message" when Text(p["role"])=="assistant" && Text(p["phase"])=="commentary":
                    trace.Notes.Add(Data.Object(new {t,round=here,text=string.Join(" ",Blocks(p["content"]).Select(c=>Text(c["text"])))}));
                    break;
                case "token_count" when Row(p["rate_limits"])["primary"] is JsonObject {Count:>0} meter:
                    trace.Meter.Add(new JsonArray(t,meter["used_percent"]?.DeepClone()));
                    break;
                case "token_usage_record":
                {
                    var use=Row(p["usage"]);
                    var step=SessionTrace.Step(t,here);
                    step["calls"]=pending;
                    step["input"]=Count(use,"input_tokens");
                    step["cached"]=Count(use,"cached_input_tokens");
                    step["output"]=Count(use,"output_tokens");
                    step["reasoning"]=Count(use,"reasoning_output_tokens");
                    trace.Steps.Add(step);
                    pending=[];
                    break;
                }
            }
        }
        return trace.Finish();
    }
}
