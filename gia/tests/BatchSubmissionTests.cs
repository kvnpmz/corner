using System.Text.Json.Nodes;
using Reqnroll;
using static Gia.Tests.BatchWorld;

namespace Gia.Tests;

internal sealed partial class BatchWorld
{
    public void BrokenDeliveries()
    {
        StandIns();
        Tool("goose","""
            target=$GIA_PRODUCER_SUBMISSION
            echo 'Reading the brief'
            cat fixture.toml
            echo 'Tool completed'
            echo 'diagnostic' >&2
            case "$target" in
              */producer-1.toml) cp fixture.toml "$target.tmp" ;;
              */producer-2.toml) echo '[part9101' > "$target" ;;
              */producer-3.toml) head -n 9 fixture.toml > "$target" ;;
              *) exit 89 ;;
            esac
            """);
    }
}

[Binding]
public sealed class BatchSubmissionTests : IDisposable
{
    readonly BatchWorld w=new(false);
    static bool Available => Files.Regular(Path.Combine(Program.Home,"masters/part66.mp4"));
    string FileAt(string file) => w.InBatch(file,Ten);
    public void Dispose() => w.Dispose();
    string plan="",range="",transcript="";
    JsonObject before=null!;

    [Fact]
    public void LogsAndUnfinishedWritesCannotSupplyAPlan()
    {
        if (!Available) return;
        w.BrokenDeliveries();
        w.TenClient("ten",Ten);
        w.Until(()=>!w.Runner.Running(Ten),30,Ten);
        var held=w.Plans.Load(Ten)!;
        Assert.Equal("planning",held.S("state"));
        Assert.Equal(3,held.I("calls"));
        Assert.Equal(0,held.I("plan_errors"));
        Assert.Equal(held.S("empty_plan"),Files.Sha(FileAt(BatchPlans.Plan)));
        Assert.True(File.Exists(FileAt("producer-1.toml.tmp")));
        Assert.False(File.Exists(FileAt("producer-1.toml")));
        var attempts=held.A("previous_plans").Select(Data.Obj).Append(held.O("producer")).ToArray();
        Assert.Contains("Missing or empty",attempts[0].S("issue"));
        Assert.Contains("line 1",attempts[1].S("issue"));
        Assert.Contains("Incomplete",attempts[2].S("issue"));
        Assert.All(attempts,p=>
        {
            Assert.Equal("delivery",p.S("issue_kind"));
            Assert.Contains(w.Text("fixture.toml"),File.ReadAllText(FileAt(p.S("output"))));
            Assert.Contains("diagnostic",File.ReadAllText(Path.ChangeExtension(FileAt(p.S("output")),"err")));
        });
        // Even a replacement with a valid plan cannot change the recorded submission.
        Files.Write(FileAt("producer-3.toml"),w.Text("fixture.toml"));
        Assert.Contains("SHA-256 mismatch",Recover("3",Files.Digest(w.Text("fixture.toml"))).Errors.Single());
        Assert.Null(w.Records.Load(9101));
    }

    [Given("a stopped ten-film batch with a complete plan inside its last producer log")]
    internal void Legacy()
    {
        if (!Available) return;
        w.StandIns();
        var store=new BatchStore(new Context(Program.Home,["--project",w.Root,"batch"]));
        var plans=new BatchPlans(store);
        var budget=new BatchTen(store).Budget();
        var now=BatchStore.Iso(store.Now);
        JsonObject Attempt(int i) => Data.Object(new {id=$"Plan {Ten} {Guid.NewGuid():N}",at=now,ended=now,code=0,
            provider=budget.S("provider"),model=budget.S("model"),output=$"producer-{i}.txt",issue="bad log"});
        before=plans.Prepare(BatchPlans.Parse(Ten),freeze:batch=>
        {
            batch["contract"]=BatchTen.Contract;
            batch["rules"]=plans.Guides();
            batch["reference"]=BatchReference.Pin(Program.Home);
            batch["deadline"]=store.Now.AddHours(12).ToUnixTimeSeconds();
            batch["request"]="";
            batch["budget"]=budget;
            batch["previous_plans"]=new JsonArray(Attempt(1));
            batch["producer"]=Attempt(2);
            batch["calls"]=2;
            batch["plan_errors"]=2;
            batch["producer_hold"]="Producer budget reached.";
            foreach (var (_,mine) in batch.O("episodes"))
            {
                mine!["primary"]=true;
                mine["locked"]=new JsonObject();
            }
        }).Batch;
        plan=w.Text("fixture.toml").ReplaceLineEndings("\r\n");
        range=$"3-{2+plan.Count(c=>c=='\n')}";
        transcript="Reading tools\n[part9101]\n"+plan+"Done.\n";
        w.Store.Write(FileAt("producer-2.txt"),transcript);
    }

    Result Recover(string attempt,string sha,params string[] extra) =>
        BatchCommand.Run(new Context(Program.Home,["--project",w.Root,"batch","recover",Ten,attempt,"--sha",sha,..extra]),TextWriter.Null);

    [Fact]
    public void RetryInterruptedPublicationOnlyFromTheRecordedFile()
    {
        if (!Available) return;
        Legacy();
        var producer=before.O("producer");
        string sha=Files.Digest(plan);
        producer["submission"]="producer-2.toml";
        producer["submission_sha"]=sha;
        w.Plans.Save(before);
        w.Store.Write(FileAt("producer-2.toml"),plan);
        Assert.NotEqual(0,Recover("2",sha,"--line",range).Code);
        w.Store.Write(FileAt(BatchPlans.Plan),"unrelated edit");
        Assert.Contains("reserved plan changed",Recover("2",sha).Errors.Single());
        // Simulate a stop between atomic publication and the final batch save.
        w.Store.Write(FileAt(BatchPlans.Plan),plan);
        Assert.Equal(0,Recover("2",sha).Code);
        var batch=w.Plans.Load(Ten)!;
        Assert.Equal("planned",batch.S("state"));
        Assert.Equal("producer-2.toml",batch.O("producer").O("recovery").S("source"));
        Assert.Equal(sha,batch.S("plan_sha"));
        Assert.Equal(2,batch.I("calls"));
        Assert.Empty(w.Rows("sessions"));
    }

    [Fact]
    public void RefuseWrongAttemptHashOrSourceAndChangedReservations()
    {
        if (!Available) return;
        Legacy();
        string sha=Files.Digest(plan),state=Files.Sha(FileAt(BatchPlans.State));
        Result Check() => Recover("2",sha,"--line",range);
        Assert.Throws<Failure>(()=>w.Plans.Check(Ten));
        Assert.NotEqual(0,Recover("1",sha,"--line",range).Code);
        Assert.NotEqual(0,Recover("2",sha).Code);
        Assert.NotEqual(0,Recover("2",sha,"--line","1-99999").Code);
        Assert.NotEqual(0,Recover("2",Files.Digest(plan.Trim()),"--line",range).Code);
        using (w.Store.Lock("producer-"+Ten)) Assert.Contains("still writing",Check().Errors.Single());
        using (w.Store.Lock(FileAt(".running"))) Assert.Contains("running",Check().Errors.Single());
        w.Set("films/9101/script.md","Owner draft");
        Assert.Contains("changed since reservation",Check().Errors.Single());
        w.Clear("films/9101/script.md");
        string bad=plan.Replace("[part9101]","[part9101]\r\nidea = \"fake\"");
        w.Store.Write(FileAt("producer-2.txt"),bad);
        var invalid=Recover("2",Files.Digest(bad),"--line","1-"+bad.Count(c=>c=='\n'));
        Assert.Contains("unknown or reserved idea",invalid.Errors.Single());
        Assert.Equal(state,Files.Sha(FileAt(BatchPlans.State)));
        Assert.Equal(before.S("empty_plan"),Files.Sha(FileAt(BatchPlans.Plan)));
        Assert.False(File.Exists(FileAt("producer-2.toml")));
        Assert.False(File.Exists(FileAt("part9101.md")));
        Assert.Null(w.Records.Load(9101));
        Assert.Empty(w.Rows("sessions"));
    }

    [When("the owner recovers those exact lines with their SHA-256")]
    internal void Import()
    {
        if (!Available) return;
        string sha=Files.Digest(plan);
        Assert.Contains(sha,w.TenClient("recover",Ten,"2","--line",range,"--sha",sha));
        var batch=w.Plans.Load(Ten)!;
        Assert.Equal("planned",batch.S("state"));
        Assert.Equal(sha,batch.S("plan_sha"));
        Assert.Equal(before.O("producer").S("id"),batch.S("plan_producer"));
        Assert.Equal(sha,batch.O("producer").S("submission_sha"));
        Assert.Equal(range,batch.O("producer").O("recovery").S("lines"));
        Assert.Null(batch["producer_hold"]);
        Assert.Equal(transcript,File.ReadAllText(FileAt("producer-2.txt")));
        Assert.Equal(plan,File.ReadAllText(FileAt("producer-2.toml")));
        Assert.Equal(plan,File.ReadAllText(FileAt(BatchPlans.Plan)));
        foreach (var field in new[]{"calls","plan_errors","previous_plans","budget","deadline","ideas","lessons","reference","rules"})
            Assert.True(JsonNode.DeepEquals(before[field],batch[field]),field);
        Assert.False(w.Runner.Running(Ten));
        Assert.Empty(w.Rows("sessions"));
        Assert.NotEqual(0,Recover("2",sha,"--line",range).Code);
    }

    [Then("the supervisor can continue the checked plan without another producer call")]
    internal void Resume()
    {
        if (!Available) return;
        w.TenClient("run",Ten);
        var done=w.Finish(Ten,80);
        Assert.Equal(12,done.I("calls"));
        Assert.Equal(10,w.Rows("sessions").Length);
        Assert.DoesNotContain("plan",w.Rows("sessions"));
        Assert.All(done.O("episodes"),pair=>Assert.NotNull(pair.Value!["finished"]));
    }
}
