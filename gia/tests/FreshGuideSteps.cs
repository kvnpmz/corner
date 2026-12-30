using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Make a fresh attempt from a brief")]
public sealed class FreshGuideSteps : IDisposable
{
    readonly CatalogSteps project=new();
    string definition="",search="";
    public void Dispose() => project.Dispose();

    [Given("a shared tool and a guide on a machine that refuses access to film examples")]
    public void Restricted()
    {
        project.Sources();
        string folder=project.ContextFor("help").PathTo("archive","corner");
        Directory.CreateSymbolicLink(Path.Combine(folder,"part56"),Path.Combine(folder,"part27"));
    }

    string Ask(int code,params string[] args)
    {
        using var answer=new StringWriter();
        Assert.Equal(code,Program.Dispatch(project.ContextFor("help").Root,["help",..args,"--json"],answer));
        var reply=JsonNode.Parse(answer.ToString()).Obj();
        Assert.Equal(code==0,reply.B("ok"));
        return string.Join("\n",reply.A(code==0 ? "found" : "errors").Strings());
    }

    [When("I ask for the tool and search its subject with no films")]
    public void LookUp()
    {
        definition=Ask(0,"--no-films","hands.touching");
        search=Ask(0,"carrying","trays","--no-films");
    }

    [Then("I get its definition, the guide and no film excerpts")]
    public void OnlyTheStudio()
    {
        Assert.Contains("def touching(side, target):",definition);
        Assert.Contains("serving.tray(",search);
        Assert.Contains("DIRECTING.md",search);
        Assert.DoesNotContain("archive/",definition+search);
        Assert.DoesNotContain("Used in ",definition+search);
    }

    [Then("the usual search still notices the inaccessible film examples")]
    public void CheckOrdinaryLookup()
    {
        Assert.Contains("Linked path:",Ask(3,"hands.touching"));
        Assert.Contains("Linked path:",Ask(3,"carrying","trays"));
    }
}
