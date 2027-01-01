using Reqnroll;
using System.Text.Json.Nodes;
using static Gia.Tests.BatchWorld;

namespace Gia.Tests;

[Binding]
public sealed class BatchDescriptionTests : IDisposable
{
    static bool Available => Files.Regular(Path.Combine(Program.Home,"masters/part66.mp4"));
    static readonly int[] Films=Enumerable.Range(9101,10).ToArray();
    readonly BatchWorld w=new(false);
    JsonObject batch=null!;
    public void Dispose() => w.Dispose();

    [Given("ten planned films whose cards carry a title and a story")]
    public void Cards()
    {
        if (!Available) return;
        w.StandIns();
        foreach (int n in Films)
            w.Set($"source/{n}/card.md",$"# Part {n} • Studio Sample • Title {n}\nStory • Card story {n}.");
        w.Set("undescribed9104");
    }

    [When("the ten-film batch reaches review")]
    public void Review()
    {
        if (!Available) return;
        w.TenClient("ten",Ten);
        batch=w.Finish(Ten,90);
    }

    [Then("each checked cut is described once for the learning record")]
    public void Described()
    {
        if (!Available) return;
        var asked=w.Rows("described");
        Assert.Equal(Films.Where(n=>n!=9104).Select(n=>n.ToString()),asked.Where(n=>n!="9104").Order());
        Assert.Equal(2,asked.Count(n=>n=="9104"));
        Assert.Equal(11,w.Rows("sessions").Length);
        foreach (int n in Films)
        {
            var mine=batch.O("episodes").O(n.ToString());
            Assert.NotNull(mine["finished"]);
            Assert.Equal("",mine.S("stopped"));
            if (n==9104) continue;
            Assert.Equal(mine.O("finished").S("sha256"),mine.S("described"));
            Assert.Equal("current",w.Records.State(w.Records.Load(n)));
        }
        Assert.Equal("",batch.O("episodes").O("9104").S("described"));
    }

    [Then("the batch report gives every film its title and story")]
    public void Report()
    {
        if (!Available) return;
        string report=w.Report(Ten);
        Assert.Contains("10 of 10 review movies are ready",report);
        foreach (int n in Films)
        {
            Assert.Contains($"### Part {n} • Title {n}",report);
            if (n!=9104) Assert.Contains($"* SHA-256: `{batch.O("episodes").O(n.ToString()).O("finished").S("sha256")}`\n* Story: Two men argue about something small.",report);
        }
        Assert.DoesNotContain("untitled",report);
    }

    [Then("a film without a description still shows the title and story from its card")]
    public void Card()
    {
        if (!Available) return;
        string report=w.Report(Ten);
        Assert.Contains("* Story: Card story 9104.",report);
        Assert.Contains("Part 9104: nobody noted what the film contains yet. `gia batch describe 9104` does it.",report);
    }
}
