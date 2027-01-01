using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
public sealed class StatusSteps : IDisposable
{
    readonly JobProject project=new();
    IDisposable? held;
    JsonObject status=null!,advice=null!;
    readonly string approved=new('a',64);
    string explanation="direction-stale";

    public void Dispose()
    {
        held?.Dispose();
        project.Dispose();
    }

    [Given("different episodes have review notes")]
    public void Several()
    {
        project.Install(26);
        Files.Write(project.FileAt(26,"notes.md"),"Other episode only.");
        Files.Write(project.FileAt(33,"notes.md"),$"## Candidate {approved}\nPrevious review.\n## Candidate {new string('b',64)}\nNew review for our film.");
        Files.Write(project.FileAt(33,"brief.md"),"## This film\n### Story\nFirst look.\n### Fixed\nUse the original take.\n### References\nThe last door.\n## How to work\nRead it.");
        Files.Save(project.FileAt(33,"out/performance.json"),new[]{new {id="flag",start=4,end=85,speaker="M",text="Yes."}});
        Files.Save(project.FileAt(33,"out/shots.json"),new {frames=90,shots=new[]{new{id="open",start=0,end=90}}});
        Files.Save(project.FileAt(33,"out/checks/evidence-index.json"),new {warnings=new[]{new {check="screening",message="Look at the wrist."}}});
    }

    [Given("a job is already running")]
    public void Busy()
    {
        var ctx=project.Context();
        held=Locks.Film(ctx,33);
        JobProject.Simulated(ctx,["build","33","prep"],"prep",Jobs.Cli(ctx,33,"build-busy.log"));
        explanation="job-running";
    }

    [Given("a matching delivery stopped partway")]
    public void Delivery()
    {
        Files.Write(project.FileAt(33,"out/release/journal.jsonl"),Data.Object(new {sha=approved,step="promoted"}).ToJsonString()+"\n");
        explanation="delivery-incomplete";
    }

    [Given("approval and available movie disagree")]
    public void Mismatch()
    {
        Files.Save(project.FileAt(33,"out/checks/release/state.json"),new {steps=new {approve=new {status="ok",approved_sha256=approved}}});
        Files.Write(project.FileAt(33,"out/candidate_33.mp4"),"A replacement");
        explanation="approval-stale";
    }

    [When("a new session asks for status and recovery guidance for that episode")]
    public void Read()
    {
        status=project.Run(0,"status","33","--resume");
        advice=project.Run(0,"explain",explanation,"--episode","33");
        Assert.Equal(33,status.I("episode"));
        Assert.Equal(explanation,advice.S("match"));
        Assert.Equal(status.S("next_hint"),Assert.Single(status.A("next")).Str());
    }

    [Then("it sees recent notes scoped to the selected episode")]
    public void Notes()
    {
        var info=status.O("resume");
        Assert.Equal("New review for our film.",info.S("notes_tail"));
        Assert.DoesNotContain("Other episode",status.ToJsonString());
        Assert.DoesNotContain("Previous review",status.ToJsonString());
        Assert.Equal("Use the original take.",Assert.Single(info.A("fixed")).Str());
        Assert.Equal("The last door.",Assert.Single(info.A("references")).Str());
        Assert.Equal("flag",Assert.Single(info.A("lines")).Arr()[0].Str());
        Assert.Equal("open",Assert.Single(info.A("shots")).Str());
        Assert.Equal("Look at the wrist.",Assert.Single(info.A("warnings")).Obj().S("message"));
        var brief=project.Run(0,"status","33","--resume","--brief").O("resume");
        Assert.False(brief.ContainsKey("shots"));
        Assert.Equal(info.S("notes_tail"),brief.S("notes_tail"));
        Assert.Equal("Other episode only.",project.Run(0,"status","26","--resume","--brief").O("resume").S("notes_tail"));
    }

    [Then("it sees how to rejoin the job")]
    public void Rejoin()
    {
        Assert.Contains("gia build 33 prep to attach",status.S("next_hint"));
        Assert.Equal("running",status.O("job").S("state"));
        Assert.Equal("gia build 33 prep",Assert.Single(advice.A("fixes")).Str());
    }

    [Then("it sees how to continue with its approved hash")]
    public void Continue()
    {
        Assert.StartsWith("gia release 33 --sha "+approved,status.S("next_hint"));
        Assert.Equal("gia release 33 --sha "+approved,Assert.Single(advice.A("fixes")).Str());
        Assert.DoesNotContain("gia prepare",status.ToJsonString());
    }

    [Then("it sees a stop for the owner instead of a rebuild")]
    public void Stop()
    {
        Assert.Equal("owner",status.S("waiting"));
        Assert.StartsWith("stop, tell the owner",status.S("next_hint"));
        Assert.Contains(approved[..12],status.S("next_hint"));
        Assert.Equal(approved,status.O("resume").S("approved"));
        Assert.Empty(advice.A("fixes"));
        Assert.Contains("owner",advice.S("stop"));
        Assert.DoesNotContain("gia build",status.S("next_hint"));
    }
}

public sealed class StatusTests
{
    [Fact]
    public void LatestReportDistinguishesCutOffVerificationFromALiveOrFinishedRun()
    {
        using var project=new JobProject();
        var ctx=project.Context();
        string file=Jobs.Cli(ctx,33,"verify-round.json");
        var report=Data.Object(new {steps=new object[]{new {status="pass"},new {status="running",group="episode",name="test_tea"}},total=4,changed=true,reused=1});
        Files.Save(file,report);
        var answer=project.Run(0,"status","--brief");
        Assert.Equal("cut off",answer.O("verify").S("result"));
        Assert.Equal("1/4 episode/test_tea",answer.O("verify").S("progress"));
        report["failed"]=report.A("steps")[1]!.DeepClone();
        report["result"]="fail";
        Files.Save(file,report);
        answer=project.Run(0,"status","--brief");
        Assert.Contains("gia verify 33 --changed",answer.S("next_hint"));
        Assert.Equal("episode/test_tea",answer.O("verify").S("failed"));
        Assert.Equal(33,answer.I("episode"));
        project.Run(2,"status","--watch","NaN");
    }

    [Fact]
    public void RecheckTheCauseAndOfferOnlyAnApplicableRepair()
    {
        using var project=new JobProject();
        var categories=project.Run(0,"explain").A("catalogue").Select(o=>o.Obj().S("key")).ToArray();
        Assert.Equal(categories.Distinct(),categories);
        Assert.Contains("approval-stale",categories);
        var answer=project.Run(0,"explain","production evidence missing or stale ep=33");
        Assert.False(answer.O("live").B("true"));
        Assert.Equal("candidate-missing",answer.O("live").S("instead"));
        Assert.Equal("production-stale",answer.S("match"));
        Assert.Equal("gia prepare 33 --candidate",Assert.Single(answer.A("next")).Str());
        var unknown=project.Run(0,"explain","unfamiliar condition","--episode","33");
        Assert.Null(unknown["match"]);
        Assert.Equal("gia status 33",Assert.Single(unknown.A("next")).Str());
    }
}
