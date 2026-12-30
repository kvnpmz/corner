using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Plan and claim one independent episode")]
public sealed class ForkSteps : IDisposable
{
    readonly PlanningProject project = new(18);
    Result? preview, saved, refused;
    Result[]? claims;
    string? before;
    bool interrupted;

    public void Dispose() => project.Dispose();

    [Given("the owner has chosen an unused number with no earlier film required")]
    public void Free()
    {
        Assert.Empty(Contracts.Delivered(project.Ctx,true));
        Assert.Equal("free",Contracts.State(project.Ctx,18).Word);
    }

    [When("the filmmaker previews a fork and then performs it")]
    public void Both()
    {
        var files = project.Snapshot();
        preview = project.Ok("fork","18","--dry-run");
        Assert.Equal(files,project.Snapshot());
        Assert.False(Directory.Exists(project.Film));
        Assert.False(Directory.Exists(Locks.Folder(project.Ctx)));
        saved = project.Claim();
    }

    [Then("only the real fork installs the numbered starter files and contract")]
    public void Installed()
    {
        var files = Assert.IsType<string[]>(saved!.Data["files"]);
        Assert.Equal(Assert.IsType<string[]>(preview!.Data["files"]),files);
        Assert.Equal(new[] { "films/18/out/contract.json","films/18/out/installation.json","films/18/card.md" },files);
        Assert.Equal(Contracts.Current,saved.Data["contract"]);
        Contracts.Validate(project.Ctx,18);
        Assert.Equal(Contracts.Reviews,Files.Load(Contracts.Installation(project.Ctx,18)).Obj().A("reviews").Select(r => r.Obj().S("name")));
        Assert.Contains("gia reference find WORDS",string.Join(" ",saved.Summary));
    }

    [Then("the new production inherits no other film's story or takes")]
    public void Empty()
    {
        foreach (string name in new[] { "script.md","voices.lua","scene.lua","set.lua","checks.lua","out/approved.json","run","play.py","release.toml" })
            Assert.False(Path.Exists(project.FileAt(name)));
        Assert.Equal(Card.Starter(project.Ctx,18),File.ReadAllText(project.FileAt("card.md")));
        project.Ok("new","3");
        Contracts.Validate(project.Ctx,3);
    }

    [Given("two callers try to claim the same free number")]
    public void Callers()
    {
        Free();
        using var start = new Barrier(2);
        var results = new Result[2];
        var threads = Enumerable.Range(0,2).Select(i => new Thread(() =>
        {
            start.SignalAndWait();
            results[i] = project.Run(i == 0 ? "fork" : "new","18");
        })).ToArray();
        foreach (var thread in threads) thread.Start();
        foreach (var thread in threads) Assert.True(thread.Join(TimeSpan.FromSeconds(10)));
        claims = results;
    }

    [When("both finish")]
    public void Finish() => Assert.Equal(2,claims!.Length);

    [Then("only one has created the production")]
    public void One()
    {
        Assert.Equal(new[] { 0,3 },claims!.Select(result => result.Code).Order());
        Contracts.Validate(project.Ctx,18);
        Assert.False(Directory.Exists(project.Ctx.PathTo("films","19")));
    }

    [Then("a different free number can still be claimed independently")]
    public void Another()
    {
        project.Ok("fork","24");
        Contracts.Validate(project.Ctx,24);
        Assert.Equal(new[] { 18,24 },Contracts.Live(project.Ctx));
        Files.Write(project.Ctx.PathTo("next","EPISODE.md"),"# Part 19\n");
        Files.Write(project.Ctx.PathTo("masters","part20.md"),"taken");
        Directory.CreateDirectory(project.Ctx.PathTo("archive","corner","part21"));
        Files.Write(project.Ctx.PathTo("masters","part22.mp4"),"released");
        for (int n=19;n<=22;n++) Assert.Equal(3,project.Run("new",n.ToString()).Code);
    }

    [Given(@"^(an interrupted fork with a matching plan|a production that has lost its managed runner) and all remaining managed files match$")]
    public void Lost(string state)
    {
        project.Claim();
        string file = Contracts.Installation(project.Ctx,18);
        before = Files.Sha(file);
        File.Delete(file);
        Files.Write(project.FileAt("sound.lua"),"return {gain=1}\n");
        interrupted = state.StartsWith("an interrupted",StringComparison.Ordinal);
        if (interrupted)
        {
            string marker = Contracts.Pending(project.Ctx,18);
            Files.Save(marker,new { files=new {} });
            var check = project.Ok("prompt","check","18");
            Assert.Equal("interrupted",check.Data["state"]);
            Assert.Equal("gia fork 18",Assert.Single(check.Next));
            Assert.Equal(3,project.Run("fork","18").Code);
            Files.Save(marker,Fork.Manifest(Fork.Plan(project.Ctx,18)));
        }
        else Files.Write(project.FileAt("card.md"),"# Part 18 • My work\n");
        Assert.Equal(3,Assert.Throws<Failure>(() => Contracts.Validate(project.Ctx,18)).Code);
    }

    [When("the filmmaker repeats the fork for the same episode")]
    public void Repeat()
    {
        var files = project.Snapshot();
        preview = project.Ok("fork","18","--dry-run");
        Assert.Equal(files,project.Snapshot());
        saved = project.Claim();
    }

    [Then("missing managed files are restored and existing work is preserved")]
    public void Restored()
    {
        Assert.Equal(new[] { "films/18/out/installation.json" },Assert.IsType<string[]>(saved!.Data["files"]));
        Assert.Equal(Assert.IsType<string[]>(preview!.Data["files"]),Assert.IsType<string[]>(saved.Data["files"]));
        Assert.Equal(true,saved.Data[interrupted ? "resumed" : "restored"]);
        Assert.Equal(before,Files.Sha(Contracts.Installation(project.Ctx,18)));
        Assert.Equal("return {gain=1}\n",File.ReadAllText(project.FileAt("sound.lua")));
        if (!interrupted) Assert.Equal("# Part 18 • My work\n",File.ReadAllText(project.FileAt("card.md")));
        Assert.False(File.Exists(Contracts.Pending(project.Ctx,18)));
        Contracts.Validate(project.Ctx,18);
        Assert.Equal(3,project.Run("fork","18").Code);
    }

    [Given(@"^(a downgraded contract|a linked episode destination|a missing compulsory review|an incomplete workspace migration)$")]
    public void Unsafe(string problem)
    {
        switch (problem)
        {
            case "a downgraded contract":
                project.Claim();
                var record = Contracts.Identity(18);
                record["contract"] = "directed-unstamped";
                Files.Save(Contracts.Contract(project.Ctx,18),record);
                break;
            case "a linked episode destination":
                Directory.CreateDirectory(project.Ctx.PathTo("films"));
                Directory.CreateSymbolicLink(project.Film,project.Root);
                break;
            case "a missing compulsory review":
                project.Claim();
                string path = Contracts.Installation(project.Ctx,18);
                var data = Files.Load(path).Obj();
                data.A("reviews").RemoveAt(1);
                Files.Save(path,data);
                break;
            case "an incomplete workspace migration":
                Files.Write(project.Ctx.PathTo("archive","lock-in","INCOMPLETE"),"interrupted");
                break;
        }
    }

    [When("the caller requests an operation that requires valid production wiring")]
    public void Need()
    {
        refused = project.Run("fork","18");
        Assert.Equal(3,Assert.Throws<Failure>(() => Contracts.Validate(project.Ctx,18)).Code);
    }

    [Then("the operation is refused")]
    public void Refused()
    {
        Assert.Equal(3,refused!.Code);
        Assert.False(Contracts.Installed(project.Ctx,18));
    }
}
