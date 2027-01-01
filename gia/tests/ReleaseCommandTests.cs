using System.Text.Json.Nodes;
using static Gia.Tests.DeliveryTests;
namespace Gia.Tests;

public sealed class ReleaseCommandTests
{
    static void AddEvidence(Context ctx)
    {
        string Out(string file) => Path.Combine(ctx.Out,file);
        Prepare.Record(ctx,ctx.Episode!.Value,() =>
        {
            foreach (string track in Mixer.Layers) Files.Write(Out("audio/"+track+".wav"),track);
            Files.Save(Out("audio/sources.json"),new JsonArray());
            Files.Save(Out("prepared.json"),Directed.Binding(ctx));
            Files.Save(Out("shots.json"),new { frames = 3 });
            Inputs.Verify(ctx,Ratchet.Read(Out("direction.json")),true);
        },_ => {});
        var prepared = Ratchet.Read(Out("prepared.json"));
        var render = Ratchet.Read(Out("checks/render.json"));
        render["direction"] = prepared.S("direction");
        render["audio"] = prepared.S("mix");
        render["pipeline"] = Data.Object(new { renderer = Movie.Identity,meshWorkers = 3,readbacks = 3,encoderThread = true,encodedFrames = 3 });
        Files.Save(Out("checks/render.json"),render);
        Files.Save(Out("checks/candidate-engine.json"),RenderCut.Hashes(ctx));
    }

    [Fact]
    public void PreflightReadsTheExistingEvidenceAndDoesNotChangeFiles()
    {
        using var project = new ReleaseProject();
        var ctx = project.Ready(16);
        AddEvidence(ctx);
        string[] Snapshot() => Directory.EnumerateFiles(ctx.Root,"*",SearchOption.AllDirectories).Order()
            .Select(p => p+new FileInfo(p).Length+" "+File.GetLastWriteTimeUtc(p).Ticks).ToArray();
        string[] before = Snapshot();
        var result = Preflight.Run(ctx,16,ReleaseProject.Sha(16),skip:["production"]);
        Assert.True(result.B("ok"),result.ToJsonString());
        Assert.Equal("approve",result.S("next_step"));
        Assert.Equal("pre-approval",result.S("stage"));
        Assert.Equal(ReleaseProject.Sha(16),result.S("sha"));
        Assert.Equal(before,Snapshot());
        Files.Write(project.At("app/Review/Viewing.cs"),"a new report");
        Assert.True(Preflight.Run(ctx,16,skip:["production"]).B("ok"));
        Files.Write(project.At("app/demo.cs"),"a new engine");
        var stale = Preflight.Run(ctx,16,skip:["production"]);
        JsonObject[] all = [..stale.A("findings").Select(Data.Obj)];
        Assert.Equal(["direction-stale","engine-stale","uncommitted-shared"],all.Select(s => s.S("key")));
        Assert.Equal("uncommitted-shared",Preflight.Leading(all).S("key"));
    }

    [Fact]
    public void AStalePacketMaladdressedSidecarOrWrongHashPreventsPassage()
    {
        using var project = new ReleaseProject();
        var ctx = project.Ready(16);
        AddEvidence(ctx);
        string[] Keys(string? name=null) => Preflight.Run(ctx,16,name,skip:["production"]).A("findings")
            .Select(v => v.Obj().S("key")).ToArray();
        Assert.Equal(["sha-format"],Keys("short"));
        Assert.Equal(["sha-mismatch"],Keys(new string('a',64)));
        Files.Write(Path.Combine(ctx.Out,"checks",Packet.Page),"no evidence");
        Assert.Equal(["packet-stale"],Keys());
        Files.Write(Path.Combine(ctx.Out,"candidate.sha256"),ReleaseProject.Sha(16)+"  elsewhere.mp4\n");
        Assert.Contains("sidecar-format",Keys());
        File.Delete(Path.Combine(ctx.Out,"candidate_16.mp4"));
        File.Delete(Path.Combine(ctx.Out,"candidate.sha256"));
        Assert.Equal(["candidate-missing"],Keys());
    }

    [Fact]
    public void NoApprovalCanHideAnInvalidFinalCardButTheAuthorCanRepairIt()
    {
        using var project = new ReleaseProject();
        var ctx = project.Ready(16);
        AddEvidence(ctx);
        Assert.True(Preflight.Run(ctx,16,skip:["production"]).B("ok"));
        string card = Path.Combine(ctx.Film,"card.md"),old = File.ReadAllText(card);
        Files.Write(card,old.Replace("The lease croaks.","TODO"));
        Assert.Throws<Failure>(() => Run(ctx).Execute());
        Assert.Null(Recovery.Approved(ctx,16));
        Files.Write(card,old);
        Run(ctx).Execute(until:"verify");
        File.AppendAllText(card,"Story • Wrong duplicate\n");
        Assert.Throws<Failure>(() => Run(ctx).Execute());
        Assert.False(File.Exists(project.At("masters/part16.mp4")));
        Files.Write(card,old.Replace("The lease croaks.","The lease smiles."));
        File.AppendAllText(Path.Combine(ctx.Film,"notes.md"),"Reviewed again.\n");
        Run(ctx).Execute();
        Assert.Contains("The lease smiles.",File.ReadAllText(project.At("masters/part16.md")));
        Assert.Equal("",project.Git("status","--porcelain"));
    }

    [Fact]
    public void StatusIsReadOnlyAndWithdrawalNeedsTheExactSavedSHA()
    {
        using var project = new ReleaseProject();
        var ctx = project.Ready(16);
        Result Invoke(params string[] args) => Release.Run(new(project.Root,["release","16",..args]));
        Assert.Equal("incomplete",Invoke("--status").Token);
        Assert.False(File.Exists(Path.Combine(ctx.Out,"checks/release/state.json")));
        Assert.Equal(2,Assert.Throws<Failure>(() => Invoke()).Code);
        Assert.Equal(3,Assert.Throws<Failure>(() => Invoke("--dry-run","--sha",ReleaseProject.Sha(16))).Code);
        Assert.False(File.Exists(Path.Combine(ctx.Out,"checks/release/state.json")));
        Assert.Equal(2,Assert.Throws<Failure>(() => Invoke("--preflight","--from","verify")).Code);
        Assert.Equal(2,Assert.Throws<Failure>(() => Invoke("--status","--withdraw")).Code);
        Assert.Equal(2,Assert.Throws<Failure>(() => Invoke("--detach","--dry-run")).Code);
        Run(ctx).Execute(until:"approve");
        var status = Invoke("--status");
        Assert.Equal("promote",status.Data["next_step"]);
        Assert.Contains("gia release 16 --sha "+ReleaseProject.Sha(16),status.Next);
        Assert.Throws<Failure>(() => Invoke("--withdraw","--sha",new string('1',64)));
        Assert.Equal(0,Invoke("--withdraw","--sha",ReleaseProject.Sha(16)).Code);
        Assert.Equal("approve",Invoke("--status").Data["next_step"]);
        Run(ctx).Execute();
        Assert.Equal("released",Invoke("--status").Token);
        Assert.Equal("released",Invoke("--preflight").Extra["preflight"]);
    }

    [Fact]
    public void SameBytesInAnotherLocalFileCannotStandInForThePublication()
    {
        using var project = new ReleaseProject();
        var ctx = project.Ready(16);
        Assert.Throws<Interrupted>(() => Run(ctx,"published").Execute());
        string path = project.At("masters/part16.mp4");
        Files.Write(path,"candidate16");
        Assert.Throws<Failure>(() => Run(ctx).Execute());
        Assert.Equal(ReleaseProject.Sha(16),Files.Sha(path));
        Assert.False(Files.SameFile(path,Path.Combine(ctx.Out,"candidate_16.mp4")));
        Assert.Equal("",project.Git("tag","--list"));
    }

    [Fact]
    public void MissingMandatoryVerificationCannotAdvanceTheCard()
    {
        using var project = new ReleaseProject();
        var ctx = project.Ready(16);
        Run(ctx).Execute(until:"promote");
        string index = Path.Combine(ctx.Out,"checks/evidence-index.json");
        var proof = Ratchet.Read(index);
        var passed = proof.A("passed");
        passed.RemoveAt(0);
        Files.Save(index,proof);
        Assert.Contains("missing candidate check",Assert.Throws<Failure>(() => Run(ctx).Execute()).Message);
        Assert.False(File.Exists(Path.Combine(ctx.Out,"checks/master.json")));
        Assert.DoesNotContain("SHA-256",File.ReadAllText(Path.Combine(ctx.Film,"card.md")));
    }
}
