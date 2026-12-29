namespace Gia.Tests;

public sealed class RepositoryTests
{
    [Fact]
    public void ApprovedSourceBindsOnlyTheSelectedPartAndSharedTools()
    {
        using var sample = new ReleaseProject();
        var ctx = sample.Ready(16);
        string head = Repository.Revision(ctx,16);
        sample.Ready(17);
        Assert.Equal(head,Repository.Revision(ctx,16,head));
        Files.Write(sample.At("app/demo.cs"),"different code");
        Assert.Contains("shared files",Assert.Throws<Failure>(() => Repository.Revision(ctx,16)).Message);
        Assert.Contains("since the approval",Assert.Throws<Failure>(() => Repository.Revision(ctx,16,head)).Message);
    }

    [Fact]
    public void RefusesStagedEpisodeChangesAndDoesNotFallThroughToParentRepository()
    {
        using var sample = new ReleaseProject();
        var ctx = sample.Start(16);
        sample.Git("add","films/16/script.md");
        Assert.Throws<Failure>(() => Prepare.Record(ctx,16,() => throw new InvalidOperationException(),_ => {}));
        Assert.Equal("films/16/script.md",sample.Git("diff","--name-only","--cached"));
        var nested = Directory.CreateDirectory(sample.At("uninitialized"));
        Assert.Throws<Failure>(() => Repository.Git(new Context(sample.Root,["--project",nested.FullName]),"rev-parse","HEAD"));
    }
}
