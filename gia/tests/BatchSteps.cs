using Reqnroll;
using static Gia.Tests.BatchWorld;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Learn from finished films and make a batch for the owner to review")]
public sealed class BatchSteps : IDisposable
{
    BatchWorld w=null!;
    ToolOutput response;
    string answer="";
    public void Dispose() => w?.Dispose();

    [Given("a batch plan with two different stories and a private reason for choosing them")]
    public void PlanTwo()
    {
        w=new();
        w.Plans.Prepare([54,55],"1/1/0");
        Files.Write(w.InBatch(BatchPlans.Plan),Plan);
    }

    [When("the plan is checked")]
    public void Check() => w.Plans.Check(Name);

    [Then("the first direction page carries the request for a bow tie and the early line to keep")]
    public void WriterPage()
    {
        string text=File.ReadAllText(w.InBatch("part54.md"));
        Assert.Contains("Marv wears a bow tie.",text);
        Assert.Contains("Goon or gooning is said within the first 10 seconds.",text);
        Assert.Contains("Undercover as a librarian",text);
    }

    [Then("the private measurements stay in the planning record")]
    public void Private()
    {
        Assert.Contains("71%",w.Records.Load(54)!.O("intended").S("why"));
        foreach (var n in new[]{54,55})
            Assert.DoesNotMatch(@"%|\bviews\b|stayed|YouTube|TikTok|Instagram",File.ReadAllText(w.InBatch($"part{n}.md")));
    }

    [Then("no chat has started")]
    public void NoWriters()
    {
        Assert.Empty(w.Rows("starts"));
        Assert.False(File.Exists(w.Plans.Script(54)));
        Assert.False(File.Exists(w.Plans.Script(55)));
    }

    [Given("five posting days where half of the films said goon early")]
    public void Early()
    {
        w=new(false);
        w.History();
    }

    [When("the producer asks whether an early goon helps people stay")]
    public void Ask()
    {
        w.Ok("learn");
        answer=w.Ok("ask","goon_first <= 10","goon_first > 10","--measure","stay");
    }

    [Then("the answer shows the stronger side and the number of comparable films")]
    public void Win()
    {
        Assert.StartsWith("Fair:",answer);
        Assert.Contains("YouTube",answer);
        Assert.Contains("45 of 45",answer);
        Assert.Contains("Films: 29, 27, 25",answer);
        Assert.Contains("against 30, 28, 26",answer);
    }

    [Then("the next daily brief carries that advice")]
    public void Advice() => Assert.Contains("Let the word goon fall in the first 10 seconds",File.ReadAllText(w.Store.PathAt(BatchPages.Brief)));

    [Given("finished films where the data goes against an owner rule")]
    public void Conflict()
    {
        w=new(false);
        w.History(againstRule:true);
    }

    [When("the producer learns from the saved results")]
    public void Learn() => w.Ok("learn");

    [Then("the full account tells the owner about that conflict")]
    public void Rule()
    {
        Assert.Contains("only you change that",File.ReadAllText(w.Store.PathAt(BatchPages.Learnings)));
        var found=w.Store.Load(BatchLearn.Findings)!;
        Assert.Contains(BatchPages.ForTheOwner(found),pair=>pair.Key=="clear-early");
    }

    [Then("the daily brief leaves the conflicting advice out")]
    public void LeaveOut()
    {
        var question=w.Store.Load(BatchLearn.Findings)!.O("questions").O("clear-early");
        Assert.Equal("no",question.S("side"));
        Assert.DoesNotContain(question.S("if_no"),File.ReadAllText(w.Store.PathAt(BatchPages.Brief)));
    }

    [Given("the batch has no fresh readings for two platforms")]
    public void Stale()
    {
        w=new(false);
        w.Capture(w.Now.AddHours(-2),sites:["tiktok"]);
    }

    [When("the producer asks for the latest numbers from the studio")]
    public void Refresh() => response=w.Run("refresh");

    [Then("the producer requests the missing platforms from the owner without starting a browser")]
    public void Request()
    {
        Assert.Equal(5,response.Code);
        Assert.Contains("no numbers from YouTube and Instagram",response.Stdout);
        Assert.Contains("Please run gia numbers",response.Stdout);
        Assert.Empty(w.Rows("requests"));
        Assert.False(File.Exists(w.At("desktop-invocation")));
    }

    [Given("a personal idea and a private caption paired with a comic reversal")]
    public void Sources()
    {
        w=new();
        w.Inspiration();
        answer=w.Text("guides/IDEAS.md");
    }

    [When("the producer assigns each idea to a different writer")]
    public void AssignIdeas()
    {
        var ideas=w.Plans.Prepare([54,55],"1/1/0").Batch.O("ideas");
        string offered=ideas.ToJsonString(new() {Encoder=System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping});
        Assert.Contains(Personal,offered);
        Assert.Contains(Device,offered);
        Assert.DoesNotContain("PRIVATE CAPTION",offered);
        string first=ideas.First().Key,second=ideas.Last().Key;
        string plan=Plan.Replace(Direction,"Gus needs his favorite suit cleaned but the laundromat insists his pelican must go through a separate machine.")
            .Replace("Undercover as a librarian, Gus has to whisper a warning while the whole reading room listens and takes notes.",
                "Marv wants a silent refund on his disguise but each witness must identify him in front of the queue.");
        void Submit(string id) => Files.Write(w.InBatch(BatchPlans.Plan),plan
            .Replace("[part54]",$"[part54]\nidea = \"{first}\"").Replace("[part55]",$"[part55]\nidea = \"{id}\""));
        Submit(first);
        Assert.Contains("unknown or reserved idea",Assert.Throws<Failure>(()=>w.Plans.Check(Name)).Message);
        Submit(second);
        w.Plans.Check(Name);
    }

    [Then("each writer sees only the selected inspiration")]
    public void SeparateSources()
    {
        string a=File.ReadAllText(w.InBatch("part54.md")),b=File.ReadAllText(w.InBatch("part55.md"));
        Assert.Contains(Personal,a);
        Assert.DoesNotContain(Personal,b);
        Assert.Contains(Device,b);
        Assert.DoesNotContain(Device,a);
        Assert.DoesNotContain("PRIVATE CAPTION",a+b);
    }

    [Then("the next plan leaves both ideas out without changing the owner's notes")]
    public void OnlyOnce()
    {
        Assert.Empty(w.Plans.Prepare([56]).Batch.O("ideas"));
        Assert.Equal(answer,w.Text("guides/IDEAS.md"));
        Assert.Empty(w.Calls());
    }
}
