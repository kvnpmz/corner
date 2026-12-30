using System.Diagnostics;
using System.Text.Json.Nodes;
using Reqnroll;
using static Gia.Tests.JobProject;

namespace Gia.Tests;

[Binding]
public sealed class SlotSteps : IDisposable
{
    readonly JobProject film=new();
    readonly List<IDisposable> held=[];
    JsonObject first=null!,next=null!;
    int voice;
    IDisposable? listener;
    Task<JsonObject>? reader;

    public void Dispose()
    {
        listener?.Dispose();
        foreach (var slot in held) slot.Dispose();
        film.Dispose();
    }

    void Queued(int n,string pool)
    {
        var ctx=film.Context(n);
        Until(()=>film.Job(n).S("waiting_for").Contains(pool+" slot"));
        Assert.True(Locks.Held(ctx,Locks.FilmKey(n)));
        Assert.Null(film.Job(n)["work_started"]);
    }

    [Given("a voice job holds the one shared voice slot")]
    public void Speaking()
    {
        film.Run(0,"build","33","voices","--detach");
        Until(()=>film.Attempts().Length==1);
        first=film.Job();
        Assert.True(Locks.Held(film.Context(),"voice-0"));
    }

    [When("another episode submits a voice job")]
    public void AnotherFilm()
    {
        film.Install(34,true);
        next=film.Run(0,"build","34","voices","--wait","0");
    }

    [Then("its job waits under its own episode lock and reports the holder")]
    public void Waiting()
    {
        Queued(34,"voice");
        var ctx=film.Context(34);
        var status=Progress.Look(ctx,Jobs.Last(ctx,34)!);
        Assert.Equal("queued",status.S("stage"));
        Assert.Contains("Part 33",status.S("doing"));
        film.Run(3,"build","34","prep");
        Assert.Equal(next.S("log"),film.Run(0,"build","34","voices","--detach").S("log"));
    }

    [Then("losing the supervisor alone cannot free the slot of a live command")]
    public void Interrupted()
    {
        using var supervisor=Process.GetProcessById(first.I("pid"));
        Assert.True(Alive(first.I("worker")));
        supervisor.Kill();
        Until(()=>!Alive(first.I("pid")));
        Assert.True(Alive(first.I("worker")));
        Assert.True(Locks.Held(film.Context(),"voice-0"));
        Assert.True(Locks.Held(film.Context(),Locks.FilmKey(33)));
        Queued(34,"voice");
    }

    [Then("a failed command frees its slot for a waiting job")]
    public void Unblocked()
    {
        File.AppendAllText(film.FileAt(34,"script.md"),"\n");
        film.Go();
        var done=film.Run(0,"build","34","voices","--wait","10");
        Assert.Null(done["overtaken"]);
        Assert.Equal(next.S("log"),done.S("log"));
        Assert.Contains("interrupted fixture",File.ReadAllText(first.S("log")));
        Assert.Equal("cut off",Jobs.Last(film.Context(),33)!.S("state"));
        Assert.Single(film.Events(34));
        Assert.True(film.Job(34).O("resources").N("queue_seconds")>0);
    }

    [Then("a stopped or timed-out queue entry never launches its command")]
    public void NeverLaunched()
    {
        using var busy=Locks.Take(film.Context(),"voice-0");
        film.Install(35);
        film.Run(0,"build","35","voices","--detach");
        Queued(35,"voice");
        film.Run(0,"stop","35");
        Assert.True(film.Job(35).B("stopped"));
        Assert.Null(film.Job(35)["worker"]);
        film.Settings("queue_timeout_seconds=1");
        var expired=film.Run(1,"build","35","voices");
        Assert.Contains("queue timeout",string.Join(' ',expired.A("summary").Strings()));
        Assert.Null(film.Job(35)["worker"]);
        Assert.Equal(0,film.Job(35).O("resources").N("execution_seconds"));
        Assert.Single(film.Attempts());
    }

    [Given("two whole cuts occupy the default render slots")]
    public void Two()
    {
        foreach (int n in new[]{33,34})
        {
            var ctx=film.Context(n);
            var decision=Resources.Request(ctx,"build","look");
            Assert.Equal(2,decision.I("slots"));
            held.Add(Resources.Reserve(ctx,decision.S("pool"),decision.I("slots"),1,()=>false,_=>Assert.Fail()));
        }
    }

    [When("a third episode submits a whole cut and another submits voices")]
    public void Independent()
    {
        film.Install(35);
        film.Install(36,true);
        film.Run(0,"build","35","workprint","--detach");
        Queued(35,"render");
        next=film.Run(0,"build","36","voices");
    }

    [Then("only the third cut queues")]
    public void DifferentPools()
    {
        Assert.Equal("ok",next.S("result"));
        Assert.Equal(0,film.Job(36).O("resources").N("queue_seconds"));
        Assert.Contains("Part 33",film.Job(35).S("waiting_for"));
        Assert.Contains("Part 34",film.Job(35).S("waiting_for"));
        film.Run(0,"stop","35");
    }

    [Then("workprints, looks, candidates and preparation with a candidate share the configured limit")]
    public void Pool()
    {
        foreach (var mode in new[]{"look","workprint","candidate","--candidate"})
        {
            var plan=Resources.Request(film.Context(),mode.StartsWith("--") ? "prepare" : "build",mode);
            Assert.Equal("render",plan.S("pool"));
            Assert.Equal(2,plan.I("slots"));
        }
    }

    [Then("ordinary prep and previews need no render slot")]
    public void Free()
    {
        foreach (var (kind,mode) in new[]{("build","prep"),("prepare",""),("direct","preview first"),("build","beat walk")})
            Assert.Null(Resources.Request(film.Context(),kind,mode)["pool"]);
    }

    [Given("a previous audition exists and the next is in progress")]
    public void Older()
    {
        film.Install(33,true);
        listener=Locks.Take(film.Context(),"voice-0");
        Files.Write(Voicebank.Options(film.Context()),"{\"previous\":[]}");
        film.Run(0,"build","33","voices","--detach");
        Queued(33,"voice");
        first=film.Job();
    }

    [When("the director asks for takes")]
    public void Read()
    {
        next=film.Run(5,"direct","33","takes","--wait","0");
        reader=Task.Run(()=>film.Run(0,"direct","33","takes","--wait","12"));
    }

    [Then("the reader waits within its budget without starting a job or consuming the writer's result")]
    public async Task WaitForTakes()
    {
        await Task.Delay(100);
        Assert.False(reader!.IsCompleted);
        Assert.Equal("gia direct 33 takes",next.A("next")[0].Str());
        Assert.Equal("running",next.S("state"));
        Assert.Equal(first.S("log"),film.Job().S("log"));
        listener!.Dispose();
        var done=await reader;
        Assert.NotNull(done["takes"]);
        Assert.Empty(done.O("takes"));
        Assert.False(film.Job().B("reported"));
        Assert.Equal(first.S("log"),film.Run(0,"build","33","voices").S("log"));
    }

    [Then("it returns the new takes on success, pending on timeout or failure on a failed audition")]
    public void Unsuccessful()
    {
        Assert.Empty(Voicebank.Bank(film.Context()));
        film.Install(33);
        film.Go();
        film.Run(1,"build","33","voices");
        Assert.Contains("did not finish",film.Run(1,"direct","33","takes").A("errors")[0].Str());
        Assert.DoesNotContain(film.Events(),line=>line.Contains("\"previous\""));
    }

    [Given("a command with an invalid worker count, admission limit or sizing policy")]
    public void Before() => voice=film.Attempts().Length;

    [When("the caller submits it")]
    public void Invalid()
    {
        foreach (var setting in new[]{"mesh_workers=-1","mesh_workers=7","cpu_threads=4097","cpu_threads=1.1",
            "sizing=\"distant\"","voice_slots=65","transcribe_slots=-1","transcribe_slots=true","queue_timeout_seconds=0","render_slots=999"})
        {
            film.Settings(setting);
            var answer=film.Run(2,"build","33","voices","--detach");
            Assert.Equal("error",answer.S("result"));
            Assert.Empty(film.Job());
        }
    }

    [Then("Corner returns usage error 2 without launching it")]
    public void NoLaunch() => Assert.Equal(voice,film.Attempts().Length);

    [Then("with valid settings zero transcription slots disables admission and two allow concurrent batches")]
    public void NoLimit()
    {
        film.Settings("transcribe_slots=0");
        var ctx=film.Context();
        using (Resources.Reserve(ctx,"transcribe",0,1,()=>false,_=>Assert.Fail()))
            Assert.False(Locks.Held(ctx,"transcribe-0"));
        film.Settings("transcribe_slots=2");
        ctx=film.Context();
        var count=ctx.Settings.Number("limits.transcribe_slots");
        using var one=Resources.Reserve(ctx,"transcribe",count,1,()=>false,_=>Assert.Fail());
        using var two=Resources.Reserve(ctx,"transcribe",count,1,()=>false,_=>Assert.Fail());
        Assert.True(Locks.Held(ctx,"transcribe-1"));
        Assert.Throws<Failure>(()=>Resources.Reserve(ctx,"transcribe",count,.05,()=>false,_=>{}));
    }
}
