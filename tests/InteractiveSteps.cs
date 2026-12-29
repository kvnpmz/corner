using Reqnroll;
using System.Text.Json.Nodes;
using static Gia.Tests.JobProject;

namespace Gia.Tests;

[Binding]
public sealed class InteractiveSteps : IDisposable
{
    readonly AuditionFilm film=new();
    public void Dispose()
    {
        if (Locks.Held(film.Context,Locks.FilmKey(33)))
            try { Run("stop","33"); }
            catch (Failure) {}
        Until(()=>!Locks.Held(film.Context,Locks.FilmKey(33)));
        foreach (var file in held) file.Dispose();
        film.Dispose();
    }
    JsonObject? job;
    readonly List<IDisposable> held=[];
    JsonObject success=null!,failure=null!;
    (int Code,JsonObject Reply) Run(params string[] args)
    {
        using var output=new StringWriter();
        var status=Program.Dispatch(Program.Home,["--project",film.Folder,"--json",..args],output);
        return (status,JsonNode.Parse(output.ToString()).Obj());
    }

    [Given("an episode writer is active")]
    public void Hold()
    {
        var ctx=film.Context;
        Files.Write(Files.Inside(ctx.Film,"card.md"),"# Part 33\n");
        Contracts.Provision(ctx,33);
        film.Audition();
        film.Lock();
        for (int i=0;i<2;i++) held.Add(Resources.Reserve(ctx,"render",2,1,()=>false,_=>Assert.Fail()));
        var result=Run("build","33","look","--detach");
        Assert.Equal(0,result.Code);
        Until(()=>Jobs.Last(ctx,33)?.S("waiting_for").Contains("render")==true);
        job=Jobs.Read(Jobs.PathFor(ctx,33));
    }

    [When("the filmmaker rehearses a frame beside it")]
    public void Still()
    {
        var yes=Run("direct","33","rehearse","0");
        Assert.True(yes.Code==0,yes.Reply.ToString());
        success=yes.Reply;
        string sheet=film.Context.PathTo(success.O("artifacts").S("sheet"));
        Assert.True(File.Exists(sheet));
        Assert.False(Path.IsPathRooted(success.S("sheet")));
        Assert.Equal(sheet,film.Context.PathTo(success.S("sheet")));
        Assert.Equal(success.S("sheet"),success.O("artifacts").S("rehearse"));
        var no=Run("direct","33","rehearse","9000");
        Assert.NotEqual(0,no.Code);
        failure=no.Reply;
    }

    [Then("successful and failed rehearsals are recorded separately")]
    public void Recorded()
    {
        var events=File.ReadLines(Jobs.Events(film.Context,33)).Select(s=>JsonNode.Parse(s).Obj()).ToArray();
        Assert.Equal(2,events.Length);
        Assert.Equal(new[]{"ok","fail"},events.Select(row=>row.S("result")));
        Assert.Equal(new[]{success.S("run"),failure.S("run")},events.Select(row=>row.O("resources").S("id")));
        Assert.NotEqual(success.S("run"),failure.S("run"));
    }

    [Then("the writer continues")]
    public void Continues()
    {
        var live=Jobs.Last(film.Context,33)!;
        Assert.Equal("running",live.S("state"));
        Assert.Equal(job!.S("log"),live.S("log"));
    }

    [Then("a beat preview needs no whole-cut slot")]
    public void Beat()
    {
        Assert.Equal(0,Run("stop","33").Code);
        Assert.True(Locks.Held(film.Context,"render-0"));
        Assert.True(Locks.Held(film.Context,"render-1"));
        Assert.Null(Resources.Pool("direct","preview open"));
        Assert.Null(Resources.Pool("build","beat open"));
    }
}

[Binding]
public sealed class ReplaySteps : IDisposable
{
    readonly JobProject film=new();
    FailedCase original=null!,again=null!;
    string Saved(int n) => Files.Inside(VideoCheck.Folder(film.Context(n)),"failures.json");
    public void Dispose() => film.Dispose();

    static void Fail(int frame)
    {
        if (frame>=14) throw new Failure("bad contact");
    }

    [Given("one episode has a failing example")]
    public void SavedFailure()
    {
        var tests=new ProbeCases(Saved(33));
        original=Assert.Throws<FailedCase>(()=>tests.Frames("scene.frame",0,30,Fail,32,[29]));
        Assert.Equal(14,original.Value.Int());
    }

    [When("the filmmaker requests replay")]
    public void Replay()
    {
        var tests=new ProbeCases(Saved(33),replay:true);
        again=Assert.Throws<FailedCase>(()=>tests.Frames("scene.frame",0,30,Fail));
        Assert.Equal(1,tests.Count);
    }

    [Then("the selected episode's failure can be reproduced in isolation")]
    public void Isolated()
    {
        Assert.Equal(original.Value.Int(),again.Value.Int());
        Assert.Equal(original.Property,again.Property);
        film.Install(34);
        Assert.Throws<Failure>(()=>new ProbeCases(Saved(34),replay:true));
        Assert.False(File.Exists(Files.Inside(VideoCheck.Folder(film.Context()),"pass.json")));
    }

    [Then("a replay job cannot satisfy a normal check request")]
    public void Different()
    {
        var ctx=film.Context();
        using var owner=Locks.Film(ctx,33);
        string log=Jobs.Cli(ctx,33,"diagnostic.log");
        Simulated(ctx,["check","33","--replay"],"replay",log);
        film.Run(3,"check","33","--wait","0");
        film.Run(3,"check","33","--deep","--wait","0");
        Assert.Contains("(attached)",film.Run(0,"check","33","--replay","--wait","0").A("summary")[0].Str());
        Simulated(ctx,["check","33"],"normal",log);
        film.Run(3,"check","33","--replay","--wait","0");
    }
}
