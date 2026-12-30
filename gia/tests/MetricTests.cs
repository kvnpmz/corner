using System.Text.Json.Nodes;
using static Gia.Tests.MetricProject;

namespace Gia.Tests;

public sealed class MetricTests
{
    [Fact]
    public void ReproduceTheKnownSessionTotalsFromLocalInputs()
    {
        using var project=new MetricProject();
        string goose=project.At("goose.sqlite"),hash=Files.Sha(goose);
        var report=project.Cli("metrics","--episodes","12-12").O("episodes").O("12");
        var ep=report.O("computed");
        Assert.Equal(4,ep.I("prod_calls"));
        Assert.Equal(.01,ep.N("prod_input_M"));
        Assert.Equal(10,ep.N("prod_active_min"));
        Assert.Equal(1,ep.I("prod_turns"));
        Assert.Equal(1,ep.I("compactions"));
        Assert.Equal(.06,ep.N("busy_h"));
        Assert.Equal(2,ep.I("human_msgs"));
        Assert.Equal(.6,ep.N("poll_share"));
        Assert.Equal(2,ep.I("poll_calls"));
        Assert.Equal(.01,ep.N("poll_input_M"));
        Assert.Equal(.01,ep.N("prod_cached_M"));
        Assert.Equal(0,ep.N("read_input_M"));
        Assert.Equal(0,report.O("deltas_pct").N("prod_calls"));
        Assert.Equal(0,report.O("deltas_pct").N("poll_share"));
        Assert.Equal(hash,Files.Sha(goose));
        Assert.False(File.Exists(goose+"-journal"));
    }

    [Fact]
    public void RecordedTurnSecondsSurviveSleepAndRestarts()
    {
        using var project=new MetricProject();
        string other=Id.Replace('1','2');
        project.Rollout(duration:90000);
        project.Rollout(other,duration:90000);
        project.Registry($"[episodes.P12]\nsleep = [[{Start+60}, {Start+420}]]\n[episodes.P12.sessions]\ncodex.prod = [\"{Id}\",\"{other}\"]\n");
        var ep=project.Measured();
        Assert.Equal(8,ep.I("prod_calls"));
        Assert.Equal(3,ep.N("prod_active_min"));
        Assert.Equal([1.5,1.5],ep.A("prod_turn_minutes").Doubles());
        Assert.Equal(2,ep.I("backend_timed_turns"));
        Assert.Equal(17,ep.N("wall_minus_active_min"));
    }

    [Fact]
    public void ElapsedFallbackAlertsTheOperatorToLongGaps()
    {
        using var project=new MetricProject();
        project.Rollout(end:4200);
        string mapping=$"[episodes.P12.sessions]\ncodex.prod = \"{Id}\"\n";
        project.Registry(mapping);
        File.Delete(project.At("goose.sqlite"));
        var ep=project.Measured();
        Assert.Null(ep["human_msgs"]);
        Assert.Single(ep.A("review_gaps"));
        Assert.Equal(70,ep.N("prod_active_min"));
        project.Registry("[episodes.P12]\nsleep = [[\"2026-12-14T00:06:00Z\", \"2026-12-14T01:06:00Z\"]]\n"+mapping);
        ep=project.Measured();
        Assert.Equal(10,ep.N("prod_active_min"));
        Assert.Empty(ep.A("review_gaps"));
    }

    [Fact]
    public void ClaudeRestartsKeepDistinctReadsCacheAndBackgroundWait()
    {
        using var project=new MetricProject();
        var read=Reply(50,"a","tool_use",new { type="tool_use",id="r",name="Read" });
        project.Claude("first",Ask(10,"Make The Corner Part 12"),read,read,
            Ask(2050,new[]{new {type="tool_result",tool_use_id="r",content="hello"}}),
            new {timestamp=2051,type="system",subtype="compact_boundary"},
            new {timestamp=2051,type="user",message=new {content="context"},isCompactSummary=true},Reply(2070,"b"));
        project.Claude("second",Ask(4000,"Make The Corner Part 12"),
            Ask(4100,new[]{new {type="tool_result",tool_use_id="j"}},"job"),Reply(4110,"c"),
            Ask(4300,"<task-notification><task-id>job</task-id>"),Reply(4306,"d"));
        project.Registry("""
            [episodes.P12]
            sleep = [[50,2050]]
            [episodes.P12.sessions]
            claude.prod = ["first", "second"]
            goose.prod = ["S_PROD"]
            """);
        var ep=project.Measured();
        Assert.Equal(4,ep.I("prod_calls"));
        Assert.Equal(1288,ep.I("prod_input_tokens"));
        Assert.Equal(1200,ep.I("prod_cached_tokens"));
        Assert.Equal(80,ep.I("cache_write_tokens"));
        Assert.Equal(16,ep.I("reasoning_tokens"));
        Assert.Equal(28,ep.I("prod_output_tokens"));
        Assert.Equal([1,5.1],ep.A("prod_turn_minutes").Doubles());
        Assert.Equal(5,ep.I("read_text_bytes"));
        Assert.Equal(1,ep.I("read_calls"));
        Assert.Null(ep["poll_share"]);
        Assert.Equal(1,ep.I("compactions"));
        Assert.Equal(1,ep.I("human_msgs"));
        Assert.Equal(3.2,ep.N("background_wait_min"));
        Assert.Empty(ep.A("review_gaps"));
        Assert.Equal(["first","second"],project.Cli("metrics","--discover","12").O("claude").A("prod").Strings());
    }

    [Fact]
    public void InterruptedClaudeSessionsAreMeasuredInStartOrder()
    {
        using var project=new MetricProject();
        foreach (var (name,at,stop) in new[]{("z",10,"tool_use"),("a",9000,"end_turn")})
            project.Claude(name,Ask(at,"Make The Corner Part 12"),new {type="assistant",timestamp=at+60,
                message=new {id=name,model="opus",content=Array.Empty<object>(),stop_reason=stop,usage=new {input_tokens=42}}});
        Assert.Equal(["z","a"],project.Cli("metrics","--discover","12").O("claude").A("prod").Strings());
        project.Registry("[episodes.P12.sessions]\nclaude.prod = [\"z\", \"a\"]\n");
        var ep=project.Measured();
        Assert.True(ep.B("incomplete"));
        Assert.Equal([1d,1d],ep.A("prod_turn_minutes").Doubles());
        Assert.Equal(84,ep.I("prod_input_tokens"));
    }

    [Fact]
    public void TextAndAppendOnlyRecords()
    {
        using var project=new MetricProject();
        string text=project.Text("metrics","--episodes","12-12");
        Assert.True(text.Trim().Split('\n').Length<=25);
        Assert.Contains("P12 calls 4",text);
        Assert.Contains("poll 0.600",text);
        Assert.Contains("RESULT ok cmd=metrics",text);
        string path=project.At("episodes.jsonl");
        Assert.False(File.Exists(path));
        project.Text("metrics","--episodes","12-12","--write");
        Assert.Single(File.ReadAllLines(path));
        project.Text("metrics","--episodes","12-12","--write");
        var lines=File.ReadAllLines(path);
        Assert.Equal(2,lines.Length);
        var record=JsonNode.Parse(lines[0]).Obj();
        Assert.Equal(12,record.I("episode"));
        Assert.Equal(4,record.O("computed").I("prod_calls"));
    }

    [Fact]
    public void DiscoveryListsEachProductionBackendAndThePlanningLedger()
    {
        using var project=new MetricProject();
        string text=project.Text("metrics","--discover","12");
        Assert.True(text.Trim().Split('\n').Length<=25);
        Assert.Contains("[episodes.P12.sessions.codex]",text);
        Assert.Contains($"prod = \"{Id}\"",text);
        Assert.Contains("[episodes.P12.sessions.goose]",text);
        Assert.Contains("\"S_PLAN\"",text);
        Assert.Contains("\"S_PROD\"",text);
        Assert.Contains("RESULT ok cmd=metrics ep=12",text);
        project.Registry(project.Cli("metrics","--discover","12").S("toml"));
        Assert.Equal(4,project.Measured().I("prod_calls"));
    }

    [Theory]
    [InlineData("plan","Plan The Corner Part 12")]
    [InlineData("prod","Make The Corner Part 12")]
    [InlineData("prod","Let's make The Corner Part 12 in one session")]
    [InlineData("prod","Read /workspace/archive/python-corner/corner/part12/PROMPT.md and implement Part 12")]
    [InlineData("plan","Read the PLAN_NEXT.md file before the planning session for Part 12")]
    [InlineData("prod","Continue Part 12 from corner status 12 --resume --brief. Make a new review copy and stop.")]
    [InlineData("prod","I approve Part 12 for release, SHA-256 aaaa")]
    [InlineData("helper","Continue the Part 12 look and cast prep in films/corner")]
    [InlineData("helper","Turn the car of The Corner Part 12 into a prop")]
    [InlineData(null,"Audit The Corner Part 12, following /workspace/archive/python-corner/corner/AUDITING.md.")]
    [InlineData(null,"Audit The Corner Parts 12 to 15")]
    [InlineData(null,"Make Another Show Part 12")]
    [InlineData(null,"Make The Corner Part 121")]
    [InlineData("prod","Make GIA Part 12")]
    [InlineData("prod","Read films/12/brief.md and make Part 12")]
    public void ClassifyOnlyActualKickoffForms(string? expected,string text) => Assert.Equal(expected,Metrics.Kickoff(text,12));

    [Fact]
    public void StatusShowsTheSyntheticRollout()
    {
        using var project=new MetricProject();
        Files.Write(Path.Combine(project.Root,"films/12/card.md"),"# Part 12 • GIA • Example\n");
        Files.Write(Path.Combine(project.Root,"films/12/scene.lua"),"return {}\n");
        Contracts.Provision(project.Context,12);
        var report=project.Cli("status","12");
        Assert.Equal("in-production",report.S("stage"));
        var agent=report.O("agent");
        Assert.Equal(Id,agent.S("session"));
        Assert.Equal(4,agent.I("calls"));
        Assert.True(agent.B("waiting"));
        Assert.Equal(1,agent.I("compactions"));
        Assert.Contains("Agent 11111111",report.ToJsonString());
    }
}
