using System.Text.Json.Nodes;
using Microsoft.Data.Sqlite;

namespace Gia.Tests;

internal sealed class AuditProject : IDisposable
{
    public const long Start=1797249600;
    const string Pose="""
        def pose(who, f):
            lean = f / 30
            turn = lean * 2
            nod = turn - lean
            rest = 0
            return lean, turn, nod, rest
        """;
    public readonly MetricProject Records=new();
    public string Root=>Records.Root;
    public string PathTo(string file)=>Files.Inside(Root,file);
    public string Report=>PathTo(".cache/audit-26/report.md");
    public string Draft=>PathTo("benchmarks/AUDIT-26.md");
    public Context Ctx=>new(Program.Home,["--project",Root,"metrics"]);
    public static string Iso(int t)=>DateTimeOffset.FromUnixTimeSeconds(Start+t).ToString("yyyy-MM-dd'T'HH:mm:ss.fff'Z'");
    static string Make(int n)=>$"Make The Corner Part {n} from the brief in /workspace/archive/python-corner/corner/episodes/part{n}/PROMPT.md.";

    public void Dispose()=>Records.Dispose();

    sealed class Thread(string part)
    {
        public readonly string Id=part+"-1111-1111-1111-111111111111";
        public List<string> Rows=[];
        void Add(int t,string kind,object? fields=null)
        {
            var payload=fields==null ? new JsonObject() : Data.Object(fields);
            payload["type"]=kind;
            Rows.Add(Data.Object(new {timestamp=Iso(t),type="event_msg",payload}).ToJsonString(Files.Json));
        }
        void Use(int t,int input,int cached,int output) =>
            Add(t,"token_usage_record",new {usage=new {input_tokens=input,cached_input_tokens=cached,output_tokens=output}});
        public void Call(int a,int b,string cmd,string result,int input,int cached,int output,string name="exec",int images=0,string? patch=null)
        {
            string call="call"+Rows.Count;
            Add(a,"custom_tool_call",new {call_id=call,name,input=cmd});
            Use(a,input,cached,output);
            if (name=="exec" && patch==null)
                Add(b,"item_completed",new {item=new {type="CommandExecution",command=new[]{"sh","-lc",cmd},exit_code=0,aggregated_output=result},
                    started_at_ms=(Start+a)*1000,completed_at_ms=(Start+b)*1000});
            if (patch!=null)
                Add(b,"item_completed",new {item=new {type="FileChange",changes=new JsonObject { [patch]=new JsonObject() },status="completed"},
                    started_at_ms=(Start+a)*1000,completed_at_ms=(Start+b)*1000});
            var body=Data.Array(new[]{new {type="input_text",text=result}});
            for(int i=0;i<images;i++) body.Add(Data.Object(new {type="input_image"}));
            Add(b,"custom_tool_call_output",new {call_id=call,output=body});
        }
        public void Round(int a,int b,string text,int input,int cached,int output,Action? calls=null)
        {
            Add(a,"task_started");
            Add(a,"item_completed",new {item=new {type="UserMessage",content=new[]{new {type="text",text}}}});
            calls?.Invoke();
            Use(b-1,input,cached,output);
            Add(b,"task_complete",new {duration_ms=(b-a)*1000,last_agent_message="Done."});
        }
    }

    public AuditProject()
    {
        Files.Write(PathTo("gia.toml"),$"[series]\nname = \"GIA\"\n[paths]\ncorner = \"{Root}/corner\"\narchive = \"{Root}/archive\"\n");
        var sha=new Dictionary<int,string>();
        foreach (var (n,title) in new[]{(25,"Early Bus"),(26,"Late Bus")})
        {
            string master=PathTo($"corner/films/part{n}.mp4");
            Files.Write(master,"fictional master "+n);
            sha[n]=Files.Sha(master);
            Files.Write(Path.ChangeExtension(master,".md"),$"# The Corner • Part {n} • {title}\n\nDuration • 0:52.5\nSHA-256 • {sha[n]}\n");
            Files.Save(Path.ChangeExtension(master,".checks.json"),new {schema=2,contract=Contracts.Identity(n,true)});
        }
        Files.Write(PathTo("tools/corner/templates/directed-v1/prepare.py"),"number = @N@\n");
        Files.Write(PathTo("archive/part26/prepare.py"),"number = 26\n");
        Files.Write(PathTo("archive/part25/staging.py"),"import math\n\n\n"+Pose+"\n");
        Files.Write(PathTo("archive/part26/staging.py"),"\"\"\"Own scene.\"\"\"\nimport numpy as np\n\n\n"+Pose+"\n\n\ndef lamp(n, rate):\n    return np.arange(n) / rate\n");
        Files.Write(PathTo("archive/part26/cues.json"),"""
            {
                "shots":[{"id":"hook","at":0,"camera":"a"},{"id":"reply","at":"line.hook.end","camera":"b"},{"id":"end","at":90,"camera":"c"}],
                "cameras":{"a":[0,0,0,0,0,0,0],"b":{"to":[1,1,1,1,1,1,1]},"c":"own"},
                "moments":{"turn":"line.hook.end"},"actors":{"M":{"stand":[0,0],"idle":"calm"},"G":{"sit":[1,0]}},
                "actions":[["a","M","look","line.hook.start",{"to":"G"}],["b","G","nod",30,{"pitch":6}]]
            }
            """);
        Files.Write(PathTo("archive/part26/voices.json"),"""{"lines":{"hook":{},"reply":{}}}""");
        Files.Write(PathTo("archive/part26/checks/night/options.json"),"""{"hook":[1,2],"reply":[1,2,3]}""");
        Log(26,60,240,"build","voices",60,extra:"hook 0 1 4.0 Hello\naudition: 0 cached, 1 generated\nhook 0 2 2.0 Hello\naudition: 0 cached, 1 generated\n");
        Log(26,260,240,"prepare","--candidate",stages:new {scene=10,drawing=60,movie=200});
        Log(27,200,400,"prepare","--candidate",200);
        Thread first=new("25aaaaaa"),second=new("25bbbbbb"),film=new("26cccccc");
        first.Round(-9000,-8700,Make(25),5000,0,100);
        second.Round(-8000,-7900,$"I approve The Corner Part 25 for release, SHA-256 {sha[25]}.",900,0,50,()=>
            second.Call(-7960,-7940,"corner release 25","RESULT ok cmd=corner-release ep=25 secs=15.0",0,0,0));
        film.Round(0,600,Make(26),20000,18000,300,()=>
        {
            film.Call(60,61,"corner build 26 voices --wait 0","RESULT ok cmd=build ep=26 secs=0.5 state=running",10000,0,500);
            film.Call(100,200,"{\"cell_id\":\"3\"}","Script running with cell ID 3",12000,10000,50,"wait");
            film.Call(260,500,"corner prepare 26 --candidate","RESULT ok cmd=prepare ep=26 secs=240.0",15000,12000,100);
            film.Call(520,530,"ffmpeg -i episodes/part26/candidate.mp4 work/sheet.jpg","",16000,15000,200,images:2);
            film.Call(540,541,"apply","",18000,16000,1000,patch:"/workspace/archive/python-corner/corner/episodes/part26/staging.py");
        });
        film.Round(1000,1100,"Marv should wait | a little longer.",21000,1000,100);
        film.Round(2000,2060,"I approve "+sha[26],23000,22000,40,()=>
            film.Call(2010,2030,"corner release 26","RESULT ok cmd=corner-release ep=26 secs=18.0",22000,21000,60));
        film.Round(5000,5100,"Which of my films is the funniest?",24000,23000,400);
        foreach (var thread in new[]{first,second,film}) Files.Write(Records.Codex(thread.Id),string.Join('\n',thread.Rows)+"\n");
        using var db=new SqliteConnection(new SqliteConnectionStringBuilder {DataSource=Records.At("goose.sqlite"),Pooling=false}.ToString());
        db.Open();
        void Exec(string sql,params (string Key,object Value)[] args)
        {
            using var command=db.CreateCommand();
            command.CommandText=sql;
            foreach (var (key,value) in args) command.Parameters.AddWithValue("$"+key,value);
            command.ExecuteNonQuery();
        }
        void Message(string id,int t,string role,string text,Thread? thread=null)
        {
            string meta=thread==null ? "{}" : Data.Object(new {inference=new {provider="codex",providerSessionId=thread.Id}}).ToJsonString();
            string content=Data.Array(new[]{new {type="text",text}}).ToJsonString();
            Exec("INSERT INTO messages(session_id,role,content_json,created_timestamp,metadata_json) VALUES ($id,$role,$body,$t,$meta)",
                ("id",id),("role",role),("body",content),("t",Start+t),("meta",meta));
        }
        void Chat(string id,int t,string text,Thread? thread=null)
        {
            Exec("INSERT INTO sessions VALUES ($id,'chat','2026-12-14 12:00:00','')",("id",id));
            Message(id,t+1,"user",text);
            Message(id,t+9,"assistant","ok",thread);
        }
        Chat("MADE25",-9000,Make(25),first);
        Chat("SENT25",-8000,"I approve The Corner Part 25 for release, SHA-256 x",second);
        Chat("PLAN26",-900,"Plan The Corner Part 26, following PLAN_NEXT.md.");
        Chat("MADE26",0,Make(26),film);
        Chat("HELP26",700,"Look at the lamp in The Corner Part 26.");
        Chat("LOOK26",9000,"Audit The Corner Part 26, following /workspace/archive/python-corner/corner/AUDITING.md.");
        Message("MADE26",1001,"user","Wait longer.");
        Message("MADE26",2001,"user","I approve");
        Message("MADE26",5001,"user","Which?");
    }

    void Log(int n,int a,int secs,string cmd,string mode,int wait=0,object? stages=null,string extra="")
    {
        string cli=PathTo($"archive/part{n}/checks/cli");
        Directory.CreateDirectory(cli);
        File.AppendAllText(Path.Combine(cli,"events.jsonl"),Data.Object(new {ts=Iso(a+secs),cmd,ep=n,mode,secs,result="ok",stages=stages ?? new {}}).ToJsonString()+"\n");
        string stamp=DateTimeOffset.FromUnixTimeSeconds(Start+a).ToString("yyyyMMdd'T'HHmmss'Z'");
        string queue=wait==0 ? "" : $"[{Iso(a)}] queued for a slot\n[{Iso(a+wait)}] slot acquired\n";
        Files.Write(Path.Combine(cli,$"{cmd}-{stamp}.log"),$"\n[{Iso(a)}] $ sh build.sh\n"+queue+extra);
    }

    public JsonObject Run(int expected,params string[] command)
    {
        var output=new StringWriter();
        int status=Program.Dispatch(Program.Home,["--project",Root,..command,"--json"],output);
        Assert.True(status==expected,$"expected {expected}, got {status}\n{output}");
        return JsonNode.Parse(output.ToString()).Obj();
    }

    public JsonObject Measure()=>Run(0,"metrics","--audit","26","--against","25");

    public Dictionary<string,(long,string)> Snapshot()=>Directory.EnumerateFiles(Root,"*",SearchOption.AllDirectories)
        .Where(file=>!Path.GetRelativePath(Root,file).StartsWith(".cache/",StringComparison.Ordinal))
        .Order(StringComparer.Ordinal).ToDictionary(path=>Path.GetRelativePath(Root,path),path=>(File.GetLastWriteTimeUtc(path).Ticks,Files.Sha(path)));
}
