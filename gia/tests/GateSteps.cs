using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Demonstrate that checks belong to this episode and this movie")]
public sealed class GateSteps : IDisposable
{
    readonly ReviewProject p=new();
    Dictionary<string,string> initial=[];
    JsonObject report=[];
    Result gate=new();
    string verified="";
    public void Dispose()=>p.Dispose();

    Dictionary<string,string> State()=>Directory.EnumerateFiles(p.Ctx.Root,"*",SearchOption.AllDirectories)
        .ToDictionary(name=>name,file=>File.GetLastWriteTimeUtc(file).Ticks+"-"+Files.Sha(file));

    Context Request(string sha)=>p.Command("gate","26","--sha",sha);

    JsonObject Review(Context ctx,int n,string sha)
    {
        Assert.Equal(verified,Files.Sha(p.Check("evidence-index.json")));
        return Preflight.Run(ctx,n,sha,["candidate","review"]);
    }

    Result TestGate(string sha)=>Gate.Run(Request(sha),Review,Packet.Insist);

    void PacketForCurrent()
    {
        p.PacketData();
        verified=Files.Sha(p.Check("evidence-index.json"));
    }

    [Given("several outstanding problems including stale evidence and incomplete review")]
    public void Incomplete()
    {
        p.Prepare();
        Files.Write(p.NotesPath,"## Candidate "+new string('b',64)+"\nNotes on a different movie.\n");
        Files.Write(p.CardPath,Card.Starter(p.Ctx,26));
        Files.Write(p.Check("evidence-index.json"),"{}");
        initial=State();
    }

    [When("the filmmaker runs release preflight")]
    public void Read()
    {
        report=Preflight.Run(p.Ctx,26,p.Sha);
        var diagnose=Explain.Run(p.Command("explain","production-stale","--episode","26"));
        Assert.Equal("production-stale",diagnose.Data["match"]);
    }

    [Then("it reports actionable findings without repairing the production")]
    public void Unchanged()
    {
        var failures=report.A("findings").Select(Data.Obj).Where(f=>f.S("level")=="fail").ToArray();
        Assert.False(report.B("ok"));
        Assert.True(failures.Length>=2);
        Assert.Contains(failures,f=>f.S("key")=="production-stale" && f.A("fixes").Strings().Contains("gia verify 26"));
        Assert.Contains(failures,f=>f.S("key")=="direction-stale");
        Assert.Equal(initial.OrderBy(kv=>kv.Key),State().OrderBy(kv=>kv.Key));
        Assert.Equal(3,Assert.Throws<Failure>(()=>Gate.Run(Request(p.Sha))).Code);
        Assert.Equal(initial.OrderBy(kv=>kv.Key),State().OrderBy(kv=>kv.Key));
    }

    [Then("the gate refuses until the evidence, packet, notes and card are current")]
    public void Missing()
    {
        p.Index();
        verified=Files.Sha(p.Check("evidence-index.json"));
        var problems=Assert.Throws<Failure>(()=>TestGate(p.Sha));
        foreach (var key in new[]{"notes-missing","card-unfinished","packet-stale"}) Assert.Contains(key,problems.Message);
        Files.Write(p.CardPath,p.Draft);
        PacketForCurrent();
        problems=Assert.Throws<Failure>(()=>TestGate(p.Sha));
        Assert.Contains("notes-missing",problems.Message);
        Assert.DoesNotContain("card-unfinished",problems.Message);
        File.AppendAllText(p.NotesPath,"The late bus is visible in the background. I heard the bell.\n");
        Assert.Equal(0,TestGate(p.Sha).Code);
        File.AppendAllText(p.Check("evidence-index.json")," ");
        verified=Files.Sha(p.Check("evidence-index.json"));
        Assert.Null(Packet.Saved(p.Ctx,26,p.Sha));
        Assert.Contains("packet-stale",Assert.Throws<Failure>(()=>TestGate(p.Sha)).Message);
        PacketForCurrent();
        File.AppendAllText(p.Check(Packet.Page),"A hand-edited change.");
        Assert.Contains("packet-stale",Assert.Throws<Failure>(()=>TestGate(p.Sha)).Message);
        PacketForCurrent();
        Assert.Equal(0,TestGate(p.Sha).Code);
    }

    [Then("an oversized study folder by itself is advisory")]
    public void Study()
    {
        string path=p.Check("tuning/large.bin");
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        using (var file=File.Create(path)) file.SetLength(51L<<20);
        var result=TestGate(p.Sha);
        Assert.Equal(0,result.Code);
        Assert.Contains(result.Summary,line=>line.Contains("tuning") && line.Contains("51.0 MiB"));
        Assert.True(File.Exists(path));
    }

    [Given("a candidate with complete proof, card, packet and its own notes")]
    public void Ready()
    {
        p.Prepare();
        PacketForCurrent();
        File.AppendAllText(p.NotesPath,"The bell begins before the bus appears. The lettering reads clearly.\n");
        Assert.Empty(Packet.Problems(p.Ctx,26,p.Sha));
        initial=State();
    }

    [When("the named full hash matches the movie bytes and correctly addressed sidecar")]
    public void Name()=>gate=TestGate(p.Sha);

    [Then("the gate identifies the movie and leaves approval to the owner")]
    public void Decision()
    {
        Assert.Equal(0,gate.Code);
        Assert.Contains("PASS "+p.Sha,gate.Summary);
        Assert.Equal(p.Movie,gate.Artifacts["candidate"]);
        Assert.Contains(gate.Summary,s=>s.Contains("owner") && s.Contains("clear yes"));
        Assert.False(File.Exists(p.Check("release/approval.json")));
        Assert.Equal(initial.OrderBy(kv=>kv.Key),State().OrderBy(kv=>kv.Key));
    }

    [Then("a different hash or malformed sidecar prevents passage")]
    public void Wrong()
    {
        string sha=p.Sha,relative="films/26/out/candidate_26.mp4",side=p.Local("candidate.sha256");
        string other=new('a',64);
        Assert.Contains("sha-mismatch",Preflight.Run(p.Ctx,26,other,["candidate"]).A("findings").Select(f=>f.Obj().S("key")));
        Assert.Equal(3,Assert.Throws<Failure>(()=>TestGate(other)).Code);
        Assert.Equal(3,Assert.Throws<Failure>(()=>TestGate(sha[..12])).Code);
        foreach (string row in new[]{sha+" "+relative,sha+"  films/25/out/candidate_25.mp4",sha.ToUpperInvariant()+"  "+relative,
            sha+"  "+relative+"\nother"})
        {
            Files.Write(side,row+"\n");
            Assert.Contains("sidecar-format",Preflight.Run(p.Ctx,26,sha,["candidate"]).A("findings").Select(f=>f.Obj().S("key")));
            Assert.Equal(3,Assert.Throws<Failure>(()=>TestGate(sha)).Code);
        }
        Files.Write(side,sha+"  "+relative+"\n");
        Files.Write(p.Movie,"changed");
        Assert.Contains("bytes hash",Assert.Throws<Failure>(()=>TestGate(sha)).Message);
    }
}
