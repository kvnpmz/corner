using System.Text.Json.Nodes;

namespace Gia.Tests;

internal sealed class Interrupted(string step) : Exception(step);

public sealed class DeliveryTests
{
    internal static ReleaseSteps Run(Context ctx,string? stop=null,string? sha=null) =>
        new(ctx,ctx.Episode!.Value,sha ?? ReleaseProject.Sha(ctx.Episode!.Value),
            c => Ratchet.Read(Path.Combine(c.Out,"checks/evidence-index.json")),
            step => { if (step == stop) throw new Interrupted(step); });

    [Theory]
    [InlineData("approve")]
    [InlineData("promote")]
    [InlineData("verify")]
    [InlineData("card")]
    [InlineData("prepared")]
    [InlineData("published")]
    [InlineData("commit")]
    [InlineData("cleanup")]
    [InlineData("rename")]
    [InlineData("tag")]
    [InlineData("verified")]
    [InlineData("deliver")]
    public void EveryBoundaryCanResumeWithoutASpuriousCommit(string boundary)
    {
        using var sample = new ReleaseProject();
        var ctx = sample.Ready(16);
        string source = sample.Git("rev-parse","HEAD");
        Assert.Throws<Interrupted>(() => Run(ctx,boundary).Execute());
        Assert.Equal(0,Run(ctx).Execute().Code);
        Assert.Equal(0,Run(ctx).Execute().Code);
        Assert.Equal("1",sample.Git("rev-list","--count",source+"..HEAD"));
        Assert.Equal(sample.Git("rev-parse","HEAD"),sample.Git("rev-parse","refs/tags/part16"));
        Assert.Equal("",sample.Git("status","--porcelain"));
        Durable.Complete(ctx,16);
        Assert.Equal(["custom"],Repository.ExtraReviews(ctx,16));
    }
}
