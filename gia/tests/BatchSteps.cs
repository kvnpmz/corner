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

    [Given("an empty film in a project belonging to the workspace owner")]
    public void WorkspaceOwner()
    {
        w=new();
        if (OperatingSystem.IsLinux() && ProcessTool.Run("id",["-u"],w.Root).Require("id")=="0")
        {
            Assert.StartsWith(Files.Inside(Gia.Program.Home,".build","batch-tests")+"/",w.Root);
            ProcessTool.Run("chown",["1000:1000",w.Root],w.Root).Require("chown");
        }
    }

    [When("one production command writes, plans and makes the film")]
    public void CombinedRun() => w.Ok("produce","54","all");

    [Then("the planner and filmmaker each receive a folder and draft owned by the workspace owner")]
    public void DraftOwners()
    {
        string owner=ProcessTool.Run("stat",["-c","%u:%g",w.Root],w.Root).Require("stat");
        foreach (string step in new[]{"Plan","Make"})
            Assert.Equal(new[]{owner,owner},w.Rows(step+"-54.owners"));
    }

    [Given("a batch plan with two different stories and a private reason for choosing them")]
    public void PlanTwo()
    {
        w=new();
        w.Ok("prepare",Name,"--lanes","1/1/0");
        Files.Write(w.InBatch(BatchPlans.Plan),Plan);
    }

    [When("the producer checks the batch plan")]
    public void Check() => w.Ok("check",Name);

    [Then("the first writer sees the request for a bow tie and the early line to keep")]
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

    [Then("the writers have not started")]
    public void NoWriters()
    {
        Assert.Empty(w.Rows("starts"));
        Assert.False(File.Exists(w.Plans.Script(54)));
        Assert.False(File.Exists(w.Plans.Script(55)));
    }

    [Given("a checked batch with a writer page for each of two films")]
    public void Ready()
    {
        w=new();
        w.Ready();
    }

    [When("someone changes the first writer page and tries to start the batch")]
    public void Edit()
    {
        File.AppendAllText(w.InBatch("part54.md"),"Someone changed the direction.");
        response=w.Run("run",Name);
    }

    [Then("the producer is asked to check the changed page")]
    public void CheckAgain()
    {
        Assert.Equal(1,response.Code);
        Assert.Contains("was changed after the check",response.Stdout);
        Assert.Contains("gia batch check "+Name,response.Stdout);
    }

    [When("the batch supervisor dies during writing and a new supervisor takes over")]
    public void Restart()
    {
        w.Set("slow-Write","1.5");
        w.Ok("run",Name);
        w.Until(()=>w.Rows("starts").Count(l=>l.StartsWith("Write "))==2);
        w.Interrupt();
        Assert.Equal("interrupted",w.Runner.Standing(Name).Word);
        w.Ok("run",Name);
        w.Finish();
    }

    [Then("each writer and planner finishes one assignment")]
    public void Once()
    {
        foreach (int n in new[]{54,55})
        {
            Assert.Single(w.Calls($"Write {n} "));
            Assert.Single(w.Calls($"Plan {n} "));
            Assert.Single(w.Calls($"Make {n} "));
            Assert.Single(w.Calls($"Describe {n} "));
        }
    }

    [Then("both review movies and their descriptions reach the batch report")]
    public void Movies()
    {
        string report=w.Report();
        Assert.Contains("2 of 2 review movies are ready",report);
        foreach (int n in new[]{54,55})
        {
            Assert.Contains(Files.Sha(w.At($"films/{n}/out/candidate.mp4")),report);
            Assert.Contains($"Story: Film {n} is about being late.",report);
            Assert.Equal("current",w.Records.State(w.Records.Load(n)));
        }
    }

    [Then("neither film leaves the studio or gains release approval")]
    public void NoApproval()
    {
        Assert.False(Directory.Exists(w.At("masters")));
        Assert.DoesNotContain(w.Rows("requests"),r=>r.Contains("release") || r.Contains("approve") || r.Contains("numbers"));
    }

    [When("the fresh viewer asks for a sleeve repair on just one movie")]
    public void Sleeve()
    {
        w.Set("broken55","1");
        w.Ok("run",Name);
        w.Finish();
    }

    [Then("the batch repairs that movie once and checks it again")]
    public void CheckRepair()
    {
        Assert.Equal([0,1],w.Looks(55));
        Assert.Equal([0],w.Looks(54));
        Assert.StartsWith("Continue 55 ok ",Assert.Single(w.Calls("Continue ")));
        Assert.Contains("right sleeve",w.Text("Continue-55.prompts"));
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
        var prompt=w.Ok("prepare",Name,"--lanes","1/1/0");
        Assert.Contains(Personal,prompt);
        Assert.Contains(Device,prompt);
        Assert.DoesNotContain("PRIVATE CAPTION",prompt);
        var ideas=w.Plans.Load(Name)!.O("ideas");
        string first=ideas.First().Key,second=ideas.Last().Key;
        string plan=Plan.Replace(Direction,"Gus needs his favorite suit cleaned but the laundromat insists his pelican must go through a separate machine.")
            .Replace("Undercover as a librarian, Gus has to whisper a warning while the whole reading room listens and takes notes.",
                "Marv wants a silent refund on his disguise but each witness must identify him in front of the queue.");
        void Submit(string id) => Files.Write(w.InBatch(BatchPlans.Plan),plan
            .Replace("[part54]",$"[part54]\nidea = \"{first}\"").Replace("[part55]",$"[part55]\nidea = \"{id}\""));
        Submit(first);
        Assert.Contains("unknown or reserved idea",w.Run("check",Name).Stdout);
        Submit(second);
        w.Ok("check",Name);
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
