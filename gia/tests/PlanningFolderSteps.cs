using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Keep the sources and generated work of one film together")]
public sealed class PlanningFolderSteps : IDisposable
{
    readonly PlanningProject project = new(26);
    Dictionary<string,string> before = [];
    string? history;
    Result? saved, claim;
    System.Text.Json.Nodes.JsonObject? lines;
    public void Dispose() => project.Dispose();

    [Given("^a writing session left a script in films/26$")]
    public void Written()
    {
        Files.Write(project.FileAt("script.md"),"**M / bus** Late again.\n");
        var command = project.Ok("prompt","plan","26");
        Assert.Contains(project.FileAt("script.md"),Assert.IsType<string>(command.Data["prompt"]));
    }

    [When("the planner saves a brief and the director claims Part 26")]
    public void Plan()
    {
        project.Begin();
        before = Directory.EnumerateFiles(project.Film).ToDictionary(path => path,Files.Sha);
        project.Claim();
    }

    [Then("the script and brief are still at the same paths with the same bytes")]
    public void Retained()
    {
        Assert.Equal(2,before.Count);
        foreach (var (path,hash) in before) Assert.Equal(hash,Files.Sha(path));
    }

    [Then("the only new authored file is the film card")]
    public void CardOnly() =>
        Assert.Equal(project.FileAt("card.md"),Assert.Single(Directory.EnumerateFiles(project.Film).Except(before.Keys)));

    [Then("^the production records are all under films/26/out$")]
    public void Generated()
    {
        Assert.Equal(project.Out,Assert.Single(Directory.EnumerateDirectories(project.Film)));
        Assert.Equal(before[project.FileAt("script.md")],Files.Sha(project.FileAt("out/briefs/draft.md")));
        Assert.Equal(new[] { "contract.json","installation.json" },Directory.EnumerateFiles(project.Out).Select(Path.GetFileName).Order());
    }

    [Given("a film with a card, a local Lua helper and media but no generated work")]
    public void Checkout()
    {
        Files.Write(project.FileAt("card.md"),"# Part 26 • Example • Bus\n");
        Files.Write(project.FileAt("helper.lua"),"return {answer=17}\n");
        Files.Write(project.FileAt("set.lua"),"return {bus=require('helper').answer}\n");
        Files.Write(project.FileAt("media/sign.txt"),"NO SERVICE\n");
        before = Directory.EnumerateFiles(project.Film,"*",SearchOption.AllDirectories).ToDictionary(path => path,Files.Sha);
    }

    [When("the director checks the proposed repair and installs the missing records")]
    public void Repair()
    {
        var plan = project.Ok("fork","26","--dry-run");
        Assert.False(Directory.Exists(project.Out));
        claim = project.Claim();
        Assert.Equal(Assert.IsType<string[]>(plan.Data["files"]),Assert.IsType<string[]>(claim.Data["files"]));
        Assert.Equal(true,claim.Data["restored"]);
        Contracts.Validate(project.Ctx,26);
    }

    [Then("all authored files still have their original contents")]
    public void Preserved()
    {
        Assert.Equal(4,before.Count);
        foreach (var (path,sha) in before) Assert.Equal(sha,Files.Sha(path));
    }

    [Then("the film can load its own helper without a starter script")]
    public void Helper()
    {
        using var state = new FilmLua(project.Film,project.Ctx.House);
        Assert.Equal(17,state.Read("set").Obj().I("bus"));
        Assert.Equal(new[] { "helper.lua","set.lua" },Directory.EnumerateFiles(project.Film,"*.lua").Select(Path.GetFileName).Order());
    }

    [Given("the earlier series has a finished Part 26")]
    public void Historical()
    {
        string old = project.Ctx.PathTo("previous");
        history = Path.Combine(old,"films","part26.mp4");
        Files.Write(history,"previous");
        File.AppendAllText(project.Ctx.PathTo("gia.toml"),$"[paths]\ncorner = \"{old}\"\n");
    }

    [When("the director claims the same number for a local remake")]
    public void Remake() => claim = project.Claim();

    [Then("the reference still selects the historical master")]
    public void HistoricalOnly()
    {
        var ctx = new Context(Program.Home,["--project",project.Root]);
        Assert.Equal(history,Contracts.Master(ctx,26));
        Assert.Equal("previous",File.ReadAllText(history!));
        Assert.Empty(Contracts.Delivered(ctx));
        Assert.Equal(new[] { 26 },Contracts.Delivered(ctx,true));
    }

    [Then("the local film has its own card and no inherited takes")]
    public void Independent()
    {
        Assert.Equal("production",Contracts.State(project.Ctx,26).Word);
        Assert.True(Files.Singular(project.FileAt("card.md")));
        Assert.False(File.Exists(project.FileAt("out/approved.json")));
    }

    [Given("a local production whose release marker and master are present")]
    public void Finished()
    {
        project.Begin();
        project.Claim();
        Files.Write(project.FileAt("out/release/finished.json"),"{}");
        Files.Write(project.Ctx.PathTo("masters","part26.mp4"),"local");
        before = project.Snapshot();
    }

    [When("a revision or a fresh claim tries to reuse its number")]
    public void Reuse()
    {
        saved = project.SavePlan("--replace",Files.Sha(project.Brief));
        claim = project.Run("new","26");
    }

    [Then("both requests are refused")]
    public void Frozen()
    {
        Assert.Equal(3,saved!.Code);
        Assert.Equal(3,claim!.Code);
    }

    [Then("the production and master are unchanged and absent from active work")]
    public void Kept()
    {
        Assert.Equal("released",Contracts.State(project.Ctx,26).Word);
        Assert.Empty(Contracts.Live(project.Ctx));
        Assert.Equal(before,project.Snapshot());
    }

    [Given("an authored Lua module and two snapshots of the early cut")]
    public void Snapshots()
    {
        string text = "local t = 1\n\nreturn {t=t}\n";
        Files.Write(project.FileAt("set.lua"),text);
        foreach (var folder in new[] { "night","night-previous-2" })
            Files.Write(project.FileAt($"out/work/early/{folder}/inputs/films/26/set.lua"),text);
    }

    [When("the director measures authored source lines")]
    public void Measure() => lines = Fitness.Static(project.Ctx,26).Lines;

    [Then("the report counts the module once and identifies the excluded snapshots")]
    public void Excluded()
    {
        Assert.Equal(2,lines!.I("authored"));
        Assert.Equal(6,lines!.I("raw"));
        Assert.Equal(2,lines!.A("exclusions").Count);
        Assert.All(lines!.A("exclusions"),row => Assert.Equal("workprint snapshot",row.Obj().S("reason")));
    }
}
