using System.Text.Json.Nodes;
using Reqnroll;
using static Gia.Tests.AuditProject;

namespace Gia.Tests;

[Binding]
public sealed class AuditTimingSteps : IDisposable
{
    readonly string root=Directory.CreateTempSubdirectory("timings-").FullName;
    string Cli(string path)=>Files.Inside(root,"checks","cli",path);
    static readonly string Run=new('a',32);
    List<AuditJob> rows=[];
    AuditShell shell=null!;
    public void Dispose()=>Directory.Delete(root,true);

    [Given("a job has explicit admission and work timings and a listener waits inside it")]
    public void Events()
    {
        var timing=Telemetry.Durations(Start,Start+12,Start+12,Start+30,Start+1);
        var done=timing.Merge(Data.Object(new {version=1,id="one",requested=Start,completed=Start+30,work_started=Start+12}));
        var stopped=Telemetry.Durations(Start,null,null,Start+30,Start+1).Merge(Data.Object(new {version=1,id="two",requested=Start,completed=Start+30}));
        var e=Data.Object(new {ts=Iso(30),cmd="direct",mode="trial",secs=20,result="fail",
            resources=new {version=1,id=Run,synchronous=true,requested=Start+10,completed=Start+30,work_started=Start+10,
                queue_seconds=0,total_seconds=20,execution_seconds=20,activity=new[]{new {stage="recognition",queue_seconds=14}}}});
        var earlier=Data.Object(new {ts=Iso(1),cmd="direct",mode="rehearse 2",secs=4,result="ok"});
        var interrupted=e.Merge(Data.Object(new {resources=new {version=1,id="interrupted",requested=Start}}));
        var job=Data.Object(new {ts=Iso(30),cmd="build",mode="look",log="job.log",result="ok",secs=30,stages=new {drawing=15},resources=done});
        var queued=job.Merge(Data.Object(new {result="stopped",resources=stopped}));
        Files.Write(Cli("job.log"),$"[{Iso(1)}] queued for a slot\n");
        Files.Write(Cli("events.jsonl"),string.Join("\n",new[]{earlier,e,e,interrupted,job,queued}.Select(r=>r.ToJsonString()))+"\n{");
        Files.Write(Cli("verify-1.json"),"""{"state":"running"}""");
        Files.Write(Cli("verify-2.json"),"{");
        shell=new AuditShell(Data.Object(new {@out=$"RESULT fail cmd=direct ep=1 secs=21.0 run={Run}",b=Start+30,cmd="corner direct 1 trial",round=1}));
    }

    [When("the auditor reads the job alongside older records and synchronous command results")]
    public void Measure()
    {
        rows=Audit.Logged(root);
        Assert.Empty(Audit.Verified(root));
        Assert.Equal(4,rows.Count);
        var old=rows.Single(j=>j.Kind=="rehearse");
        Assert.Equal((Start+1d,Start+5d),(old.A,old.B));
    }

    [Then("explicit timings take precedence over log estimates")]
    public void Timing()
    {
        var job=rows.Single(j=>j.Run=="one");
        Assert.Equal((11d,18d,3d),(job.Queued,job.Secs,job.Stages["drawing"]));
        Assert.EndsWith("job.log",job.Log);
    }

    [Then("a nested wait adds no time to the parent or its queue")]
    public void Nested()
    {
        var job=rows.Single(j=>j.Run==Run);
        Assert.Equal((Start+10d,Start+30d,20d,0d,14d),(job.Start,job.B,job.Secs,job.Queued,job.NestedWait));
        Assert.Single(job.Activity);
    }

    [Then("a command already measured under its run ID is counted only once")]
    public void Once()
    {
        Assert.Empty(Audit.Nested(shell,rows.Select(j=>j.Run).OfType<string>().ToHashSet()));
        Assert.Equal("trial",Assert.Single(Audit.Nested(shell)).Kind);
        var several=new AuditShell(Data.Object(new {b=100,round=1,cmd="./gia direct 1 eyes; ./gia direct 1 check; gia review 1 --ask test",
            @out="RESULT ok cmd=direct ep=1 secs=2.0\nRESULT ok cmd=direct ep=1 secs=3.0\nRESULT ok cmd=review ep=1 secs=4.0"}));
        var extra=Audit.Nested(several);
        Assert.Equal(["eyes","aim","listen"],extra.Select(j=>j.Kind));
        Assert.Equal([91d,93d,96d],extra.Select(j=>j.Start));
    }

    [Then("an interrupted request that never started has no execution time")]
    public void Stopped()
    {
        var job=rows.Single(j=>j.Run=="two");
        Assert.Equal((0d,Start+30d,Start+30d,29d),(job.Secs,job.Start,job.B,job.Queued));
        Assert.DoesNotContain(rows,j=>j.Run=="interrupted");
    }
}

public sealed class AuditLabelsTests
{
    [Fact]
    public void CheckingAReleaseDoesNotCountAsDeliveringIt()
    {
        string[] commands=["--preflight","--dry-run","--withdraw","--until card","--detach","--status","--until deliver",""];
        var shell=new AuditShell(Data.Object(new {b=100,round=2,
            cmd=string.Join("; ",commands.Select(flags=>"./gia release 26 --sha "+new string('b',64)+" "+flags)),
            @out=string.Join('\n',commands.Select(flags=>$"RESULT {(flags=="--status" ? "released" : "ok")} cmd=release ep=26 secs=1.0"))}));
        var jobs=Audit.Nested(shell);
        Assert.Equal(8,jobs.Count);
        Assert.All(jobs.Take(6),j=>Assert.Equal("release status",j.Kind));
        Assert.All(jobs.Skip(6),j=>Assert.Equal("release",j.Kind));
        Assert.Equal(2,jobs.Count(j=>j.Ok && j.Kind=="release"));
    }

    [Fact]
    public void EveryCallHasOnePurposeIncludingRejoinsAndDelayedReturns()
    {
        const string old="RESULT ok cmd=prepare ep=26 secs=200.0 log=/w/checks/cli/prepare-20261214T115000Z.log";
        (string Type,string Cmd,string Out)[] cases=[
            ("read","cat engine/hands.py | head -80; rg -n \"def touch\" engine",""),("read","corner help hands.touching",""),
            ("cli","corner build 26 prep; tail -5 work/x.log",""),("look","ps -eo pid,etimes,comm | head; date",""),
            ("look","corner prepare 26 --candidate",old),("probe","episodes/part26/run -c 'import play; print(play.N)'",""),
            ("probe","python3 - <<'EOF'\nimport numpy as np\nprint(np.pi)\nEOF",""),("listen","corner listen a.wav --ask \"Which one?\"",""),
            ("listen","corner review 26 --line hook --ask \"Is it sad?\"",""),("cli","corner review 26 --shot hook --sheet",""),
            ("edit","mkdir -p work",""),("cli","./gia verify 26",""),("look","./gia build 26 prep","attached to a running job\nRESULT ok cmd=build")
        ];
        AuditTrace trace=new();
        foreach (var (_,cmd,result) in cases)
        {
            double a=Start+trace.Calls.Count*10;
            trace.Calls.Add(new(Data.Object(new {a,b=a+1,wait=1,round=1,name="exec",src=cmd})));
            trace.Shells.Add(new(Data.Object(new {a=a+.1,b=a+1,round=1,cmd,@out=result})));
        }
        foreach (var (src,images) in new[]{("store('poll',`async id=>tools.write_stdin({session_id:id})`)",0),
            ("await eval(load('poll'))(17785)",0),("await eval(load('see'))('work/a.jpg')",1),("await ask(`gia verify 26`)",0)})
            trace.Calls.Add(new(Data.Object(new {a=Start+900,b=Start+901,wait=1,round=1,name="exec",src,images})));
        Audit.Label(trace,[]);
        Assert.Equal(cases.Select(x=>x.Type).Concat(["edit","look","frames","cli"]),trace.Calls.Select(c=>c.Typ));
    }

    [Fact]
    public void ACompactionStopsChargingTheOriginalCallAndAUserReplyResetsTheTrigger()
    {
        var trace=AuditTrace.Read(Data.Object(new
        {
            calls=new[]{new {name="Read",a=1,step=0},new {name="Edit",a=3,step=1}},
            steps=new object[]{new {input=100,output=20,calls=new[]{0}},new {input=500,output=60,calls=new[]{1}},
                new {input=570,output=100,kind="fold"},new {input=400,output=150}}
        }));
        Audit.Label(trace,[]);
        Audit.Weigh(trace);
        Assert.Equal([380L,10L,0L,0L],trace.Steps.Select(s=>s.Added));
        Assert.Equal([760L,10L,0L,0L],trace.Steps.Select(s=>s.Carried));
        Assert.Equal(["user","read","edit","user"],trace.Steps.Select(s=>s.Trigger));
    }

    [Fact]
    public void OneJobPreservesSceneAndMovieCheckTimes()
    {
        using var p=new JobProject();
        var ctx=p.Context();
        const string log="prepare-20261218-112233-a910bc1d.log";
        var early=CheckRound.ReportName(log,false);
        var final=CheckRound.ReportName(log,true);
        Assert.NotEqual(early,final);
        foreach (var (file,groups) in new[]{(early,Verification.Before),(final,Verification.Groups)})
            Files.Save(Jobs.Cli(ctx,33,file),new {state="done",started=Iso(5),groups,failed=(string?)null,reused=1,secs=5,
                steps=new[]{new {name="review-production-gates",secs=2.5}}});
        var both=Audit.Verified(ctx.Out);
        Assert.Equal([false,true],both.Select(x=>x.Movie).Order());
        Assert.Equal(10,both.Sum(x=>x.Secs));
        Assert.All(both,x=>Assert.Equal(2.5,x.Steps["production-gates"]));
    }
}
