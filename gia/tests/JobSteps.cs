using System.Diagnostics;
using System.Text.Json.Nodes;
using Reqnroll;
using static Gia.Tests.JobProject;

namespace Gia.Tests;

[Binding]
public sealed class JobSteps : IDisposable
{
    readonly JobProject project=new();
    JsonObject answer=null!,initial=null!;
    int[] children=[];
    int[] actors=[];
    IDisposable? held;
    readonly List<string> announced=[];
    string Id => initial.O("resources").S("id");

    public void Dispose() { held?.Dispose(); project.Dispose(); }

    [Given("a job is still running when its client stops waiting")]
    public void LeftBehind()
    {
        using var caller=project.Start("build","33","voices","--wait","15");
        Until(()=>project.Attempts().Length>0);
        initial=project.Job();
        caller.Kill();
        Assert.True(caller.WaitForExit(3000));
        Assert.True(Alive(initial.I("pid")));
        Assert.True(Alive(initial.I("worker")));
        Assert.True(Locks.Held(project.Context(),Locks.FilmKey(33)));
    }

    [When("the same episode and work are requested again")]
    public void Join()
    {
        answer=project.Run(0,"build","33","voices","--wait","0");
        Assert.Contains("(attached)",answer.A("summary")[0].Str());
        Assert.Equal(initial.S("log"),answer.S("log"));
    }

    [Then("the request joins that job and can collect its result")]
    public void Collect()
    {
        Assert.Equal(Id,project.Job().O("resources").S("id"));
        Assert.Single(project.Attempts());
        Assert.False(project.Job().B("reported"));
    }

    [Then("an incompatible writer for the episode is refused while the lock is held")]
    public void Refused()
    {
        Assert.Equal("refused",project.Run(3,"build","33","prep").S("result"));
        Assert.Equal(Id,project.Job().O("resources").S("id"));
    }

    [Then("a wait exceeding the configured maximum is a usage error")]
    public void Maximum()
    {
        var invalid=project.Run(2,"build","33","voices","--wait","281");
        Assert.Contains("at most 280",invalid.A("errors")[0].Str());
        project.Run(2,"build","33","voices","--wait","-1");
    }

    [Then("a positive wait expiring before completion or the requested stage returns exit 5 and state running")]
    public void Expiry()
    {
        var reply=project.Run(5,"build","33","voices","--wait","1","--until","movie");
        Assert.False(reply.B("ok"));
        Assert.Equal("running",reply.S("result"));
        Assert.Equal("running",reply.S("state"));
    }

    [Then("an explicit detach or zero-second job submission can succeed with state running")]
    public void Detach()
    {
        foreach (var reply in new[]{answer,project.Run(0,"build","33","voices","--detach")})
        {
            Assert.True(reply.B("ok"));
            Assert.Equal("running",reply.S("state"));
        }
        project.Go();
        Until(()=>project.Job().S("status")=="done");
        var done=project.Run(1,"build","33","voices");
        Assert.Equal(Id,done.S("run"));
        Assert.Contains("interrupted fixture",string.Join(' ',done.A("summary").Strings()));
        Assert.Single(project.Attempts());
        Assert.True(project.Job().B("reported"));
        var fresh=project.Run(1,"build","33","voices");
        Assert.NotEqual(Id,fresh.S("run"));
        Assert.Equal(2,project.Attempts().Length);
    }

    [Given("a candidate job in progress")]
    public void Candidate()
    {
        var ctx=project.Context();
        held=Locks.Film(ctx,33);
        string log=Jobs.Cli(ctx,33,"build-film.log");
        initial=Simulated(ctx,["build","33","candidate"],"candidate",log);
        var tracker=new Progress();
        foreach (string line in new[]{"Verifying standard,episode","Verifying standard,episode","PASS clearance 12",
            "PASS pipeline workers=3","PASS candidate films/33/out/candidate_33.mp4 1510","PASS clearance 12","Verifying standard,episode"})
        {
            File.AppendAllText(log,line[..4]);
            Assert.False(tracker.Update(log,announced.Count+.25));
            File.AppendAllText(log,line[4..]+"\n");
            if (tracker.Update(log,announced.Count+1)) announced.Add(tracker.Began.Keys().Last());
        }
        initial["stages"]=tracker.Began.DeepClone();
        Files.Save(Jobs.PathFor(ctx,33),initial);
    }

    [When("the caller waits only until the movie stage")]
    public void UntilMovie() => answer=project.Run(0,"build","33","candidate","--until","movie","--wait","3");

    [Then("stage announcements advance without repeating")]
    public void Announcements()
    {
        Assert.Equal(["scene","drawing","movie"],announced);
        Assert.Equal("movie",answer.O("progress").S("stage"));
        var before=Data.Object(new {secs=130,stages=new {scene=10,drawing=55,movie=95}});
        Assert.Equal(126,Progress.Left(before,null,4,4));
        Assert.Equal(120,Progress.Left(before,null,30,30));
        Assert.Equal(110,Progress.Left(before,"scene",20,10));
        Assert.Equal(70,Progress.Left(before,"drawing",90,5));
        Assert.Equal(0,Progress.Left(before,"movie",200,90));
    }

    [Then("success with state running still requires collecting the final check result")]
    public void MovieStillRunning()
    {
        Assert.Equal("running",answer.S("state"));
        Assert.False(project.Job().B("reported"));
        var ctx=project.Context();
        initial["exit_code"]=1;
        initial["status"]="done";
        File.AppendAllText(initial.S("log"),"FAIL sound sync\n");
        Files.Save(Jobs.PathFor(ctx,33),initial);
        held!.Dispose();
        var done=project.Run(1,"build","33","candidate");
        Assert.Equal(Id,done.S("run"));
        Assert.Contains("FAIL sound sync",done.A("summary").Strings());
        Assert.True(project.Job().B("reported"));
    }

    [Given("a running episode build with child processes")]
    public void Running()
    {
        project.Run(0,"build","33","voices","--detach");
        Until(()=>project.Attempts().Length==1);
        initial=project.Job();
        children=project.Attempts();
        actors=[initial.I("pid"),initial.I("worker"),..children];
        Assert.All(actors,pid=>Assert.True(Alive(pid)));
    }

    [When("the filmmaker stops the build")]
    public void StopJob() => answer=project.Run(0,"stop","33");

    [Then("the build and its children terminate and the episode can take work again")]
    public void Gone()
    {
        Until(()=>actors.All(pid=>!Alive(pid)));
        Assert.True(project.Job().B("stopped"));
        Assert.Equal("stopped",Jobs.Last(project.Context(),33)!.S("state"));
        Assert.False(Locks.Held(project.Context(),"voice-0"));
        project.Install(33,true);
        Assert.NotEqual(Id,project.Run(0,"build","33","voices").S("run"));
        Assert.Single(children);
        Assert.Single(project.Attempts());
    }
}
