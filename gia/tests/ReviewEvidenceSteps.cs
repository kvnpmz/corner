using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Inspect a film and make the limits of review visible")]
public sealed class ReviewEvidenceSteps : IDisposable
{
    readonly ReviewProject p=new();
    string archive="",snapshot="",before="",page="";
    Result EvidenceRun(params string[] flags)=>Evidence.Run(p.Command(["evidence","26",..flags]));
    string[] CutOptions=>["--movie","films/26/out/versions/A.mp4","--checks","films/26/out/checks/checks.json"];
    public void Dispose()=>p.Dispose();

    [Given("current movie evidence")]
    public void Checked()
    {
        p.MovieFile(width:72,frames:30,sound:true);
        before=p.Sha;
        Assert.Equal(before,Ratchet.CandidateRecord(p.Ctx,26).Checks.S("sha256"));
        Assert.Equal(0,p.Review("--overview").Code);
    }

    [When("the filmmaker archives an iteration or snapshots evidence under a fresh label")]
    public void Save()
    {
        Assert.Equal(0,EvidenceRun("--archive-iteration","A").Code);
        archive=p.Local("versions/A.mp4");
        Assert.Equal(before,Files.Sha(archive));
        Assert.Equal(archive,Assert.Single(Directory.EnumerateFiles(p.Local("versions"))));
        Assert.Equal(0,p.Review("--movie","films/26/out/versions/A.mp4").Code);
        Assert.Equal(0,EvidenceRun([..CutOptions,"--snapshot","first"]).Code);
        snapshot=p.Check("evidence/first/report.json");
        var report=Files.Load(snapshot).Obj();
        Assert.Equal(before,report.S("sha256"));
        Assert.Equal(Files.Sha(p.Check("checks.json")),Files.Sha(p.Check("evidence/first/checks.json")));
        Assert.Equal(Files.Sha(p.Local("shots.json")),Files.Sha(p.Check("evidence/first/shots.json")));
        page=Files.Sha(snapshot);
    }

    [Then("a repeat cannot overwrite the saved label")]
    public void RefuseDuplicates()
    {
        Assert.Equal(3,Assert.Throws<Failure>(()=>EvidenceRun("--archive-iteration","A")).Code);
        Assert.Equal(3,Assert.Throws<Failure>(()=>EvidenceRun([..CutOptions,"--snapshot","first"])).Code);
        Assert.Equal(2,Assert.Throws<Failure>(()=>EvidenceRun([..CutOptions,"--snapshot","../bad"])).Code);
        Assert.Equal(before,Files.Sha(archive));
        Assert.Equal(page,Files.Sha(snapshot));
    }

    [Then("stale or failed evidence cannot stand in for a checked result")]
    public void Stale()
    {
        Assert.Equal(3,Assert.Throws<Failure>(()=>EvidenceRun("--check-audio")).Code);
        var report=Files.Load(p.Check("checks.json")).Obj();
        report.A("sync_windows")[0]!["correlation"]=.6;
        Files.Save(p.Check("checks.json"),report);
        Assert.Equal(1,Assert.Throws<Failure>(()=>EvidenceRun("--check-audio")).Code);
        File.AppendAllText(p.Movie,"changed");
        Assert.Equal(3,Assert.Throws<Failure>(()=>p.Review("--overview")).Code);
        Files.Write(p.Local("candidate.sha256"),p.Sha);
        Assert.Equal(3,Assert.Throws<Failure>(()=>EvidenceRun("--snapshot","bad")).Code);
        report["sha256"]=p.Sha;
        report["status"]="fail";
        Files.Save(p.Check("checks.json"),report);
        Assert.Equal(3,Assert.Throws<Failure>(()=>EvidenceRun()).Code);
        Assert.False(Directory.Exists(p.Check("evidence/bad")));
        Assert.Equal(before,Files.Sha(archive));
        Assert.Equal(page,Files.Sha(snapshot));
        p.Prepare();
        Directory.CreateDirectory(p.Local("work"));
        string linked=p.Local("work/comparisons");
        Directory.CreateSymbolicLink(linked,p.Ctx.Root);
        Assert.Equal(3,Assert.Throws<Failure>(()=>p.Review("--sheet","--dry-run")).Code);
        Directory.Delete(linked);
        Files.Write(p.Ctx.PathTo("masters","part26.mp4"),"released");
        Assert.Equal(3,Assert.Throws<Failure>(()=>EvidenceRun("--archive-iteration","later")).Code);
    }
}
