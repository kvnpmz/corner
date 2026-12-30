using System.Diagnostics;
using System.Text.Json.Nodes;
using Reqnroll;
using static Gia.Tests.JobProject;

namespace Gia.Tests;

[Binding]
public sealed class ListeningSlotSteps : IDisposable
{
    sealed class Listener(Func<Transcript>? work=null) : IListener
    {
        public string Backend => "local";
        public int Calls;
        public Transcript Hear(float[] mono)
        {
            Interlocked.Increment(ref Calls);
            return work?.Invoke() ?? new(mono.Length.ToString(),[]);
        }
        public void Dispose() {}
    }

    readonly JobProject film=new();
    readonly Listener ear=new();
    readonly string id=Guid.NewGuid().ToString("N");
    readonly CancellationTokenSource stop=new();
    Task<Transcript[]>? waiting;
    IDisposable? slot;
    Process? server;
    int started;
    Recognition batch=null!;

    public void Dispose()
    {
        stop.Cancel();
        slot?.Dispose();
        if (server!=null)
        {
            if (!server.HasExited) server.Kill();
            server.WaitForExit();
            server.Dispose();
        }
        stop.Dispose();
        film.Dispose();
    }

    [Given("an alignment holds the single local recognition slot")]
    public void Alignment()
    {
        film.Settings("transcribe_slots=1");
        batch=new Recognition(ear,film.Here("answers"));
        batch.Batch([[.1f]]);
        var ctx=film.Context(33);
        slot=Resources.Reserve(ctx,"transcribe",1,2,()=>false,_=>Assert.Fail());
    }

    [When("another film asks for transcripts")]
    public void Other()
    {
        film.Install(34);
        waiting=Task.Run(()=>
        {
            using var job=Resources.Begin(film.Context(34),id,stop.Token);
            return new Recognition(ear,film.Here("other")).Batch([[.2f]]);
        });
    }

    [Then("a missing answer waits for the slot and the nested wait is visible")]
    public void IsWaiting()
    {
        var ctx=film.Context(34);
        Until(()=>Telemetry.Collect(ctx,id).OfType<JsonObject>().Any(r=>r.S("waiting").Contains("Part 33")));
        Assert.False(waiting!.IsCompleted);
        Assert.Equal(1,ear.Calls);
        var nested=Telemetry.Collect(ctx,id)[0].Obj();
        Assert.Equal("recognition",nested.S("stage"));
        Assert.Contains("transcribe",nested.S("waiting"));
    }

    [Then("a cached answer needs no admission")]
    public void Cached()
    {
        using var job=Resources.Begin(film.Context(34),Guid.NewGuid().ToString("N"),deadline:Telemetry.Seconds+.2);
        Assert.Equal("1",batch.Batch([[.1f]]).Single().Text);
        Assert.Equal(0,batch.LastMisses);
        Assert.Equal(1,ear.Calls);
    }

    [Then("a nested call can use the reservation its caller holds")]
    public async Task Nested()
    {
        slot!.Dispose();
        Assert.Single(await waiting!);
        using var job=Resources.Begin(film.Context(34),id,deadline:Telemetry.Seconds+1);
        Resources.Recognition("alignment",1,1,()=>
        {
            Assert.True(Locks.Held(film.Context(),"transcribe-0"));
            Assert.Single(batch.Batch([[.45f]]));
            return true;
        });
        Assert.Equal(3,ear.Calls);
        var rows=Telemetry.Collect(film.Context(),id,true).OfType<JsonObject>().Where(row=>row.ContainsKey("misses")).ToArray();
        Assert.Equal(2,rows.Length);
        Assert.True(rows[0].N("queue_seconds")>0);
    }

    [Given("a film needs a private transcription server")]
    public void Server()
    {
        film.Settings("transcribe_slots=1");
        film.Install(34);
        slot=Resources.Reserve(film.Context(33),"transcribe",1,2,()=>false,_=>Assert.Fail());
    }

    int Start()
    {
        started++;
        return started;
    }

    [When("admission expires or its queued job is stopped")]
    public void Cancel()
    {
        using var job=Resources.Begin(film.Context(34),id,deadline:Telemetry.Seconds+.07);
        Assert.ThrowsAny<Exception>(()=>Resources.Recognition("heard",1,1,Start));
        Telemetry.Cancel(film.Context(),id);
        using var interrupted=Resources.Begin(film.Context(34),id);
        Assert.Throws<OperationCanceledException>(()=>Resources.Recognition("heard",1,1,Start));
    }

    [Then("the server never starts")]
    public void NoServer()
    {
        Assert.Equal(0,started);
        var events=Telemetry.Collect(film.Context(),id,true).OfType<JsonObject>().Where(r=>r.ContainsKey("ok")).ToArray();
        Assert.Equal(2,events.Length);
        Assert.All(events,row=>Assert.False(row.B("ok")));
    }

    [Then("a verification step deadline bounds both admission and inference")]
    public void Budget()
    {
        slot!.Dispose();
        using var job=Resources.Begin(film.Context(),id,deadline:Telemetry.Seconds+.12);
        using var nested=Resources.Begin(film.Context(),id,deadline:Telemetry.Seconds+10);
        using var slow=new Listener(()=>
        {
            var abort=Resources.Abort()!;
            Until(abort,1500);
            return new Transcript("late",[]);
        });
        double then=Telemetry.Seconds;
        Assert.Throws<OperationCanceledException>(()=>new Recognition(slow).Batch([[.2f]]));
        Assert.Equal(1,slow.Calls);
        Assert.True(Telemetry.Seconds-then<1);
        Assert.False(Locks.Held(film.Context(),"transcribe-0"));
    }

    [Then("a live server retains its reservation if the job supervisor dies")]
    public void Survive()
    {
        using (Resources.Begin(film.Context(),id))
            Resources.Recognition("heard",1,1,()=>
            {
                server=Process.Start("/bin/sleep","15")!;
                return server.Id;
            });
        Assert.NotNull(server);
        Assert.False(server.HasExited);
        Assert.True(Locks.Held(film.Context(),"transcribe-0"));
        Assert.Throws<Failure>(()=>Resources.Reserve(film.Context(),"transcribe",1,.04,()=>false,_=>{}));
    }

    [Then("stopping the running job ends the server and frees the slot")]
    public void Reclaim()
    {
        using var release=stop.Token.Register(()=>server!.Kill(true));
        stop.Cancel();
        Assert.True(server!.WaitForExit(1000));
        using var claim=Resources.Reserve(film.Context(),"transcribe",1,.3,()=>false,_=>Assert.Fail());
        Assert.True(Locks.Held(film.Context(),"transcribe-0"));
    }
}
