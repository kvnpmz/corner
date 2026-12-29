using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Inspect a film and make the limits of review visible")]
public sealed class LookCommandInputsSteps : IDisposable
{
    readonly ReviewProject p=new();
    readonly string[] names=["app/Review/Viewing.cs","app/Review/ViewingServices.cs","app/Review/ViewingStudy.cs",
        "app/Review/ViewingRepair.cs","app/Commands/LookCommand.cs","guides/viewer.md"];
    Context isolated=null!;
    string movie="";
    JsonObject tools=[],engine=[];
    public void Dispose()=>p.Dispose();

    [Given("a review movie that waits for the owner")]
    public void Waiting()
    {
        p.Prepare();
        movie=p.Sha;
        isolated=new Context(p.Ctx.Root,["gate","26"]) {Episode=26};
        foreach (string name in names)
        {
            string original=Files.Inside(Program.Home,name);
            Assert.True(File.Exists(original),name);
            Files.Write(isolated.PathTo(name),File.ReadAllText(original));
        }
        Files.Write(isolated.PathTo("app/Commands/Gate.cs"),"sealed class Gate {}");
        Files.Write(isolated.PathTo("app/Commands/ReviewCommand.cs"),"sealed class ReviewCommand {}");
        tools=Inputs.Tooling(isolated);
        engine=RenderCut.Hashes(isolated);
        Assert.Contains("app/Commands/Gate.cs",tools.Keys());
        Assert.Contains("app/Commands/ReviewCommand.cs",tools.Keys());
    }

    [When("the page or the program of the viewer changes")]
    public void Change()
    {
        foreach (var name in names)
        {
            Assert.True(Inputs.Telling(name));
            Assert.False(tools.ContainsKey(name));
            Assert.False(engine.ContainsKey(name));
            File.AppendAllText(isolated.PathTo(name),"\n\n");
        }
    }

    [Then("the review movie stays valid and nothing is rendered again")]
    public void Current()
    {
        Assert.True(JsonNode.DeepEquals(tools,Inputs.Tooling(isolated)));
        Assert.True(JsonNode.DeepEquals(engine,RenderCut.Hashes(isolated)));
        Assert.Equal(movie,Ratchet.CandidateRecord(isolated,26).Checks.S("sha256"));
        File.AppendAllText(isolated.PathTo("app/Commands/Gate.cs"),"\n");
        Assert.False(JsonNode.DeepEquals(tools,Inputs.Tooling(isolated)));
        Assert.False(JsonNode.DeepEquals(engine,RenderCut.Hashes(isolated)));
    }
}
