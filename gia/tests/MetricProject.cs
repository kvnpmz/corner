using Microsoft.Data.Sqlite;
using System.Text.Json.Nodes;

namespace Gia.Tests;

internal sealed class MetricProject : IDisposable
{
    public const string Id="11111111-1111-1111-1111-111111111111";
    public const long Start=1797206400;
    public string Root { get; }=Directory.CreateDirectory(Files.Inside(Program.Home,".build","tmp",Path.GetRandomFileName())).FullName;
    public string At(string name) => Files.Inside(Root,"metrics",name);
    public string Codex(string id=Id) => At($"codex/2026/12/14/rollout-2026-12-14T00-00-00-{id}.jsonl");
    public Context Context => new(Root,["metrics"]);

    public MetricProject()
    {
        Files.Write(Path.Combine(Root,"gia.toml"),"[series]\nname = \"GIA\"\n[paths]\ncorner = \""+Root+"/archive\"\n");
        Rollout();
        Files.Write(At("session_index.jsonl"),"""{"id":"11111111-1111-1111-1111-111111111111","thread_name":"Make The Corner Part 12"}"""+"\n");
        Registry("""
            [windows]
            P12 = "2026-12-14 00:00"
            [episodes.P12.sessions.codex]
            prod = "11111111-1111-1111-1111-111111111111"
            [episodes.P12.sessions.goose]
            plan = ["S_PLAN"]
            prod = ["S_PROD"]
            """);
        Files.Save(At("baseline.json"),new
        {
            episodes=new { P12=new { prod_calls=4,prod_input_M=.01,prod_active_min=10,busy_h=.06,human_msgs=2 } },
            token_attribution_input_by_trigger=new { P12=new { poll_wait=new { share=.6 } } }
        });
        Sql("""
            CREATE TABLE sessions(id TEXT PRIMARY KEY,name TEXT,created_at TEXT,updated_at TEXT);
            CREATE TABLE messages(id INTEGER PRIMARY KEY,session_id TEXT,role TEXT,content_json TEXT,created_timestamp INTEGER,metadata_json TEXT);
            CREATE TABLE usage_ledger(id INTEGER PRIMARY KEY,session_id TEXT,created_timestamp INTEGER,model TEXT,cost REAL);
            INSERT INTO sessions VALUES
                ('S_PLAN','Plan The Corner Part 12','2026-12-14 00:00:00','2026-12-14 00:00:20'),
                ('S_PROD','Make The Corner Part 12','2026-12-14 00:00:10','2026-12-14 00:00:15');
            INSERT INTO messages VALUES
                (1,'S_PLAN','user','[{"type":"text","text":"<turn-context>noise</turn-context>\nhello"}]',1797206410,NULL),
                (2,'S_PLAN','assistant','[{"type":"text","text":"working"}]',1797206420,NULL),
                (3,'S_PLAN','user','[{"type":"text","text":"Conversation context from goose\nold"}]',1797206630,NULL),
                (4,'S_PLAN','user','[{"type":"toolResponse","id":"x","result":"y"}]',1797206631,NULL),
                (5,'S_PROD','user','[{"type":"text","text":"update?"}]',1797206800,NULL),
                (6,'S_PROD','assistant','[{"type":"text","text":"ok"}]',1797206810,NULL);
            """);
    }

    public void Sql(string sql)
    {
        using var db=new SqliteConnection(new SqliteConnectionStringBuilder {DataSource=At("goose.sqlite"),Pooling=false}.ToString());
        db.Open();
        using var command=db.CreateCommand();
        command.CommandText=sql;
        command.ExecuteNonQuery();
    }

    public void Rollout(string id=Id,int end=600,int? duration=null,string title="Make The Corner Part 12 synthetic")
    {
        var rows=new List<string>();
        void Add(double at,string type,object payload)
        {
            var when=DateTimeOffset.FromUnixTimeSeconds(Start).AddSeconds(at);
            rows.Add(Data.Object(new { timestamp=when.ToString("yyyy-MM-dd'T'HH:mm:ss.fff'Z'"),type,payload }).ToJsonString(Files.Json));
        }
        void Step(double at,int n,int cached,int reasoning=0) =>
            Add(at,"token_usage_record",new { usage=new {input_tokens=n*1000,cached_input_tokens=cached,output_tokens=n*10,reasoning_output_tokens=reasoning} });
        Add(0,"session_meta",new {session_id=id,id});
        Add(.1,"event_msg",new {type="task_started"});
        Add(.2,"event_msg",new {type="item_completed",item=new {type="UserMessage",content=new[]{new {type="text",text=title}}}});
        Add(1,"response_item",new {type="message",role="assistant",phase="commentary",content=new[]{new {text="I will inspect the log."}}});
        Add(2,"response_item",new {type="custom_tool_call",call_id="call_1",name="exec",input="tail -5 out/part12/verification/x.log"});
        Step(2.1,1,900,2);
        Add(3,"response_item",new {type="custom_tool_call_output",call_id="call_1",output=new[]{new {type="input_text",text="log tail"}}});
        Add(4,"response_item",new {type="custom_tool_call",call_id="call_2",name="exec",input="rg -n foo part12/x.py"});
        Step(4.1,2,1800);
        Add(5,"response_item",new {type="custom_tool_call_output",call_id="call_2",output=new[]{new {type="input_text",text="part12/x.py:1: foo"}}});
        Add(6,"response_item",new {type="function_call",call_id="call_3",name="wait",arguments="{}"});
        Step(6.1,3,2800,3);
        Add(7,"response_item",new {type="function_call_output",call_id="call_3",output=""});
        Add(8,"response_item",new {type="message",role="assistant",content=new[]{new {text="Everything passed."}}});
        Step(8.1,4,3900);
        Add(300,"compacted",new {message=""});
        Add(end,"event_msg",new {type="task_complete",duration_ms=duration,last_agent_message="Done."});
        Add(end+.1,"event_msg",new {type="token_count",rate_limits=new {primary=new {used_percent=17.5}}});
        Files.Write(Codex(id),string.Join('\n',rows)+"\n");
    }

    public static object Ask(int at,object words,string? task=null) =>
        new { timestamp=at,type="user",message=new {content=words},toolUseResult=new {backgroundTaskId=task} };

    public static object Reply(int at,string id,string stop="end_turn",params object[] blocks) => new
    {
        timestamp=at,type="assistant",message=new
        {
            content=blocks,model="opus",id,stop_reason=stop,
            usage=new {input_tokens=2,cache_creation_input_tokens=20,cache_read_input_tokens=300,
                output_tokens=7,output_tokens_details=new {thinking_tokens=4}}
        }
    };

    public void Claude(string id,params object[] events) =>
        Files.Write(At($"claude/{id}.jsonl"),string.Concat(events.Select(row=>Data.Object(row).ToJsonString(Files.Json)+"\n")));

    public void Registry(string content) => Files.Write(At("sessions.toml"),content);

    public JsonObject Cli(params string[] args)
    {
        var output=new StringWriter();
        int code=Program.Dispatch(Root,[..args,"--json"],output);
        Assert.True(code==0,output.ToString());
        return JsonNode.Parse(output.ToString()).Obj();
    }

    public JsonObject Measured() => Cli("metrics","--episodes","12").O("episodes").O("12").O("computed");

    public string Text(params string[] args)
    {
        var output=new StringWriter();
        int code=Program.Dispatch(Root,args,output);
        Assert.True(code==0,output.ToString());
        return output.ToString();
    }

    public void Dispose() => Directory.Delete(Root,true);
}
