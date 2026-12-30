using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Inspect a film and make the limits of review visible")]
public sealed class LookCommandGateSteps : IDisposable
{
    readonly ReviewProject p=new();
    readonly ViewerDouble viewer=new();
    Result gate=new();
    int sent;
    public void Dispose()=>p.Dispose();

    [Given("a review movie that is ready for the owner")]
    public void Ready()
    {
        p.Ctx.Episode=54;
        Directory.CreateDirectory(p.Check("."));
        Files.Write(p.CardPath,Card.Heading(p.Ctx,54,"Late Bus")+"\n");
        p.MovieFile();
        Files.Save(p.Local("direction.json"),new {inputs=new JsonObject()});
        Assert.Equal(p.Sha,Ratchet.CandidateRecord(p.Ctx,54).Checks.S("sha256"));
    }

    [Given("nobody has looked at this version")]
    public void Nobody()=>Assert.False(File.Exists(p.Check(Viewing.Name)));

    [Given("a fresh viewer found nothing broken")]
    public void Clean()=>Assert.Equal(0,viewer.Run(p).Code);

    [Given("a sleeve is called broken and still is")]
    public void Fault()
    {
        viewer.Arm=[2,3];
        Assert.Equal(1,viewer.Run(p).Code);
    }

    [When("the filmmaker runs \"corner gate 54\"")]
    public void GateRun()
    {
        sent=viewer.Calls.Count;
        gate=Gate.Run(p.Command("gate","54","--sha",p.Sha),
            (_,_,_)=>Data.Object(new {findings=new JsonArray(),@checked=new[] {"sample"}}),
            (_,_,sha)=>Data.Object(new {candidate=new {sha256=sha},evidence=new {passed=new[] {"engine-check"}}}));
    }

    [Then("it says so and names the command that does it")]
    public void Advice()=>Assert.Contains(gate.Summary,line=>line.Contains("Nobody has checked this version") && line.Contains("gia look 54"));

    [Then("it says that a viewer looked and found nothing")]
    public void None()=>Assert.Contains("A fresh viewer looked for broken bodies and clothes and found none.",gate.Summary);

    [Then("it says when the sleeve shows and what is wrong")]
    public void When()=>Assert.Contains("Still broken at 0:01: Gus, right sleeve and hand. The sleeve ends in a hollow ring.",gate.Summary);

    [Then("the gate passes, because the viewer only gives advice")]
    public void Pass()
    {
        Assert.Equal(0,gate.Code);
        Assert.Contains("PASS "+p.Sha,gate.Summary);
        Assert.Equal(sent,viewer.Calls.Count);
        Assert.False(File.Exists(p.Check("release/approval.json")));
    }
}
