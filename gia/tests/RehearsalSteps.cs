using Reqnroll;
using System.Text.Json.Nodes;

namespace Gia.Tests;

[Binding]
[Scope(Feature = "Inspect a film and make the limits of review visible")]
public sealed class RehearsalSteps : IDisposable
{
    private PositionsFilm? set;
    private AuditionFilm? film;
    private JsonArray rows = [];
    private string first = "", range = "";
    private Performance? draft;
    private string[] assumed = [];
    private (Dictionary<int,byte[]> Strip, JsonObject Row) sample;

    public void Dispose()
    {
        set?.Dispose();
        film?.Dispose();
    }

    [Given("a cup on the set and a phone in a pocket")]
    public void Items()
    {
        set = new PositionsFilm();
        var props = set.Play.Crew.Props;
        props["cup"] = Data.Object(new { at=new[] { 0,.75,-.1 } });
        props["phone"] = Data.Object(new { at="M.pocket.R" });
    }

    [When("the filmmaker requests positions without a filter")]
    public void All() => rows = Positions.Where(set!.Play,"0,12");

    [Then("the visible actors and cup are reported and the stowed phone is omitted")]
    public void Visible()
    {
        Assert.Equal(["G","M","cup","M","cup"],rows.Select(Data.Obj).Select(r => r.S("actor",string.Join(",",r.O("props").Keys()))));
        Assert.Equal(["M"],Positions.Where(set!.Play,"0",["M"]).Select(r => r.Obj().S("actor")));
    }

    [When("the filmmaker names only the cup")]
    public void Cup() => rows = Positions.Where(set!.Play,"0",["cup"]);

    [Then("the cup's world and screen coordinates are reported without actor rows")]
    public void Location()
    {
        var cup = Assert.Single(rows).Obj().O("props").O("cup");
        Assert.Equal([0,.75,-.1],cup["at"].Doubles());
        Assert.Equal(Eyes.Project(set!.Play.Show.Cameras[0],(0,.75,-.1)),cup.A("px").Select(Data.Int));
    }

    [When("the filmmaker names an actor and the phone")]
    public void Phone() => rows = Positions.Where(set!.Play,"0",["M","phone"]);

    [Then("both can be located even while the phone is stowed")]
    public void Both()
    {
        Assert.Equal(2,rows.Count);
        Assert.Equal("M",rows[0].Obj().S("actor"));
        var props = rows[1].Obj().O("props");
        Assert.Equal(["phone"],props.Keys());
        Assert.Equal(3,props.O("phone").A("at").Count);
    }

    [Given("an auditioned line without a pick")]
    public void Reading()
    {
        film = new AuditionFilm();
        film.Voices.O("lines").O("greeting").Remove("pick");
        film.Write();
        first = film.Audition().Bank.A("greeting")[0].Obj().O("event").S("path");
    }

    [When("the filmmaker rehearses a draft")]
    public void Show() => (draft,assumed) = Rehearsal.Draft(film!.Context);

    [Then("the projection uses the first read and reports the assumption without locking it")]
    public void Saved()
    {
        Assert.Equal(["greeting"],assumed);
        Assert.Equal(first,draft!.Plan.Events.Single().Obj().S("path"));
        Assert.False(File.Exists(Path.Combine(film!.Context.Out,"approved.json")));
    }

    [Then("a changed recording is refused")]
    public void Substitution()
    {
        File.AppendAllText(Voicebank.Recording(film!.Context,draft!.Plan.Events.Single().Obj()),"changed");
        Assert.Throws<Failure>(() => Rehearsal.Draft(film.Context));
    }

    [Given("a range inside one shot")]
    public void Span() => range = "2:30";

    [When("the director requests a motion rehearsal")]
    public void Motion() => sample = RehearsalTests.Sample(range);

    [Then("the strip includes both frames of the greatest adjacent brightness change outside captions")]
    public void Worst()
    {
        Assert.Equal([13,14],sample.Row.A("pair").Select(Data.Int));
        Assert.Contains(13,sample.Strip.Keys);
        Assert.Contains(14,sample.Strip.Keys);
        Assert.Equal(0,RehearsalTests.Sample("2:10").Row.N("change"));
    }

    [Then("at most eight frames are shown")]
    public void Limit() => Assert.InRange(sample.Strip.Count,2,8);

    [Then("a range crossing a cut is refused")]
    public void Crossing() => Assert.Throws<Failure>(() => RehearsalTests.Sample("0:8"));
}
