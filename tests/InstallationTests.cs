using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class InstallationTests
{
    [Theory]
    [InlineData(1)]
    [InlineData(54)]
    public void ExactIdentityAndCompulsoryReviews(int n)
    {
        using var project = new PlanningProject(n);
        project.Claim();
        var ctx = project.Ctx;
        string contract = Contracts.Contract(ctx,n);
        string original = File.ReadAllText(contract);
        foreach (var changed in new[] { original.Replace("\"schema\": 1","\"schema\": true"),
            original.Replace("\"schema\": 1","\"schema\": 1.0"),original.Replace("{","{\"new_key\":1,"),
            original.Replace("{","{\"schema\":1,"),original.Replace(Contracts.Current,"directed-unstamped"),
            original.Replace("templates_sha256","absent"),original.Replace("style-1","style-2") })
        {
            Files.Write(contract,changed);
            Assert.False(Contracts.Installed(ctx,n));
            Assert.Equal(3,Assert.Throws<Failure>(() => Contracts.Validate(ctx,n)).Code);
            Assert.Equal(3,project.Run("fork",n.ToString()).Code);
            Assert.Equal(changed,File.ReadAllText(contract));
        }
        Files.Write(contract,original);
        Contracts.Validate(ctx,n);
        string installed = Contracts.Installation(ctx,n);
        var record = Files.Load(installed).Obj();
        foreach (var field in new[] { "force","deep","required","name" })
        {
            var changed = record.DeepClone().AsObject();
            if (field == "name") changed.A("reviews")[0]!["name"] = "other";
            else if (field == "required") changed.A("reviews")[0]!["required"] = false;
            else changed[field] = false;
            Files.Save(installed,changed);
            Assert.Equal(3,Assert.Throws<Failure>(() => Contracts.Validate(ctx,n)).Code);
        }
    }

    [Fact]
    public void TheFirstDraftSurvivesTheRewriteAndIsCheckedOnResume()
    {
        using var project=new PlanningProject(18);
        string script=project.FileAt("script.md");
        string archived=project.FileAt("out/briefs/draft.md");
        const string first="Gus: Where’s Marv?\r\nMarv: On the bus.\r\n";
        Files.Write(script,first);
        var plan=Fork.Plan(project.Ctx,18);
        Assert.Equal(first,plan["out/briefs/draft.md"]);
        project.Ok("fork","18","--dry-run");
        Assert.False(File.Exists(archived));
        Files.Save(Contracts.Pending(project.Ctx,18),Fork.Manifest(plan));
        Files.Write(script,"Gus: Where's the bus?\n");
        Assert.Equal(3,project.Run("fork","18").Code);
        Assert.False(File.Exists(archived));
        Files.Write(script,first);
        project.Claim();
        Assert.Equal(Files.Sha(script),Files.Sha(archived));
        Files.Write(script,"**M / last** I was late.");
        Assert.Equal(3,project.Run("fork","18").Code);
        File.Delete(Contracts.Installation(project.Ctx,18));
        project.Claim();
        Assert.Equal(first,File.ReadAllText(archived));
    }

    [Fact]
    public void SignedPartialInstallationRefusesChangedCard()
    {
        using var project = new PlanningProject(18);
        project.Claim();
        Files.Save(Contracts.Pending(project.Ctx,18),Fork.Manifest(Fork.Plan(project.Ctx,18)));
        File.Delete(Contracts.Installation(project.Ctx,18));
        Files.Write(project.FileAt("card.md"),"# Part 18 • Hand edit\n");
        Assert.Equal(3,project.Run("fork","18").Code);
        Assert.False(File.Exists(Contracts.Installation(project.Ctx,18)));
        Assert.Equal("# Part 18 • Hand edit\n",File.ReadAllText(project.FileAt("card.md")));
    }

    [Theory]
    [InlineData("checks/release/approval.json")]
    [InlineData("checks/release/state.json")]
    [InlineData("release/approval.json")]
    [InlineData("release/finished.json")]
    public void EveryReleaseMarkerFreezesChanges(string marker)
    {
        using var project = new PlanningProject(18);
        string sha = project.Begin();
        project.Claim();
        Files.Write(project.FileAt("out/"+marker),"{}");
        Assert.Equal(3,Assert.Throws<Failure>(() => Contracts.Guard(project.Ctx,18)).Code);
        Assert.Equal(3,project.SavePlan("--replace",sha).Code);
        File.Delete(Contracts.Installation(project.Ctx,18));
        Assert.Equal(3,project.Run("fork","18").Code);
        Assert.False(File.Exists(Contracts.Installation(project.Ctx,18)));
    }
}
