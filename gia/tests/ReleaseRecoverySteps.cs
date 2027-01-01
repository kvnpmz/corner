using System.Text.Json.Nodes;
using Reqnroll;
using static Gia.Tests.DeliveryTests;

namespace Gia.Tests;

public sealed partial class ReleaseStepsTests
{
    string kept = "";
    string released = "";
    Context other = null!;
    bool busy;
    string mapped = "";
    string direct = "";
    string unresolved = "";
    JsonObject? checkedArchive;

    [Given("the owner retracts approval before the movie is published")]
    public void Retract()
    {
        Ready();
        Assert.Throws<Interrupted>(() => Run(ctx,"prepared").Execute());
        Assert.Throws<Failure>(() => Run(ctx,sha:new string('a',64)).Withdraw());
        Assert.Equal(sha,Recovery.Approved(ctx,16));
    }

    [When("the operator withdraws the exact recorded hash")]
    public void Withdraw()
    {
        var response = Run(ctx).Withdraw();
        kept = project.At((string)response.Data["kept"]!);
        Assert.Equal(0,response.Code);
    }

    [Then("the approval history is kept and the production reopens")]
    public void Reopened()
    {
        Assert.Equal(sha,Ratchet.Read(Path.Combine(kept,"release/approval.json")).S("approved_sha256"));
        Assert.True(File.Exists(Path.Combine(kept,"delivery.json")));
        Assert.True(File.Exists(Path.Combine(kept,"release/state.json")));
        Assert.False(File.Exists(Output("checks/release/state.json")));
        Assert.Contains("withdrawn",File.ReadLines(Output("release/journal.jsonl")).Last());
        Contracts.Guard(ctx,16);
        RenderCut.Writable(ctx);
    }

    [Then("another release requires fresh approval")]
    public void Again()
    {
        Assert.Throws<Failure>(() => Run(ctx).Execute(from:"promote"));
        NoFile();
        Assert.True(File.Exists(Output("candidate_16.mp4")));
    }

    [Then("withdrawal of the wrong hash or a published film is refused")]
    public void CannotWithdraw()
    {
        Run(ctx).Execute();
        Assert.Throws<Failure>(() => Run(ctx).Withdraw());
        Assert.Equal(sha,Recovery.Approved(ctx,16));
        Identical();
    }

    [Given("delivery stopped after creating local release files and before committing the records")]
    public void BeforeCommit()
    {
        Ready();
        Assert.Throws<Interrupted>(() => Run(ctx,"published").Execute());
        Assert.Equal(source,Commit);
        Assert.True(Files.SameFile(Movie,Output("candidate_16.mp4")));
    }

    [When("the operator retries with the same hash and unchanged matching files")]
    public void Retry()
    {
        Assert.Throws<Failure>(() => Run(ctx,sha:new string('1',64)).Execute());
        Assert.Equal(0,Run(ctx).Execute().Code);
    }

    [Then("delivery can finish with a single tagged release")]
    public void OneTag()
    {
        Assert.Equal("1",project.Git("rev-list","--count",source+"..HEAD"));
        TagRight();
        Archived();
    }

    [Then("a failed commit preserves the production inputs")]
    public void FailedCommit()
    {
        var ctx2 = project.Ready(17);
        string hook = project.At(".git/hooks/pre-commit");
        Directory.CreateDirectory(Path.GetDirectoryName(hook)!);
        File.CreateSymbolicLink(hook,"/usr/bin/false");
        string before = Commit;
        Assert.Contains("git commit failed",Assert.Throws<Failure>(() => Run(ctx2).Execute()).Message);
        Assert.Equal(before,Commit);
        Assert.Equal(ReleaseProject.Sha(17),Files.Sha(Path.Combine(ctx2.Out,"candidate_17.mp4")));
        Assert.True(File.Exists(Path.Combine(ctx2.Out,"direction.json")));
        Assert.True(File.Exists(Path.Combine(ctx2.Film,"script.md")));
        Assert.False(File.Exists(project.At("masters/part17.mp4")));
        Assert.False(File.Exists(project.At("masters/part17.md")));
        File.Delete(hook);
        Assert.Equal(0,Run(ctx2).Execute().Code);
    }

    [Given("^delivery stopped at (release commit|scratch cleanup|archive rename|tag creation)$")]
    public void Paused(string boundary)
    {
        Ready();
        string stop = boundary switch
        {
            "release commit" => "commit","scratch cleanup" => "cleanup","archive rename" => "rename",
            "tag creation" => "tag",_ => throw new ArgumentOutOfRangeException(nameof(boundary))
        };
        Files.Write(project.At("aside"),"staged");
        project.Git("add","--","aside");
        Files.Write(project.At("aside"),"working copy");
        Assert.Throws<Interrupted>(() => Run(ctx,stop).Execute());
        released = Commit;
        Assert.NotEqual(source,released);
        Files.Write(project.At("unrelated"),"later commit");
        project.Git("commit","--only","-qm","Later work","--","unrelated");
        changed = Commit;
    }

    [When("the operator repeats release with the matching hash")]
    public void Continue() => Assert.Equal(0,Run(ctx).Execute().Code);

    [Then("the original release commit and exact local movie are retained")]
    public void KeptCommit()
    {
        Assert.Equal(released,Tag);
        Assert.Equal(changed,Commit);
        Identical();
    }

    [Then("archiving and tagging finish without including unrelated work")]
    public void Separate()
    {
        Archived();
        Assert.Equal("staged",project.Git("show",":aside"));
        Assert.Equal("working copy",File.ReadAllText(project.At("aside")));
        Assert.DoesNotContain("aside",project.Git("show","--format=","--name-only",Tag));
        Assert.Equal("original text",project.Git("show",Tag+":unrelated"));
    }

    [Then("another identical retry creates no additional release commit")]
    public void NoExtraCommit()
    {
        Continue();
        Assert.Equal(changed,Commit);
        Assert.Equal(released,Tag);
    }

    [Given("a release was interrupted after committing")]
    public void AfterCommit()
    {
        Ready();
        Assert.Throws<Interrupted>(() => Run(ctx,"commit").Execute());
        released = Commit;
    }

    [When("^recovery encounters (.*)$")]
    public void Problem(string problem)
    {
        switch (problem)
        {
            case "a missing durable file":
                changed = Output("checks/render.json");
                File.Delete(changed);
                break;
            case "a conflicting tag":
                changed = "tag";
                expected = source;
                project.Git("update-ref","refs/tags/part16",source);
                break;
            case "a changed local movie":
                changed = Movie;
                expected = "different movie";
                Files.Write(changed,expected);
                break;
            default: throw new ArgumentOutOfRangeException(nameof(problem));
        }
        Assert.Throws<Failure>(() => Run(ctx).Execute());
    }

    [Then("it refuses to claim a verified delivery or replace conflicting material")]
    public void Conflict()
    {
        Assert.Equal(released,Commit);
        Assert.DoesNotContain("verified",File.ReadLines(Output("release/journal.jsonl")).Last());
        if (changed == "tag") Assert.Equal(expected,Tag);
        else if (changed == Movie) Assert.Equal(expected,File.ReadAllText(changed));
        else Assert.False(Path.Exists(changed));
    }

    [Given("two ready episodes with unrelated hashes")]
    public void Two()
    {
        Ready();
        other = project.Ready(17);
    }

    [When("their releases overlap")]
    public async Task Overlap()
    {
        using var resume = new ManualResetEventSlim(false);
        var entered = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
        var first = Task.Run(() => new ReleaseSteps(ctx,16,sha,
            c => Ratchet.Read(Path.Combine(c.Out,"checks/evidence-index.json")),step =>
            {
                if (step != "approve") return;
                entered.SetResult();
                if (!resume.Wait(TimeSpan.FromSeconds(30))) throw new TimeoutException();
            }).Execute());
        try
        {
            await entered.Task.WaitAsync(TimeSpan.FromSeconds(15));
            busy = Assert.Throws<Failure>(() => Run(ctx).Execute()).Message.Contains("in use",StringComparison.Ordinal);
            Assert.Equal(0,Run(other).Execute().Code);
        }
        finally { resume.Set(); }
        Assert.Equal(0,(await first).Code);
    }

    [Then("each has its own release record and movie")]
    public void Distinct()
    {
        foreach (int n in new[] { 16,17 })
        {
            string named = ReleaseProject.Sha(n);
            Assert.Equal(named,Files.Sha(project.At($"masters/part{n}.mp4")));
            Assert.Equal(named,Ratchet.Read(project.At($"masters/part{n}.checks.json")).O("verified").S("master_sha256"));
            Durable.Complete(project.Film(n),n);
        }
        Assert.NotEqual(Tag,project.Git("rev-parse","refs/tags/part17"));
    }

    [Then("a second simultaneous writer for the same release is refused")]
    public void Same() => Assert.True(busy);

    [Given("a released movie with check records but no accessible archive")]
    public void MissingArchive()
    {
        Ready();
        Run(ctx).Execute();
        Directory.Move(ctx.Film,project.At("unavailable"));
    }

    [When("its delivered bytes are verified")]
    public void Inspect() => Assert.Equal(sha,Ratchet.Baseline(ctx,16).S("sha256"));

    [Then("delivery can be confirmed separately from archive recoverability")]
    public void Separated()
    {
        Durable.Complete(ctx,16);
        Assert.Throws<Failure>(() => Durable.Verify(ctx,16,Ratchet.Read(Evidence)));
    }

    [Then("historical evidence cannot authorize a new production under that number")]
    public void Historical()
    {
        var record = Ratchet.Read(Evidence);
        foreach (string key in new[] { "schema","contract","manifest_sha256" }) record.Remove(key);
        Files.Save(Evidence,record);
        Files.Save(project.At("history/index.json"),new { parts = new[] { new { part = 16,layout = "legacy",
            master = new { sha256 = sha },checks = new { sha256 = Files.Sha(Evidence) } } } });
        Assert.Equal("legacy",Contracts.Released(ctx,16));
        Assert.Throws<Failure>(() => Contracts.Guard(ctx,16));
        Assert.Throws<Failure>(() => Contracts.Validate(ctx,16));
        Assert.Throws<Failure>(() => Fork.Run(new Context(project.Root,["fork","16","--dry-run"])));
        Identical();
    }

    [Given("the approval names the original source commit")]
    [Given("a durable manifest names the same original commit as the release")]
    public void Original()
    {
        Ready();
        Run(ctx).Execute();
        Assert.Equal(source,Ratchet.Read(Evidence).O("approval").S("commit"));
        Assert.Equal(source,Ratchet.Read(Output("checks/delivery.json")).S("source"));
    }

    void Map(string target) => Files.Save(project.At("history/commits.json"),new Dictionary<string,string> { [source] = target });

    [Given("that commit has a new ID in this checkout")]
    public void Replayed()
    {
        mapped = project.Git("commit-tree",source+"^{tree}","-m","replay sources");
        Assert.NotEqual(source,mapped);
        Map(mapped);
    }

    [When("the repository looks up that commit")]
    public void Find()
    {
        direct = Repository.Source(ctx,source);
        Replayed();
    }

    [Then("a recorded replacement ID is used if present and otherwise the recorded ID is used")]
    public void BothWays()
    {
        Assert.Equal(source,direct);
        Assert.Equal(mapped,Repository.Source(ctx,source));
    }

    [Then("the resulting commit must exist")]
    public void Missing()
    {
        Map(new string('1',40));
        unresolved = Assert.Throws<Failure>(() => Repository.Source(ctx,source)).Message;
    }

    [Then("an unresolved ID points the operator to release history")]
    public void Hint() => Assert.Contains("history/README.md",unresolved);

    [When("the archive is verified against the mapped commit")]
    public void ReadAgain() => checkedArchive = Durable.Verify(ctx,16,Ratchet.Read(Evidence));

    [Then("matching Git file bytes pass and the resolved source ID is returned")]
    public void Resolved()
    {
        Assert.Equal(mapped,checkedArchive!.S("source"));
        Assert.Equal(source,Ratchet.Read(Output("checks/delivery.json")).S("source"));
    }

    [Then("a mismatched source file still fails with its path")]
    public void Wrong()
    {
        Files.Write(project.At("app/demo.cs"),"changed engine");
        project.Git("commit","--only","-qm","new engine","--","app/demo.cs");
        Map(Commit);
        Assert.Contains("source mismatch app/demo.cs",Assert.Throws<Failure>(ReadAgain).Message);
    }
}
