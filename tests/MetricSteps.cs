using Reqnroll;
using System.Text.Json.Nodes;

namespace Gia.Tests;

[Binding]
public sealed class MetricSteps : IDisposable
{
    MetricProject project=null!;
    JsonObject found=null!,ep=null!;

    [Given("local session fixtures containing production kickoffs, restarts and long gaps")]
    public void Sources()
    {
        project=new MetricProject();
        string other=MetricProject.Id.Replace('1','2');
        project.Rollout(duration:90000);
        project.Rollout(other,end:4200);
        project.Registry($"[episodes.P12.sessions]\ncodex.prod=[\"{MetricProject.Id}\",\"{other}\"]\n");
    }

    [When("the operator discovers sessions and measures a production")]
    public void Discover()
    {
        found=project.Cli("metrics","--discover","12");
        ep=project.Measured();
    }

    [Then("matching sessions can be identified")]
    public void Identify()
    {
        Assert.Equal(["S_PLAN"],found.O("goose").A("plan").Strings());
        Assert.Equal(["S_PROD"],found.O("goose").A("prod").Strings());
        Assert.Equal([MetricProject.Id,MetricProject.Id.Replace('1','2')],found.O("codex").A("prod").Strings());
    }

    [Then("recorded active time can be distinguished from a wall-clock fallback with a gap")]
    public void Distinguish()
    {
        Assert.Equal(1,ep.I("backend_timed_turns"));
        Assert.Equal([1.5,70],ep.A("prod_turn_minutes").Doubles());
        Assert.Equal(71.5,ep.N("prod_active_min"));
        Assert.Equal(8.5,ep.N("wall_minus_active_min"));
        Assert.Single(ep.A("review_gaps"));
    }

    public void Dispose() => project?.Dispose();
}
