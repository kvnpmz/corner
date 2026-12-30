using System.Text.Json.Nodes;
using Reqnroll;
using static Gia.Tests.ClearanceScenes;

namespace Gia.Tests;

[Binding]
public sealed class ClearanceSteps : IDisposable
{
    ClearanceStage stage = null!;
    JsonObject report = null!;
    Capacity capacity;
    int budget;
    double sole;
    ClearanceFilm? film;
    Play? play;
    ContactPair[] seen = [];

    [Given("a grip with an allowed depth and two measured surfaces")]
    public void Hold() => stage = ClearanceScenes.Pairs(4, (f, _) =>
        f == 3 ? [new ContactPair("M hands", [], "glass", Wall)] : [Grip(f == 1 ? .006 : .002, .004)]);

    [When("every relevant frame is swept")]
    public void Sweep() => report = MeshChecks.Sweep(stage);

    [Then("penetration beyond the allowance reports the pair, frames and depth")]
    public void GripDepth()
    {
        Assert.Equal(4, report.I("pairs"));
        string line = MeshChecks.Findings(report)[0];
        Assert.StartsWith("frame 1: M hand and glass overlap 6.0 mm,", line);
        Assert.EndsWith("over the 4.0 mm allowed", line);
        var grip = MeshChecks.Cases(report)[0].Obj();
        Assert.Equal(1, grip.I("worst"));
        Assert.Equal(.006, grip.N("value"), 6);
        Assert.Equal(.004, grip.N("allow"));
    }

    [Then("a missing surface cannot count as clear")]
    public void Empty()
    {
        Assert.Equal("frame 3 M hands and glass: declared mesh M hands is empty", MeshChecks.Findings(report)[1]);
        Assert.Contains("2 clearance problems", Assert.Throws<Failure>(() => MeshChecks.Require(report)).Message);
    }

    [Given("a scene with a raised floor and a figure outside the standard audit")]
    public void Raised()
    {
        stage = Studio(1) with { Crossings = null };
        sole = MeshChecks.Audit(stage).O("F").O("worst").A("sole")[0].Num();
        stage = stage with { Visible = _ => ["F", "P"], Ground = (_, _, _) => [sole + .002] };
    }

    [When("the production gates check visible figures")]
    public void Gates() => report = MeshChecks.Sweep(stage);

    [Then("shoes are measured relative to the specified floor")]
    public void Shoes()
    {
        Assert.Equal("function", report.S("floor"));
        Assert.Equal(-.002, report.O("figures").O("F").O("worst").A("sole")[0].Num(), 10);
        Assert.Empty(MeshChecks.Findings(report));
        Assert.Contains("below the floor", MeshChecks.Headline(report));
        var above = stage with { Ground = (_, _, _) => [sole + .0021] };
        Assert.Contains("shoes and floor", Assert.Single(MeshChecks.Findings(MeshChecks.Sweep(above))));
    }

    [Then("the unchecked figure needs an explanation or a substitute test that runs")]
    public void Covered()
    {
        Assert.Contains("P is on screen", Assert.Single(Clearance.Unexplained(report, [], _ => false)));
        var reasons = Data.Object(new { P = "see test_pipe" });
        Assert.Contains("test_pipe", Assert.Single(Clearance.Unexplained(report, reasons, _ => false)));
        Assert.Empty(Clearance.Unexplained(report, reasons, name => name == "test_pipe"));
        reasons["P"] = "a hologram without feet";
        Assert.Empty(Clearance.Unexplained(report, reasons, _ => false));
    }

    [Given("the right hand grips the rim of a drawn cup between two people")]
    public void Cup()
    {
        film = new ClearanceFilm();
        play = film.Hold();
    }

    static ContactPair[] PairsAt(Play film, int frame)
    {
        var people = film.Cut[frame].A("visible").Strings().ToDictionary(k => k, k => film.Person(k, frame));
        return film.Crew.Crossings(film, frame, people).ToArray();
    }

    [When("automatic contact pairs are examined")]
    public void Pairs() => seen = PairsAt(play!, 60);

    [Then("the hand can be checked against both heads and the cup")]
    public void AgainstHeads()
    {
        var names = seen.Where(pair => pair.First == "M.R").Select(pair => pair.Second).Order(StringComparer.Ordinal);
        Assert.Equal(new[] { "C's head", "M's head", "cup" }, names);
        Assert.DoesNotContain(PairsAt(play!, 61), pair => pair.Second == "cup");
    }

    [Then("the cup can be checked against the holder's head and clothes")]
    public void AgainstHolder()
    {
        Assert.Equal(new[] { "M's head", "M's clothes" }, seen.Where(p => p.First == "cup").Select(p => p.Second));
        Assert.All(seen, p => Assert.True((MeshChecks.Penetration(p.Left, p.Right)?.Depth ?? 0) <= p.Allow));
    }

    [Then("deliberate penetration of the cup or face is detectable")]
    public void Through()
    {
        using var rounded = film!.Hold(rounded: true);
        var cup = Assert.Single(PairsAt(rounded, 60), p => p.Second == "cup");
        Assert.True(MeshChecks.Penetration(cup.Left, cup.Right)!.Depth > .01);
        var raw = Clearance.Contacts(rounded, 61).Select(Data.Obj);
        Assert.True(Assert.Single(raw, row => row.S("pair") == "M.R / cup").N("mm") > 10);
        using var head = film.Hold(inside: play!.Pose("M", 60).H);
        var face = Assert.Single(PairsAt(head, 60), p => p.Second == "M's head");
        Assert.True(MeshChecks.Penetration(face.Left, face.Right)!.Depth > .01);
    }

    [When("the cup has no registered drawing")]
    public void Missing()
    {
        play!.Dispose();
        play = film!.Hold(missing: true);
    }

    [Then("the gap in hand coverage names the cup")]
    public void Named()
    {
        var (_, warnings) = Clearance.Survey(play!, [60]);
        Assert.Contains("nothing checks hands against cup", Assert.Single(warnings));
    }

    [Given("twelve visible processors and a quota of 800000 per 100000")]
    public void Quota() => capacity = Capacity.Bound(12, [Capacity.Quota("800000 100000")]);

    [When("the operator selects quota sizing")]
    public void Size() => budget = capacity.Workers("quota");

    [Then("the budget is eight and an ordinary sweep uses at most four workers")]
    public void Available()
    {
        Assert.Equal(8, capacity.Budget);
        Assert.Equal(4, budget);
    }

    [Then("a tighter ceiling or fewer chunks can lower the count")]
    public void Smaller()
    {
        Assert.Equal(2, Capacity.Bound(12, [8], 4).Workers("quota"));
        Assert.Equal(1, MeshChecks.Sweep(ClearanceScenes.Pairs(7, (_, _) => []), workers: budget).I("workers"));
    }

    [Then("serial and forked sweeps agree on findings in frame order")]
    public void Ordered()
    {
        stage = Studio(20, [5, 6, 13]);
        var one = MeshChecks.Sweep(stage);
        var two = MeshChecks.Sweep(stage, workers: 2);
        Assert.Equal(2, two.I("workers"));
        foreach (string key in new[] { "figures", "visible", "declared", "problems" })
            Assert.True(JsonNode.DeepEquals(one[key], two[key]), key);
        Assert.Equal(MeshChecks.Findings(one), MeshChecks.Findings(two));
    }

    public void Dispose()
    {
        play?.Dispose();
        film?.Dispose();
    }
}
