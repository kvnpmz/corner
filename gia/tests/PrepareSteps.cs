using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Produce and inspect a cut without losing previous work")]
public sealed class PrepareSteps : IDisposable
{
    readonly ReleaseProject project = new();
    readonly List<(string Hash,string Name)> commits = [];

    [Given("changed sources for two episodes and unrelated work")]
    public void Changed()
    {
        foreach (int n in new[] { 16,19 }) project.Start(n);
        Files.Write(project.At("unrelated"),"staged\n");
        project.Git("add","--","unrelated");
        Files.Write(project.At("unrelated"),"unstaged\n");
        Files.Write(project.At("untracked"),"left here");
    }

    void PrepareOne(int n)
    {
        var ctx = project.Film(n);
        Prepare.Record(ctx,n,() => ReleaseProject.Conform(ctx),_ => {});
    }

    [When("the filmmakers prepare their respective edits")]
    public async Task Concurrent()
    {
        await Task.WhenAll(Task.Run(() => PrepareOne(16)),Task.Run(() => PrepareOne(19)));
        foreach (string row in project.Git("log","--reverse","--format=%H %s").Split('\n').Skip(1))
        {
            string[] pair = row.Split(' ',2);
            commits.Add((pair[0],pair[1]));
        }
    }

    [Then("each changed episode records its own sources before its generated edit")]
    public void Order()
    {
        Assert.Equal(4,commits.Count);
        foreach (int n in new[] { 16,19 })
            Assert.Equal([$"Record Part {n} sources",$"Record Part {n} conform"],
                commits.Select(p => p.Name).Where(s => s.Contains($"Part {n} ")));
    }

    [Then("each commit is confined to that episode")]
    public void Scope()
    {
        foreach (var (hash,name) in commits)
        {
            string part = name.Split(' ')[2];
            string[] paths = project.Git("show","--format=","--name-only",hash).Split('\n');
            Assert.All(paths,s => Assert.StartsWith($"films/{part}/",s));
            Assert.Contains(name.EndsWith("conform",StringComparison.Ordinal)
                ? $"films/{part}/out/direction.json" : $"films/{part}/script.md",paths);
        }
    }

    [Then("unrelated staging and unstaged changes survive")]
    public void Apart()
    {
        Assert.Equal("unrelated",project.Git("diff","--cached","--name-only"));
        Assert.Equal("staged",project.Git("show",":unrelated"));
        Assert.Equal("unstaged\n",File.ReadAllText(project.At("unrelated")));
        Assert.Equal("left here",File.ReadAllText(project.At("untracked")));
    }

    [Then("repeating unchanged preparation creates no extra source or conform commit")]
    public void Repeat()
    {
        string head = project.Git("rev-parse","HEAD");
        PrepareOne(16);
        PrepareOne(19);
        Assert.Equal(head,project.Git("rev-parse","HEAD"));
        Apart();
    }

    public void Dispose() => project.Dispose();
}

[Binding]
[Scope(Feature="Let an operator or assistant act on reliable local state")]
public sealed class RatchetCommandSteps : IDisposable
{
    readonly ReleaseProject project = new();
    string Pin => project.At("benchmarks/part16.json");

    [Given("an eligible movie with verified evidence")]
    public void Released()
    {
        var ctx = project.Ready(16);
        DeliveryTests.Run(ctx).Execute();
        Directory.CreateDirectory(project.At("benchmarks"));
    }

    [When("the operator previews a benchmark recording")]
    public void Preview()
    {
        var preview = RatchetCommand.Run(new(project.Root,["ratchet","16","--record","--dry-run"]));
        Assert.Equal(0,preview.Code);
        Assert.Contains(preview.Summary,line => line == "Would create benchmarks/part16.json");
    }

    [Then("no new benchmark is written")]
    public void Dry() => Assert.False(Path.Exists(Pin));

    [Then("explicit recording cannot overwrite an existing one")]
    public void Preserve()
    {
        Result Record() => RatchetCommand.Run(new(project.Root,["ratchet","16","--record"]));
        Assert.Equal(0,Record().Code);
        string hash = Files.Sha(Pin);
        Assert.Throws<Failure>(Record);
        Assert.Equal(hash,Files.Sha(Pin));
    }
    public void Dispose() => project.Dispose();
}
