using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Inspect a film and make the limits of review visible")]
public sealed class PacketComparisonSteps : IDisposable
{
    readonly ReviewProject p=new();
    JsonObject facts=[];

    public void Dispose()=>p.Dispose();

    [Given("the immediately preceding film is missing or unverifiable")]
    public void Unverifiable()
    {
        p.Prior(23);
        p.Prior(24);
        p.Prior(25,false);
        p.Prior(27);
    }

    [When("the filmmaker requests an automatic comparison")]
    public void Automatic()=>facts=Ratchet.Comparison(p.Ctx,26).Facts;

    [Then("the nearest earlier verifiable comparison is preferred")]
    public void Earlier()
    {
        Assert.Equal(24,facts.I("part"));
        Assert.Contains("nearest earlier release",facts.S("why"));
    }

    [Then("a later comparable film can be used if no earlier one qualifies")]
    public void Later()
    {
        foreach (int n in new[] {23,24}) File.Delete(p.Ctx.PathTo("masters",$"part{n}.mp4"));
        var later=Ratchet.Comparison(p.Ctx,26);
        Assert.Equal(27,later.Facts.I("part"));
        Assert.Contains("nearest later release",later.Facts.S("why"));
    }

    [Then("skipped unverifiable records are identified")]
    public void Skipped()
    {
        var skipped=Assert.Single(facts.A("passed_over")).Obj();
        Assert.Equal(25,skipped.I("part"));
        Assert.Contains("disagree",skipped.S("why"));
    }
}
