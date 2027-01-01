using Reqnroll;
using static Gia.Tests.DeliveryTests;

namespace Gia.Tests;

public sealed partial class ReleaseStepsTests
{
    string ToPost => project.At("to-post/part16.mp4");
    Result posted = null!;

    [Given("an outdated copy of it in the folder for posting")]
    public void Outdated() => Files.Write(ToPost,"an earlier review movie");

    [When("the operator releases that hash")]
    public void ReleaseForPosting()
    {
        posted = Run(ctx).Execute();
        Assert.Equal(0,posted.Code);
    }

    [Then("the folder for posting holds the released movie under its part number")]
    public void Waiting()
    {
        Assert.Equal([ToPost],Directory.GetFileSystemEntries(project.At("to-post")));
        Assert.Equal(sha,Files.Sha(ToPost));
        Assert.False(Files.SameFile(ToPost,Movie));
        Assert.Contains("TO POST to-post/part16.mp4",posted.Summary);
        Assert.Equal(ToPost,posted.Artifacts["to_post"]);
    }

    [Then("repeating the release after the owner deleted that copy does not bring it back")]
    public void Posted()
    {
        File.Delete(ToPost);
        var again = Run(ctx).Execute();
        Assert.Equal(0,again.Code);
        Assert.False(Path.Exists(ToPost));
        Assert.DoesNotContain(again.Summary,line => line.StartsWith("TO POST",StringComparison.Ordinal));
        Identical();
    }

    [Then("a folder that cannot be written is reported without stopping a release")]
    public void NotWritable()
    {
        Directory.Delete(project.At("to-post"));
        Files.Write(project.At("to-post"),"a file in the way");
        var next = project.Ready(17);
        var response = Run(next).Execute();
        Assert.Equal(0,response.Code);
        Assert.Contains(response.Summary,line => line.StartsWith("WARN Part 17 is released, but to-post/part17.mp4",StringComparison.Ordinal));
        Assert.Equal(ReleaseProject.Sha(17),Files.Sha(project.At("masters/part17.mp4")));
        Assert.Equal("released",Contracts.State(next,17).Word);
        Assert.Equal("a file in the way",File.ReadAllText(project.At("to-post")));
    }
}
