using System.Text.Json.Nodes;
using Reqnroll;
using static Gia.Tests.DeliveryTests;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Deliver approved bytes once and recover safely")]
public sealed partial class ReleaseStepsTests : IDisposable
{
    readonly ReleaseProject project = new();
    Context ctx = null!;
    string sha = ReleaseProject.Sha(16);
    string Movie => project.At("masters/part16.mp4");
    string Evidence => project.At("masters/part16.checks.json");
    string Card => project.At("masters/part16.md");
    string Output(string name) => Path.Combine(ctx.Out,name);
    string Tag => project.Git("rev-parse","refs/tags/part16");
    string Commit => project.Git("rev-parse","HEAD");
    bool previewClean;
    string source = "";
    string changed = "";
    string expected = "";

    [Given("a candidate with a matching checksum file")]
    [Given("a reviewed, committed production with a matching approved hash")]
    [Given("a production approaching release")]
    public void Ready()
    {
        ctx = project.Ready(16);
        source = Commit;
    }

    [When("promotion is attempted without recorded approval")]
    public void Promote()
    {
        var error = Assert.Throws<Failure>(() => Run(ctx).Execute("promote"));
        Assert.Contains("approve this exact SHA",error.Message);
    }

    [Then("promotion is refused")]
    public void Refused()
    {
        Assert.False(File.Exists(Output("checks/release/approval.json")));
        Assert.False(File.Exists(Movie));
    }

    [Then("approval without review notes for that exact candidate is also refused")]
    public void NoNotes()
    {
        Files.Write(Path.Combine(ctx.Film,"notes.md"),"## Candidate "+new string('0',64)+"\nInteresting.\n");
        Assert.Contains("notes.md",Assert.Throws<Failure>(() => Run(ctx).Execute()).Message);
        Refused();
    }

    [When("the operator previews release and then releases that hash")]
    public void ReleaseIt()
    {
        string[] FilesNow() => Directory.EnumerateFiles(ctx.Film,"*",SearchOption.AllDirectories)
            .Order().Select(p => p+Files.Sha(p)).ToArray();
        string[] before = FilesNow();
        var preview = Run(ctx).Execute(dry:true);
        previewClean = preview.Code == 0 && !File.Exists(Movie) && !File.Exists(Output("checks/release/approval.json"))
            && !File.Exists(Output("checks/release/state.json")) && before.SequenceEqual(FilesNow()) && source == Commit;
        Assert.Equal(0,Run(ctx).Execute().Code);
    }

    [Then("the preview creates no approval or delivery")]
    public void Dry() => Assert.True(previewClean);

    [Then("the released MP4 is byte-for-byte the candidate")]
    public void Identical() => Assert.Equal(sha,Files.Sha(Movie));

    [Then("the final card retains the filmmaker's words and adds verified movie facts")]
    public void Filled()
    {
        string card = File.ReadAllText(Card);
        Assert.Contains("A frog signs a lease.",card);
        Assert.Contains("The lease croaks.",card);
        Assert.Contains("Source commit • "+source,card);
        Assert.Contains("SHA-256 • "+sha,card);
        Assert.Contains("Frames • 3 at 30 fps",card);
        Assert.Equal(card,File.ReadAllText(Path.Combine(ctx.Film,"card.md")));
    }

    [Then("the release tag points to the commit with the card and check record")]
    public void TagRight()
    {
        Assert.Equal(Commit,Tag);
        foreach (string name in new[] { "masters/part16.md","masters/part16.checks.json" })
            Assert.Equal(project.Git("hash-object","--",name),project.Git("rev-parse",Tag+":"+name));
    }

    [Then("the MP4 stays out of Git and the live production moves to its archive")]
    public void Archived()
    {
        Assert.Equal("",project.Git("ls-files","--","masters/part16.mp4"));
        Assert.True(File.Exists(Output("release/finished.json")));
        Assert.DoesNotContain(16,Contracts.Live(ctx));
        Assert.Equal("released",Contracts.State(ctx,16).Word);
        Assert.Equal(sha,Durable.Verify(ctx,16,Ratchet.Read(Evidence)).S("master"));
    }

    [When("^the release encounters (.*)$")]
    public void Encounter(string conflict)
    {
        changed = project.At("unrelated");
        expected = File.ReadAllText(changed);
        string named = sha;
        switch (conflict)
        {
            case "a different named hash": named = new string('0',64); break;
            case "different candidate bytes": Files.Write(Output("candidate_16.mp4"),"other movie"); break;
            case "an engine source change": Files.Write(project.At("app/demo.cs"),"other engine"); break;
            case "episode sources changed after approval":
                Run(ctx).Execute(until:"promote");
                Files.Write(Path.Combine(ctx.Film,"script.md"),"revised");
                project.Git("commit","--only","-qm","edit after approval","--","films/16/script.md");
                break;
            case "new unverified media":
                Run(ctx).Execute(until:"card");
                Files.Write(Path.Combine(ctx.Film,"media/new.bin"),"new image");
                break;
            case "an existing delivery destination":
                changed = Card;
                expected = "existing";
                Files.Write(changed,expected);
                break;
            default: throw new ArgumentOutOfRangeException(nameof(conflict));
        }
        Assert.Throws<Failure>(() => Run(ctx,sha:named).Execute());
    }

    [Then("delivery is blocked and existing unrelated files are preserved")]
    public void Preserved()
    {
        Assert.False(File.Exists(Movie));
        Assert.False(File.Exists(Evidence));
        Assert.Equal(expected,File.ReadAllText(changed));
        Assert.True(File.Exists(Output("candidate_16.mp4")));
    }

    [Given("the archive or discard destination is linked, on another filesystem or blocked by a file")]
    public void Blocked()
    {
        Ready();
        Files.Write(Output("discard"),"no folder");
        Assert.NotNull(Durable.Homes(ctx,16));
    }

    [When("release tries to deliver")]
    public void RefuseBlocked()
    {
        Assert.Throws<Failure>(() => Run(ctx).Execute());
        Assert.Equal("no folder",File.ReadAllText(Output("discard")));
        File.Delete(Output("discard"));
        Directory.CreateSymbolicLink(Output("discard"),project.At("house"));
        Assert.NotNull(Durable.Homes(ctx,16));
        Assert.Throws<Failure>(() => Run(ctx).Execute());
        Assert.False(Files.SameDevice(ctx.Film,"/proc"));
    }

    [Then("it stops before publishing the film")]
    public void NoFile()
    {
        Assert.False(File.Exists(Movie));
        Assert.False(File.Exists(Card));
        Assert.False(File.Exists(Evidence));
    }

    [Given("an input used by the film lies among disposable work and a discard name already exists")]
    public void Disposable()
    {
        ctx = project.Ready(16,c =>
        {
            Files.Write(Path.Combine(c.Film,"checks.lua"),"return { inputs = { \"out/work/used.txt\" } }\n");
            Files.Write(Path.Combine(c.Out,"work/used.txt"),"keep");
        });
        Files.Write(Output("work/tmp.txt"),"scratch");
        Files.Write(Output("discard/out/work/tmp.txt"),"scratch");
        Files.Write(Output("versions/duplicate.mp4"),"candidate16");
        Files.Write(Output("versions/other.mp4"),"another copy");
    }

    [When("release files the production away")]
    public void InterruptedMove()
    {
        Assert.Throws<Interrupted>(() => Run(ctx,"linked").Execute());
        Assert.True(File.Exists(Output("work/tmp.txt")));
        Run(ctx).Execute();
    }

    [Then("the input is retained with the durable materials")]
    public void Input()
    {
        var kept = Durable.Verify(ctx,16,Ratchet.Read(Evidence)).A("files").Select(Data.Obj);
        Assert.Contains(kept,p => p.S("path") == "out/work/used.txt" && p.S("storage") == "archive");
        Assert.Equal("keep",File.ReadAllText(Path.Combine(ctx.Film,"out/work/used.txt")));
    }

    [Then("disposable files move aside without replacing earlier files")]
    public void Discard()
    {
        Assert.False(File.Exists(Output("work/tmp.txt")));
        Assert.False(File.Exists(Output("versions/duplicate.mp4")));
        Assert.Equal("another copy",File.ReadAllText(Output("versions/other.mp4")));
        Assert.Equal(sha,Files.Sha(Output("discard/out/versions/duplicate.mp4")));
        Assert.Equal("scratch",File.ReadAllText(Output("discard/out/work/tmp.txt")));
    }

    [Then("an interrupted move can finish without losing a distinct copy")]
    public void Both()
    {
        Assert.Equal("scratch",File.ReadAllText(Output("discard/out/work/tmp-2.txt")));
        Assert.False(Files.SameFile(Output("discard/out/work/tmp.txt"),Output("discard/out/work/tmp-2.txt")));
        Assert.False(File.Exists(Output("discard/out/work/tmp-3.txt")));
    }

    public void Dispose() => project.Dispose();
}
