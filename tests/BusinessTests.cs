using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class BusinessTests
{
    [Theory]
    [InlineData("""["take","M","hand",9,{"to":"cup"}]""", "take.*name the hand")]
    [InlineData("""["take","M","hand",9,{"side":"R","to":"cup","grip":"odd"}]""", "take.*choose a grip from brace")]
    [InlineData("""["take","M","hand",9,{"side":"R"}]""", "take.*say what the hand goes")]
    [InlineData("""["take","M","hand",9,{"side":"R","to":"cup","pivot":1.1}]""", "take.*pivot runs")]
    [InlineData("""["take","M","hand",9,{"side":"R","to":"cup","shape":"swan"}]""", "take.*choose shape from")]
    [InlineData("""["take","M","hand",9,{"side":"R","to":"cup","rise":0.1}]""", "take.*whole frames for rise")]
    [InlineData("""["take","M","hand",9,{"side":"R","to":"cup","lean":0}]""", "take.*lean is true")]
    [InlineData("""["take","M","hand",9,{"side":"R","to":"M.ear","offset":[0,0,0]}]""", "take.*offset moves a grip")]
    [InlineData("""["take","M","hand",9,{"side":"L","to":"cup","pose":"show"}]""", "take.*pose is free")]
    [InlineData("""["take","M","hand",9,{"side":"L","to":"cup","tilt":0}]""", "take.*unknown fields tilt")]
    [InlineData("""["push","M","move",30,{"to":[0,1,0]}]""", "push.*move one of the scene's props")]
    [InlineData("""["push","cup","move",30]""", "push.*say where it goes")]
    [InlineData("""["push","cup","move",30,{"to":"M.R","with":"M.R"}]""", "push.*say where it goes")]
    [InlineData("""["push","cup","move",30,{"to":[0,1,0],"curve":"fast"}]""", "push.*choose a curve")]
    [InlineData("""["push","cup","move",30,{"to":[0,1,0],"by":"foot"}]""", "push.*by names")]
    public void BadCuesNameTheSettingToFix(string cue, string message)
    {
        var source = BusinessFilm.Cup();
        source.A("actions").Add(JsonNode.Parse(cue));
        Assert.Matches(message, Assert.Throws<Failure>(() => BusinessFilm.Plan(source)).Message);
    }

    [Theory]
    [InlineData("""{"cup":{"solid":{"box":[1,1,1]}}}""", "cup.*say where it starts")]
    [InlineData("""{"box":{"at":"M.front"}}""", "box.*give it a solid")]
    [InlineData("""{"box":{"at":[0,1,0],"solid":{"box":[1,1,0]}}}""", "box.*give a box")]
    [InlineData("""{"box":{"at":"M.R","grip":"tap"}}""", "box.*hold it with")]
    [InlineData("""{"cup":{"at":[0,1,0],"grip":"pistol"}}""", "cup.*held prop starts in a hand")]
    [InlineData("""{"cup":{"at":[0,1,0],"turn":[1,2]}}""", "cup.*heading in degrees")]
    [InlineData("""{"M":{"at":[0,1,0]}}""", "props.*a name of its own")]
    public void BadPropsExplainWhatTheyNeed(string props, string message)
    {
        var source = BusinessFilm.Scene(props);
        Assert.Matches(message, Assert.Throws<Failure>(() => BusinessFilm.Plan(source)).Message);
    }

    [Fact]
    public void AttachedPropsFollowTheirHolderOutOfShotAndReappearAfterRelease()
    {
        var source = BusinessFilm.Scene("""
            {"gun":{"at":"M.R","grip":"pistol"},"dot":{"at":"gun","solid":{"box":[0.1,0.1,0.1]}},
             "cup":{"at":[0,0.75,-0.1],"solid":{"cylinder":[0.04,0.1]}},
             "clock":{"at":[0,0.9,0],"set":"elsewhere"}}
            """, true);
        source.A("actions").Add(JsonNode.Parse("""["give","gun","move",60,{"to":[0,0.8,0],"over":10}]"""));
        source["shots"] = JsonNode.Parse("""
            [{"id":"her","at":0,"camera":"one","visible":["C"]},
             {"id":"him","at":30,"camera":"one","visible":["M"]},
             {"id":"again","at":70,"camera":"one","visible":["C"]}]
            """);
        var crew = BusinessFilm.Play(source).Crew;
        Assert.Equal(new[] { "cup" }, crew.Places(10).Keys);
        Assert.Equal(new[] { "gun", "dot", "cup" }, crew.Places(40).Keys);
        Assert.Equal(new[] { "gun", "dot", "cup" }, crew.Places(90).Keys);
        Assert.Equal(new[] { "gun" }, crew.Places(10, new HashSet<string> { "gun" }).Keys);
        Assert.Equal("M", crew.Owner("dot", 40));
        Assert.Null(crew.Owner("dot", 90));
    }

    [Fact]
    public void CuttingAwayDuringATemporaryHandCueBringsBackThePreviousGripUntilLetGo()
    {
        var scene = BusinessFilm.Cup();
        scene["shots"] = JsonNode.Parse("""
            [{"id":"hold","at":0,"camera":"one","visible":["M"]},
             {"id":"away","at":50,"camera":"one","visible":["C"]},
             {"id":"back","at":80,"camera":"one","visible":["M"]}]
            """);
        var actions = scene.A("actions");
        actions.Add(new JsonArray("take","M","hand",20,Data.Object(new { side="R",to="cup",grip="rim" })));
        var steady = BusinessFilm.Play(scene);
        actions.Add(new JsonArray("pause","M","hand",40,Data.Object(new { side="R",to="lap",rise=6,until=60,fall=6 })));
        var returning = BusinessFilm.Play(scene);
        actions.Add(new JsonArray("free","M","hand",100,Data.Object(new { side="R",to="hang",rise=8 })));
        var released = BusinessFilm.Play(scene);
        Assert.Equal(new[] { "take","pause","take","free" },released.Crew.Steps[("M","R")].Select(s=>s.Key));
        Assert.True((steady.Wrist(43)-returning.Wrist(43)).Length>.1);
        Assert.True((returning.Wrist(130)-released.Wrist(130)).Length>.1);
        Assert.True((steady.Wrist(81)-released.Wrist(81)).Length<.001);
        Assert.True((steady.Wrist(130)-returning.Wrist(130)).Length<.001);
    }

    [Fact]
    public void MissingPaintAndUnknownPropNamesAreReportedSeparately()
    {
        var scene = BusinessFilm.Cup();
        scene.A("actions").Add(JsonNode.Parse("""["take","M","hand",20,{"side":"R","to":"cup","grip":"rim"}]"""));
        var crew = BusinessFilm.Play(scene).Crew;
        Assert.StartsWith("nothing checks hands against cup", Assert.Single(crew.Unchecked(new HashSet<string>())));
        Assert.Empty(crew.Unchecked(new HashSet<string> { "cup" }));
        Assert.Contains("ghost", Assert.Throws<Failure>(() => crew.Unchecked(new HashSet<string> { "ghost" })).Message);
        Assert.Contains("cup.lip", Assert.Throws<Failure>(() => crew.Spot("cup.lip", 10)).Message);
        Assert.Contains("part of M", Assert.Throws<Failure>(() => crew.Spot("M.knee", 10)).Message);
    }

    [Fact]
    public void ALoopInPropDependenciesNamesTheFrameAndClearsTheBusyState()
    {
        var source = BusinessFilm.Scene("""{"first":{"at":"second"},"second":{"at":"first"},"free":{"at":[0,1,0]}}""");
        var crew = BusinessFilm.Play(source).Crew;
        Assert.Contains("frame 23", Assert.Throws<Failure>(() => crew.Prop("first", 23)).Message);
        Assert.Contains("frame 23", Assert.Throws<Failure>(() => crew.Owner("second", 23)).Message);
        Assert.Equal(Vec.UnitY, crew.Prop("free", 23).At);
        crew.Props.O("second")["at"] = "free";
        Assert.Equal(Vec.UnitY, crew.Prop("first", 23).At);
    }

    [Fact]
    public void ASpotCanLeadAnArcAndArriveAtAGivenMark()
    {
        var source = BusinessFilm.Scene("""{"book":{"at":[0,0,0],"spots":{"edge":[0.15,0,0]}}}""");
        source["marks"] = JsonNode.Parse("""{"shelf":[1,1,0]}""");
        source.A("actions").Add(JsonNode.Parse("""
            ["fly","book","move",60,{"to":"shelf","turn":90,"by":"edge","over":20,"curve":"linear","arc":0.2}]
            """));
        var crew = BusinessFilm.Play(source).Crew;
        Assert.Equal(Vec.Zero, crew.Prop("book", 40).At);
        Assert.Equal(.7, crew.Prop("book", 50).At.Y, 12);
        Assert.True((crew.Spot("book.edge", 60).At - new Vec(1, 1, 0)).Length < 1e-12);
        Assert.True((crew.Prop("book", 60).Turn * Vec.UnitZ - Vec.UnitX).Length < 1e-12);
    }

    [Fact]
    public void AFilmWithoutStagingLeavesThePoseUntouched()
    {
        var source = BusinessFilm.Scene("{}");
        source.O("actors")["M"] = JsonNode.Parse("""{"rest":{"y":0.94}}""");
        var film = BusinessFilm.Play(source);
        Assert.False(film.Crew.Used());
        Assert.Empty(film.Crew.Places(10));
        Assert.Empty(film.Crew.Check());
        var pose = Perform.Pose(film.Animation.Row("M", 40), 40);
        var before = pose.P;
        Assert.Same(pose, film.Crew.Finish("M", pose, 40));
        Assert.Same(before, pose.P);
    }
}
