using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Plan and claim one independent episode")]
public sealed class PlanningSteps : IDisposable
{
    readonly PlanningProject project = new();
    Result? preview, saved, checkedPlan, produced;
    string? hash, old, condition;
    Dictionary<string,string>? before;
    string[] options = [];

    public void Dispose() => project.Dispose();

    [Given("Part 31 is free and the planner has a title and a film section")]
    public void Free() => Assert.Equal("free",project.Ok("prompt","check","31").Data["state"]);

    [When("the planner previews the save and then saves the same text")]
    public void Save()
    {
        preview = project.SavePlan("--dry-run");
        Assert.Equal(0,preview.Code);
        Assert.False(Directory.Exists(project.Film));
        before = project.Snapshot();
        saved = project.SavePlan();
        Assert.Equal(0,saved.Code);
    }

    [Then("the preview creates no episode")]
    public void NoPreview() => Assert.DoesNotContain(before!.Keys,path => path.StartsWith(project.Film,StringComparison.Ordinal));

    [Then("the saved brief has the same fingerprint as the preview")]
    public void Same()
    {
        Assert.Equal(preview!.Data["sha256"],saved!.Data["sha256"]);
        Assert.Equal(Files.Sha(project.Brief),saved.Data["sha256"]);
        Assert.Equal("new plan",saved.Data["state"]);
    }

    [Then("the brief includes shared instructions addressed to Part 31")]
    public void Shared()
    {
        string text = File.ReadAllText(project.Brief);
        Assert.StartsWith("# Example • Part 31 • Late Bus\n\n## This film\n\n### Story\n\nMarv waits",text);
        Assert.Contains("Claim it with `gia fork 31` and work only in `films/31/`.",text);
        Assert.DoesNotContain("{{",text);
        Assert.Equal("planned",project.Ok("prompt","check","31").Data["state"]);
        Assert.Equal(saved!.Data["sha256"],project.Ok("prompt","produce","31").Data["brief_sha256"]);
        project.Claim();
        Assert.Equal(Card.Starter(project.Ctx,31,"Late Bus"),File.ReadAllText(project.FileAt("card.md")));
        Assert.Equal("production",project.Ok("prompt","check","31").Data["state"]);
        Assert.Equal(text,File.ReadAllText(project.Brief));
    }

    [Given(@"^a new brief contains (.*)$")]
    public void Bad(string defect)
    {
        var (text,reason) = defect switch
        {
            "an unfilled placeholder" => (PlanningProject.Story+"{{the ending}}","unfinished placeholders {{the ending}}"),
            "a path to another live episode" => (PlanningProject.Story+"See films/25/props.lua","paths of another episode, films/25"),
            "a retired next/SCRIPT.md path" => (PlanningProject.Story+"See next/SCRIPT.md","the retired layout"),
            "an Unresolved heading with an empty body" => (PlanningProject.Story.Replace("None",""),"nothing is written under \"### Unresolved\""),
            _ => throw new ArgumentException(defect)
        };
        condition = reason;
        Files.Write(project.Draft,text);
    }

    [When("the planner tries to save it")]
    public void TrySave() => saved = project.SavePlan();

    [Then("the command reports the problem and leaves the slot absent")]
    public void Refused()
    {
        Assert.Equal(3,saved!.Code);
        Assert.Contains(condition!,Assert.Single(saved.Errors));
        Assert.False(Directory.Exists(project.Film));
    }

    [Given(@"^a saved brief with (.*)$")]
    public void Damaged(string damage)
    {
        if (damage == "a referenced film missing locally")
            File.AppendAllText(project.Draft,"See masters/part9.mp4\n");
        project.Begin();
        string text = File.ReadAllText(project.Brief);
        switch (damage)
        {
            case "hand-edited shared instructions":
                Files.Write(project.Brief,text.Replace("work only in","work anywhere near"));
                condition = "was changed"; break;
            case "a missing shared fingerprint":
                Files.Write(project.Brief,text.Split("\n<!--")[0]);
                condition = "not written by gia prompt save"; break;
            case "intact instructions from an older template":
                File.AppendAllText(project.Guide,"\nStop at the review movie.\n");
                condition = "older than Brief.md"; break;
            case "a referenced film missing locally":
                condition = "not found on this machine masters/part9.mp4"; break;
            default: throw new ArgumentException(damage);
        }
    }

    [When("the planner checks it and requests a production prompt")]
    public void Check()
    {
        checkedPlan = project.Run("prompt","check","31");
        produced = project.Run("prompt","produce","31");
    }

    [Then(@"^the check names the issue and production kickoff is (refused|allowed)$")]
    public void Checked(string result)
    {
        bool blocked = result == "refused";
        Assert.Equal(blocked ? 1 : 0,checkedPlan!.Code);
        Assert.Equal(blocked ? 3 : 0,produced!.Code);
        var notes = Assert.IsType<string[]>(checkedPlan.Data[blocked ? "problems" : "cautions"]);
        Assert.Contains(condition!,string.Join(" ",notes));
    }

    [Given("two planners read the same saved brief and its full fingerprint")]
    public void Both()
    {
        hash = project.Begin();
        Assert.Equal(hash,project.Ok("prompt","check","31").Data["sha256"]);
        Assert.Contains("--replace "+hash,string.Join(" ",project.Ok("prompt","plan","31").Summary));
    }

    [When("one saves a changed brief with its current fingerprint")]
    public void First()
    {
        Files.Write(project.Draft,PlanningProject.Story.Replace("never","finally"));
        saved = project.SavePlan("--replace",hash!);
        Assert.Equal("revision",saved.Data["state"]);
    }

    [When("the other submits a revision against the earlier fingerprint")]
    public void Stale()
    {
        Files.Write(project.Draft,PlanningProject.Story);
        var result = project.SavePlan("--replace",hash!);
        Assert.Equal(3,result.Code);
        Assert.Contains("since you read it",Assert.Single(result.Errors));
    }

    [Then("the second save is refused and the winning brief is intact")]
    public void Intact()
    {
        Assert.Contains("finally stops",File.ReadAllText(project.Brief));
        Assert.Equal(saved!.Data["sha256"],Files.Sha(project.Brief));
    }

    [Given(@"^(no brief|a saved brief) and valid story text$")]
    public void State(string state)
    {
        if (state == "a saved brief") hash = project.Begin();
        before = project.Snapshot();
    }

    [When(@"^the planner previews a save with (.*)$")]
    public void Preview(string replacement)
    {
        options = replacement switch
        {
            "an obsolete fingerprint" => ["--replace",new string('0',64)],
            "no fingerprint" => [],
            "its current fingerprint" => ["--replace",hash!],
            _ => throw new ArgumentException(replacement)
        };
        preview = project.SavePlan([..options,"--dry-run"]);
    }

    [Then(@"^the result is (.*) and the preview writes nothing$")]
    public void PreviewOutcome(string outcome)
    {
        string? reason = outcome switch
        {
            "refused with no target" => "has no brief to replace",
            "refused with the old hash" => hash!,
            "refused as stale" => "changed since you read it",
            "eligible to replace" => null,
            _ => throw new ArgumentException(outcome)
        };
        Assert.Equal(reason == null ? 0 : 3,preview!.Code);
        if (reason != null) Assert.Contains(reason,Assert.Single(preview.Errors));
        else Assert.Equal(false,preview.Data["written"]);
        Assert.Equal(before!,project.Snapshot());
    }

    [Then("a real save checks the current brief again before writing")]
    public void Real()
    {
        if (preview!.Code == 0) File.AppendAllText(project.Brief,"changed\n");
        string? digest = File.Exists(project.Brief) ? Files.Sha(project.Brief) : null;
        var result = project.SavePlan(options);
        Assert.Equal(3,result.Code);
        if (preview.Code == 0) Assert.Contains("changed since you read it",Assert.Single(result.Errors));
        else Assert.Equal(preview.Errors,result.Errors);
        Assert.Equal(digest,File.Exists(project.Brief) ? Files.Sha(project.Brief) : null);
    }

    [Given("an unapproved production with a saved brief and a newer shared template")]
    public void Production()
    {
        hash = project.Begin();
        project.Claim();
        old = File.ReadAllText(project.Brief);
        Files.Write(project.Guide,PlanningProject.Template.Replace("work only in","stay inside"));
    }

    [When("the filmmaker saves a revised film section naming the current brief hash")]
    public void Revise()
    {
        Files.Write(project.Draft,PlanningProject.Story.Replace("It never stops","It stops for Gus"));
        Assert.Contains("--replace",Assert.Single(project.SavePlan().Errors));
        Assert.Equal(false,project.SavePlan("--replace",hash!,"--dry-run").Data["written"]);
        Assert.Equal(old,File.ReadAllText(project.Brief));
        saved = project.Ok("prompt","save","31",project.Draft,"--replace",hash!);
        Assert.Equal("revision",saved.Data["state"]);
        Assert.Equal("gia status 31 --resume",Assert.Single(saved.Next));
    }

    [Then("the brief keeps its original shared instructions")]
    public void Kept()
    {
        Assert.Equal(old!.Replace("It never stops","It stops for Gus"),File.ReadAllText(project.Brief));
        Assert.Empty(project.Ok("prompt","check","31").Errors);
    }

    [Then("the prior brief remains available in the episode's brief history")]
    public void Prior()
    {
        Assert.Equal(old,File.ReadAllText(project.FileAt($"out/briefs/{hash![..12]}.md")));
        Files.Write(project.FileAt("out/checks/release/approval.json"),"{}");
        Assert.Equal(3,project.SavePlan("--replace",saved!.Data["sha256"]!.ToString()!).Code);
    }
}
