using System.Text.Json.Nodes;
using static Gia.Tests.MetricProject;

namespace Gia.Tests;

public sealed class SessionTests
{
    [Fact]
    public void CodexJoinsOutputsCompactionAndMeterToTheSameRound()
    {
        using var project=new MetricProject();
        string path=project.Codex();
        string extra="""
            {"timestamp":1797207001,"type":"event_msg","payload":{"type":"task_started"}}
            {"timestamp":1797207002,"type":"event_msg","payload":{"type":"item_completed","started_at_ms":1797207001050,"completed_at_ms":1797207001990,"item":{"type":"ContextCompaction"}}}
            {"timestamp":1797207002,"type":"token_usage_record","payload":{"usage":{"input_tokens":40,"reasoning_output_tokens":4}}}
            {"timestamp":1797207004,"type":"event_msg","payload":{"type":"item_completed","item":{"type":"CommandExecution","command":["sh","-c","gia status 12"],"exit_code":0,"aggregated_output":"ok"}}}
            {"timestamp":1797207005,"type":"event_msg","payload":{"type":"item_completed","item":{"type":"FileChange","status":"completed","changes":{"script.md":{"type":"update"}}}}}
            {"timestamp":1797207006,"type":"event_msg","payload":{"type":"turn_aborted","duration_ms":2500}}
            {
            """;
        File.AppendAllText(path,extra);
        var (source,data)=SessionSources.Trace(project.Context,"codex",Id[..8],[]);
        Assert.Equal(path,source);
        var trace=data.Obj();
        Assert.Equal(2,trace.A("rounds").Count);
        Assert.Equal(2.5,trace.A("rounds")[1].Obj().N("secs"));
        Assert.Equal("Done.",trace.A("rounds")[0].Obj().S("reply"));
        Assert.Equal(5,trace.A("steps").Count);
        Assert.Equal("fold",trace.A("steps")[4].Obj().S("kind"));
        Assert.Equal(4,trace.A("steps")[4].Obj().I("reasoning"));
        Assert.Equal(3,trace.A("calls").Count);
        Assert.Equal([1d],trace.A("steps")[1].Obj().A("calls").Doubles());
        Assert.Equal(1,trace.A("calls")[1].Obj().I("step"));
        Assert.Equal(1,trace.A("calls")[1].Obj().N("wait"));
        Assert.Equal(1,trace.A("calls")[1].Obj().N("think"));
        Assert.Equal("part12/x.py:1: foo",trace.A("calls")[1].Obj().S("out"));
        Assert.Equal("gia status 12",Assert.Single(trace.A("shells")).Obj().S("cmd"));
        Assert.True(Assert.Single(trace.A("patches")).Obj().B("ok"));
        Assert.Equal("I will inspect the log.",Assert.Single(trace.A("notes")).Obj().S("text"));
        Assert.Equal(17.5,Assert.Single(trace.A("meter")).Arr()[1].Num());
        Assert.Equal("Make The Corner Part 12 synthetic",Assert.Single(trace.A("asks")).Obj().S("text"));
    }

    [Fact]
    public void ClaudeStepsFollowStreamingAndReusedMessagesAcrossThreads()
    {
        using var project=new MetricProject();
        var bash=new {type="tool_use",id="t1",name="Bash",input=new {command="gia build 12 prep"}};
        var edit=new {type="tool_use",id="t2",name="Edit",input=new {file_path="script.md",new_string="Ready."}};
        var final=Reply(340,"m3","end_turn",new {type="text",text="Ready."});
        project.Claude("first",
            Ask(10,"Make The Corner Part 12"),
            Reply(30,"m1","tool_use",new {type="text",text="Starting."}),
            Reply(31,"m1","tool_use",bash,edit),
            Ask(61,new object[]{new {type="tool_result",tool_use_id="t1",content=new object[]{new {type="text",text="ok"},new {type="image"}}},
                new {type="tool_result",tool_use_id="t2",content="saved"}}),
            Reply(70,"m2","end_turn",new {type="text",text="Waiting."}),
            Ask(310,"<task-notification>done</task-notification>"),final,
            Ask(3010,"I approve it"),Reply(3020,"m4","end_turn",new {type="text",text="Released."}));
        project.Claude("second",Ask(3100,"Continue Part 12 with gia status"),final,Reply(3200,"m5"));
        var seen=new HashSet<string>();
        var trace=SessionSources.Trace(project.Context,"claude","fir",seen).Trace.Obj();
        Assert.Equal([330d,10d],trace.A("rounds").OfType<JsonObject>().Select(t=>t.N("secs")).ToArray());
        Assert.Equal(4,trace.A("steps").Count);
        Assert.All(trace.A("steps").OfType<JsonObject>(),step=>Assert.Equal((322,300,7),(step.I("input"),step.I("cached"),step.I("output"))));
        Assert.Equal([21d,0d],trace.A("calls").OfType<JsonObject>().Select(call=>call.N("think")).ToArray());
        Assert.Equal([30d,30d],trace.A("calls").OfType<JsonObject>().Select(call=>call.N("wait")).ToArray());
        Assert.Equal(["Make The Corner Part 12","I approve it"],trace.A("asks").OfType<JsonObject>().Select(a=>a.S("text")).ToArray());
        Assert.Equal(0,Assert.Single(trace.A("shells")).Obj().I("call"));
        Assert.Equal(1,Assert.Single(trace.A("patches")).Obj().I("call"));
        Assert.Equal("ok",trace.A("calls")[0].Obj().S("out"));
        Assert.Equal(1,trace.A("calls")[0].Obj().I("images"));
        Assert.Equal("""{"file_path": "script.md", "new_string": "Ready."}""",trace.A("calls")[1].Obj().S("src"));
        Assert.Equal([0d,1d],trace.A("steps")[0].Obj().A("calls").Doubles());
        Assert.Single(SessionSources.Trace(project.Context,"claude","second",seen).Trace.Obj().A("steps"));
        Assert.Equal(5,seen.Count);
        project.Registry("[episodes.P12.sessions]\nclaude.prod=['first','second']\n");
        Assert.Equal(5,project.Measured().I("prod_calls"));
    }

    [Fact]
    public void SkipSidechainsSyntheticRepliesAutomaticContextAndCommandText()
    {
        using var project=new MetricProject();
        project.Claude("helper",
            Ask(1,"<local-command-caveat>settings"),
            new {timestamp=2,type="user",isSidechain=true,message=new {content="Make The Corner Part 12"}},
            new {timestamp=3,type="user",isMeta=true,message=new {content="Make The Corner Part 12"}},
            Ask(4,"Plan The Corner Part 12"),
            new {timestamp=5,type="assistant",message=new {model="<synthetic>",id="a",usage=new {input_tokens=5}}},
            Reply(6,"b"));
        var groups=project.Cli("metrics","--discover","12").O("claude");
        Assert.Equal(["helper"],groups.A("plan").Strings());
        Assert.Empty(groups.A("prod"));
        var trace=SessionSources.Trace(project.Context,"claude","helper",[]).Trace.Obj();
        Assert.Single(trace.A("rounds"));
        Assert.Single(trace.A("steps"));
        Assert.Equal(2,trace.A("rounds")[0].Obj().N("secs"));
    }

    [Fact]
    public void GooseBackendsAndLedgerAreReadOnlyAndDeduplicated()
    {
        using var project=new MetricProject();
        project.Sql("""
            INSERT INTO messages VALUES
              (7,'S_PROD','assistant','[]',1797206811,'{"inference":{"provider":"claude-acp","providerSessionId":"restart"}}'),
              (8,'S_PROD','assistant','[]',1797206812,'{"inference":{"provider":"claude-acp","providerSessionId":"restart"}}'),
              (9,'S_PROD','assistant','[]',1797206813,'{"inference":{"provider":"codex-acp","providerSessionId":"linked"}}'),
              (10,'S_PROD','user','[{"type":"text","text":"first"},{"type":"text","text":"second"}]',1797206814,NULL),
              (11,'S_PROD','user','[{"type":"text","text":"<turn-context>only</turn-context>"}]',1797206815,NULL);
            INSERT INTO usage_ledger VALUES
              (1,'S_PROD',1797206811,'gpt-6.3-astra',1.25),
              (2,'S_PROD',1797206814,'other',0.35),
              (3,'S_PROD',1797206820,'gpt-6.3-astra',2.15);
            """);
        string db=project.At("goose.sqlite"),before=Files.Sha(db);
        var report=project.Cli("metrics","--discover","12");
        Assert.Equal(["restart"],report.O("claude").A("prod").Strings());
        Assert.Equal([Id,"linked"],report.O("codex").A("prod").Strings());
        var (said,cost,models)=SessionSources.Spending(project.Context,["S_PROD"],Start+411,Start+414);
        Assert.Equal(1,said);
        Assert.Equal(1.6,cost,9);
        Assert.Equal(["gpt-6.3-astra","other"],models);
        Assert.Equal(3.4,SessionSources.AstraCost(project.Context,["S_PROD","S_PROD"]));
        var metrics=project.Measured();
        Assert.Equal(4,metrics.I("human_msgs"));
        Assert.Equal(before,Files.Sha(db));
        Assert.Single(Directory.GetFiles(project.At("."),"goose.sqlite*"));
    }

    [Fact]
    public void GooseWorkspaceMergesOverlapsAndUsesTheFixedClockForAnOpenWindow()
    {
        using var project=new MetricProject();
        project.Sql("""
            INSERT INTO messages VALUES
              (7,'S_PROD','user','[{"type":"text","text":"in window"}]',1797206430,NULL),
              (8,'S_PROD','assistant','[]',1797206540,NULL),
              (9,'S_PLAN','assistant','[]',1797206931,NULL);
            """);
        project.Registry($"[windows]\nP12='2026-12-14 00:00'\n[episodes.P12.sessions]\ncodex.prod='{Id}'\n");
        var ep=Metrics.Compute(project.Context,[12],Start+240)[0].O("computed");
        Assert.Equal("2026-12-14T00:04:00Z",ep.S("window_end"));
        Assert.Equal(.06,ep.N("busy_h"));
        Assert.Equal(2,ep.I("human_msgs"));
        project.Registry($"[windows]\nP12='2026-12-14 00:00'\nP13='2026-12-14 00:02'\n[episodes.P12.sessions]\ncodex.prod='{Id}'\n");
        ep=Metrics.Compute(project.Context,[12],Start+240)[0].O("computed");
        Assert.Equal("2026-12-14T00:02:00Z",ep.S("window_end"));
        Assert.Equal(.03,ep.N("busy_h"));
    }

    [Theory]
    [InlineData("range is reversed","9-5")]
    [InlineData("range is too wide","1-52")]
    [InlineData("must look like","1,2")]
    public void RejectInvalidRanges(string reason,string range)
    {
        var error=Assert.Throws<Failure>(()=>Metrics.ParseEpisodes(range));
        Assert.Equal(2,error.Code);
        Assert.Contains(reason,error.Message);
        Assert.Equal([5,6,7],Metrics.ParseEpisodes(" 5 - 7 ")!);
        Assert.Null(Metrics.ParseEpisodes(null));
    }

    [Fact]
    public void RegistryHandlesDottedKeysNestedArraysMissingFilesAndInvalidSleep()
    {
        using var project=new MetricProject();
        File.Delete(project.At("sessions.toml"));
        Assert.Empty(Metrics.Registry(project.Context).O("episodes"));
        Assert.Equal(4,Assert.Throws<Failure>(()=>Metrics.Run(project.Context)).Code);
        project.Registry($"[episodes.P12]\nsleep = [\n [0,10], [10,20],\n]\nsessions = {{ codex = {{ prod='{Id}' }} }}\n");
        Assert.Equal(4,project.Measured().I("prod_calls"));
        project.Registry($"[episodes.P12]\nsleep = [[0,11],[10,20]]\n[episodes.P12.sessions]\ncodex.prod = '{Id}'\n");
        Assert.Contains("non-overlapping",Assert.Throws<Failure>(()=>Metrics.Run(project.Context)).Message);
        project.Registry("[episodes.P12]\nsleep = [[0,11]\n");
        Assert.Contains("line",Assert.Throws<Failure>(()=>Metrics.Registry(project.Context)).Message);
        project.Registry("[episodes.P12]\nsleep=[]\nsleep=[]\n");
        Assert.Contains("duplicate",Assert.Throws<Failure>(()=>Metrics.Registry(project.Context)).Message);
    }

    [Fact]
    public void AmbiguousPrefixesDuplicateThreadsAndLinksCannotSelectAnotherFile()
    {
        using var project=new MetricProject();
        string other=Id[..8]+Id[8..].Replace('1','2');
        project.Rollout(other);
        foreach (string name in new[]{Id[..8],"../session_index","/etc/invalid","*","."})
            Assert.Null(SessionSources.Trace(project.Context,"codex",name,[]).Path);
        project.Registry($"[episodes.P12.sessions]\ncodex.prod=['{Id}','{Id[..12]}']\n");
        Assert.Contains("duplicate production",Assert.Throws<Failure>(()=>Metrics.Run(project.Context)).Message);
        Directory.CreateDirectory(project.At("claude"));
        File.CreateSymbolicLink(project.At("claude/link.jsonl"),project.Codex());
        Assert.Null(SessionSources.Trace(project.Context,"claude","link",[]).Path);
        project.Registry("[episodes.P12.sessions]\nclaude.prod='link'\n");
        Assert.Equal(4,Assert.Throws<Failure>(()=>Metrics.Run(project.Context)).Code);
    }

    [Fact]
    public void PreserveLiteralToolTextAndIgnoreMalformedLines()
    {
        using var project=new MetricProject();
        string path=project.At("claude/scene.jsonl");
        Files.Write(path,"""
            {"type":"user","timestamp":1,"type":"user","message":{"content":"bad"}}
            {"type":"user","timestamp":2,"isMeta":null,"message":{"content":"valid"}}
            {"type":"assistant","timestamp":3,"isSidechain":null,"message":{"id":"m","content":[{"type":"tool_use","name":"Bash","id":"i","input":{"command":"cat 'ß'","other":["x\n😀",true,null]}}]}}
            {"type":"user","timestamp":4,"message":{"content":[{"type":"tool_result","tool_use_id":"i","is_error":null,"content":"bytes"}]}}
            """);
        var trace=SessionSources.Trace(project.Context,"claude","scene",[]).Trace.Obj();
        Assert.Equal("valid",Assert.Single(trace.A("asks")).Obj().S("text"));
        Assert.Equal("""{"command": "cat '\u00df'", "other": ["x\n\ud83d\ude00", true, null]}""",Assert.Single(trace.A("calls")).Obj().S("src"));
        Assert.Equal(0,Assert.Single(trace.A("shells")).Obj().I("rc"));
    }

    [Fact]
    public void InvalidAuditOptionsAndLinkedOutputsDoNotWrite()
    {
        using var project=new MetricProject();
        Assert.Equal(2,Program.Dispatch(project.Root,["metrics","--draft"],new StringWriter()));
        Assert.Equal(2,Program.Dispatch(project.Root,["metrics","--against","8-9"],new StringWriter()));
        Assert.Equal(2,Program.Dispatch(project.Root,["metrics","--audit","2-1"],new StringWriter()));
        Assert.Equal(2,Program.Dispatch(project.Root,["metrics","--audit","10","--against","?!"],new StringWriter()));
        string path=project.At("episodes.jsonl");
        Assert.False(File.Exists(path));
        string target=project.At("keep.jsonl");
        Files.Write(target,"original");
        File.CreateSymbolicLink(path,target);
        Assert.Equal(3,Program.Dispatch(project.Root,["metrics","--write"],new StringWriter()));
        Assert.Equal("original",File.ReadAllText(target));
    }
}
