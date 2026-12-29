using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature = "Inspect a film and make the limits of review visible")]
public sealed class DirectTrialSteps : IDisposable
{
    private PositionsFilm? scene;
    private ClearanceFilm? cup;
    private Play? play;
    private JsonArray? positions, levels;
    private JsonObject? trial, later, source, original, grip, lean;

    public void Dispose()
    {
        play?.Dispose();
        scene?.Dispose();
        cup?.Dispose();
    }

    [Given("a loaded scene with a measured mix")]
    public void Load()
    {
        scene = new PositionsFilm();
        scene.Tone();
        var path = Files.Inside(scene.Context.Film,"checks.lua");
        var code = File.ReadAllText(path).Replace("return {landmarks=landmarks}","""
            return {landmarks=landmarks,
                sights={{"M","G",{0,1,2,3,4,5,6,7,8,9},20}},
                check=function() error("the cup floats") end,
                floor=function(k,f) return k == "M" and f == 3 and .45 or -2 end}
            """);
        Files.Write(path,code);
        play = new Play(scene.Context,scene.Play.Show);
    }

    [When("the filmmaker queries positions, trials a frame range and inspects levels")]
    public void Query()
    {
        var track = new SubtitleTrack([],scene!.Plan.Board.A("shots"));
        positions = Positions.Where(play!,"0");
        trial = DirectViews.Trial(play!,track,"0:10");
        later = DirectViews.Trial(play!,track,"12:20",false);
        levels = Positions.Levels(scene.Plan,null,scene.Audio);
    }

    [Then("positions include physical and screen coordinates and gaze")]
    public void Samples()
    {
        var gus = positions![0].Obj();
        Assert.Equal([-.3,1,0],gus["eyes"].Doubles());
        Assert.True(gus.A("px")[0].Int() < 360);
        Assert.Equal(0,gus.O("looks").N("M"));
        Assert.Equal(180,positions[1].Obj().O("looks").N("G"));
    }

    [Then("the trial groups eyeline and contact findings for the chosen range")]
    public void Range()
    {
        string[] problems = trial!.A("failed").Strings();
        Assert.Contains("the cup floats",problems[0]);
        Assert.Equal("faces: near: G's mouth in hook outside the picture on frames 4 to 5",problems[1]);
        Assert.Equal("eyelines: M looks past G on frames 0 to 9, worst 180.0 degrees at 0, limit 20",problems[2]);
        Assert.Contains(problems,line => line.Contains("clearance: frame 3 M shoes and floor"));
        Assert.Contains("10 eyeline samples",trial!.A("checked").Strings());
        Assert.Contains("0 pair checks across 10 frames",trial!.A("checked").Strings());
        Assert.Contains("the cup floats",Assert.Single(later!.A("failed").Strings()));
        Assert.Contains("0 pair checks across 8 frames",later!.A("checked").Strings());
        Assert.False(later!.B("current"));
    }

    [Then("levels compare speech to the other sound underneath it")]
    public void Leads()
    {
        var row = levels!.Single().Obj();
        Assert.Equal("hook",row.S("name"));
        Assert.Equal(20,row.N("leads"),1);
        Assert.Equal(-13.2,row.N("peak"),1);
    }

    [Given("a cue holding a prop")]
    public void Hold()
    {
        cup = new ClearanceFilm();
        play = cup.Hold(rounded:true);
        source = play.Show.Plan.Setup.Scene;
        original = source.DeepClone().Obj();
    }

    [When("the director tries two changes to that cue")]
    public void Try()
    {
        grip = Rehearsal.Variant(source!,"take={\"grip\":\"wrap\"}");
        lean = Rehearsal.Variant(source!,"take={\"lean\":false}");
    }

    [Then("each variation starts from the same unchanged direction")]
    public void Alternatives()
    {
        Assert.Equal("wrap",grip!.A("actions")[0].Obj().S("grip"));
        Assert.Equal("rim",lean!.A("actions")[0].Obj().S("grip"));
        Assert.False(lean!.A("actions")[0].Obj().B("lean"));
        Assert.True(JsonNode.DeepEquals(original,source));
    }

    [Then("the director can inspect mesh overlap on a selected frame even during a steady grip")]
    public void Steady()
    {
        var people = play!.Cut[61].A("visible").Strings().ToDictionary(k => k,k => play.Person(k,61));
        Assert.DoesNotContain(play.Crew.Crossings(play,61,people),row => row.Second == "cup");
        var reading = Rehearse.Contacts(play,61,0);
        Assert.Equal(61,reading.I("frame"));
        Assert.Equal(0,reading.I("version"));
        var overlap = Assert.Single(reading.A("pairs").Select(Data.Obj),row => row.S("pair") == "M.R / cup");
        Assert.True(overlap.N("mm") > 10);
        Assert.True(overlap.N("mm") > overlap.N("give"));
        Assert.Equal(3,overlap.A("at").Count);
    }

    [Then("a variation cannot rename the cue")]
    public void Protect() => Assert.Equal(2,Assert.Throws<Failure>(() => Rehearsal.Variant(source!,"take={\"id\":\"other\"}")).Code);
}
