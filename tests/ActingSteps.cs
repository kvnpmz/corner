using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature = "Direct a performance from a scene and selected episode hooks")]
public sealed partial class ActingSteps : ActingExample
{
    Crew crew = null!;
    Animation before = null!;

    void Stage(object actors)
    {
        Scene["actors"] = Data.Object(actors);
        Shots[0]!["visible"] = Data.Array(Actors.Keys());
    }

    void Standing() => Stage(new { M = new { stand = new int[3] } });

    void Seated()
    {
        Stage(new { M = new { sit = new double[] { 0, -.75, 0 } }, C = new { sit = new double[] { 0, .75, 180 } } });
        Scene["surfaces"] = Data.Object(new { table = new double[] { 0, 0, 1.4, .9, .75 } });
        Scene["props"] = JsonNode.Parse("""{"cup":{"at":[0,0.75,-0.1],"solid":{"cylinder":[0.04,0.1]},"spots":{"rim":[0,0.1,0]}}}""");
    }

    void PerformScene()
    {
        Play();
        crew = Performance.Playback(Plan, Anim);
    }

    static double[] Column(Animation track, string name, string actor = "M") =>
        track.Actors[actor].Select(row => row[track.Slots[name]]).ToArray();

    static double Span(double[] values) => values.Max() - values.Min();

    double Miss(string actor, int frame, Vec point)
    {
        var p = crew.Pose(actor, frame);
        var way = point - p.H - p.R["head"] * Acting.Eyes;
        var ray = p.R["head"] * Acting.Direction(p.Gaze, p.Look);
        return Model.Deg(Math.Acos(Math.Clamp(ray.Dot(way) / way.Length, -1, 1)));
    }

    Vec Eyes(string actor, int frame)
    {
        var p = crew.Pose(actor, frame);
        return p.H + p.R["head"] * Acting.Eyes;
    }

    [Given("a scene uses only actor rest values and a nod")]
    public void Plain()
    {
        Actors["M"] = Data.Object(new { rest = new { y = .94 } });
        Cue("yes", "M", "nod", 40);
    }

    [When("the performance is resolved and posed")]
    public void Pose() => PerformScene();

    [Then("the nod adds the expected pitch and the other channels retain their base values")]
    public void Pitch()
    {
        Assert.Equal(6, Value(40,"pitch"));
        Assert.Equal(0, Value(35,"pitch"));
        Assert.Equal(0, Value(48,"pitch"));
        Assert.True(Value(38,"pitch") > 0);
        foreach (var name in Anim.Columns.Except(["pitch"]))
            Assert.All(Column(Anim,name), x => Assert.Equal(name == "y" ? .94 : 0, x));
    }

    [Then(@"^the pose matches the character's original joints$")]
    public void Joints()
    {
        var expected = Perform.Pose(Anim.Row("M",40),40);
        var got = crew.Pose("M",40);
        Assert.NotEmpty(expected.P);
        Assert.Equal(expected.P, got.P);
        Assert.Equal(expected.R, got.R);
    }

    [Then("no staging or named moments are needed in its saved edit")]
    public void Optional()
    {
        Assert.False(Plan.Board.ContainsKey("stage"));
        Assert.False(Plan.Board.ContainsKey("moments"));
        Assert.Equal(new[] { "actor", "action", "start", "peak", "end", "controls" }, Plan.Beats.O("yes").Keys());
    }

    [Given("a seated actor reaches for a dish and a standing actor walks in and takes a phone")]
    public void Dining()
    {
        Scene = Scene.Merge(Vectors("guide"));
        Scene["end"] = 240;
        Shots[0]!["visible"] = Data.Array(Actors.Keys());
        Events.Add(Data.Object(new { id = "offer", speaker = "C", start = 30, end = 90 }));
    }

    [When(@"^the directing guide's example is played in a short scene$")]
    public void Example() => PerformScene();

    [Then("the planned hand and foot targets pass the reach check")]
    public void Reach()
    {
        Assert.NotEmpty(crew.Steps);
        Assert.Equal("G", crew.Owner("phone", 210));
        Assert.NotEmpty(crew.Ground.Feet("G", 100));
        Assert.Empty(crew.Check());
    }

    [Then("resolved boards and beats with stage data and named moments can round trip through JSON")]
    public void Reload()
    {
        var board = JsonNode.Parse(Directed.Encode(Plan.Board)).Obj();
        var beats = JsonNode.Parse(Directed.Encode(Plan.Beats)).Obj();
        Assert.True(JsonNode.DeepEquals(Plan.Board, board));
        Assert.True(JsonNode.DeepEquals(Plan.Beats, beats));
        Assert.Equal(160, board.O("moments").I("rings"));
        Assert.Equal(2, board.O("stage").O("props").Count);
        Assert.Equal(170, beats.O("grab").I("peak"));
        Timeline.Anchors(Plan with { Board = board, Beats = beats });
    }

    [Given("a seated conversation, a cup with a named rim and a nod")]
    public void Talk()
    {
        Seated();
        Cue("yes","M","nod",60,new { strength = 2 });
    }

    [When("an actor looks at the other actor and the other looks at the rim")]
    public void Look()
    {
        Cue("see","M","look",20,new { to = "C" });
        Cue("cup","C","look",40,new { to = "cup.rim" });
        Cue("back","C","look",90,new { to = "M" });
        PerformScene();
    }

    [Then("the gaze follows the target through the nod")]
    public void Follow()
    {
        for (int f = 22; f < 150; f += 8) Assert.InRange(Miss("M", f, Eyes("C",f)), 0, .6);
        for (int f = 60; f < 84; f += 6) Assert.InRange(Miss("C", f, new(0, .85, -.1)), 0, .6);
        for (int f = 94; f < 150; f += 8) Assert.InRange(Miss("C", f, Eyes("M",f)), 0, .6);
    }

    [Then("a normal turn leads with the eyes while the head catches up")]
    public void Lead()
    {
        Scene.Remove("props");
        Scene.Remove("surfaces");
        Standing();
        Cues.Clear();
        Cue("see","M","look",40,new { to = new double[] {3,1.6,3} });
        Play();
        Assert.True(Value(40,"gazeX") > 15 && Value(40,"yaw") < 5);
        Assert.True(Value(70,"gazeX") < 20 && Value(70,"yaw") > 25);
    }

    [Then("the filmmaker can choose eyes alone, a faster or slower turn or a custom manner")]
    public void Manner()
    {
        Scene["manners"] = Data.Object(new { stare = new { eyes = 2, share = 1, free = 0 } });
        var normal = Column(Anim, "yaw");
        double[] Turn(string style)
        {
            Cues[0].Arr()[4]!["manner"] = style;
            return Column(Play(),"yaw");
        }
        Assert.All(Turn("eyes"), x => Assert.Equal(0,x));
        Assert.True(Turn("snap")[50] > normal[50]);
        Assert.True(Turn("slow")[50] < normal[50]);
        Assert.True(Turn("stare")[90] > normal[90]);
    }

    [Given("an actor already looks sideways")]
    public void Aside()
    {
        Standing();
        Cue("aside","M","look",20,new { to = new double[] {3,1.6,3}, manner = "sidelong" });
    }

    [When("a second look lasts until frame 100")]
    public void Door()
    {
        Cue("door","M","look",70,new { to = new double[] {-3,1.6,3}, until = 100 });
        Play();
    }

    [Then("the earlier direction and manner can resume after the return")]
    public void Resume()
    {
        foreach (string name in new[] { "yaw", "by", "gazeX" })
            Assert.InRange(Math.Abs(Value(149,name) - Value(60,name)),0,.01);
        Assert.True(Value(60,"gazeX") * Value(95,"gazeX") < 0);
    }

    sealed class Restless : IFilmHooks
    {
        public JsonNode Base(string actor, int frame, double[] speech) =>
            Data.Object(new { yaw = 7.3 * Math.Sin(frame/9d), gazeX = 3.1 * Math.Cos(frame/7d) });
        public double[] Camera(int frame, JsonObject shot) => throw new InvalidOperationException();
        public (Vec, Mat) Prop(string name, int frame) => throw new InvalidOperationException();
    }

    [Then("outside the influence of all looks the actor keeps the original motion")]
    public void Unchanged()
    {
        Cues.Clear();
        var plain = Play(hooks: new Restless());
        Cue("see","M","look",60,new { to = new double[] {3,1.6,3}, until = 90 });
        Play(hooks: new Restless());
        for (int i = 0; i < Plan.Frames; i++)
            if (i < 56 || i >= 120) Assert.Equal(plain.Actors["M"][i], Anim.Actors["M"][i]);
        Assert.NotEqual(plain.Actors["M"][112][Anim.Slots["yaw"]], Value(112,"yaw"));
    }

    [Then("a requested angular miss or shortened turn can deliberately leave the gaze off target")]
    public void Cheat()
    {
        var point = new Vec(2, 1.55, 2);
        Cues.Clear();
        Cue("see", "M", "look", 10, new { to = point, miss = new[] {12, 0}, until = 80 });
        PerformScene();
        Assert.InRange(Miss("M", 60, point),11.4,12.6);
        Assert.InRange(Math.Abs(Value(130,"gazeX")) + Math.Abs(Value(130,"yaw")),0,1e-6);
        Cues.Clear();
        Cue("see", "M", "look", 10, new { to = point, cheat = 20 });
        PerformScene();
        Assert.InRange(Miss("M",60,point),19.4,20.6);
    }

    [Given("two actors with independent moods and a look at a fixed point")]
    public void Independent()
    {
        Seated();
        Cue("see","M","look",40,new { to = new[] {1,1,0} });
        Cue("warm","M","feel",30,new { mood = "warm" });
        Cue("cold","C","feel",30,new { mood = "cold" });
        before = Play();
    }

    [When("only the look moves six frames later")]
    public void Later()
    {
        Cues[0].Arr()[3] = 46;
        Play();
    }

    [Then(@"^the actor's turn shifts by six frames in the comparison interval$")]
    public void Delay()
    {
        Assert.True(Span(Column(before,"yaw")[30..100]) > 1);
        for (int f = 30; f < 100; f++) Assert.Equal(before.Actors["M"][f][Anim.Slots["yaw"]],Value(f+6,"yaw"),9);
    }

    [Then(@"^that actor's smile and the other actor's performance are unchanged$")]
    public void Isolated()
    {
        Assert.Equal(Column(before, "smile"),Column(Anim,"smile"));
        Assert.Equal(before.Actors["C"].SelectMany(row => row), Anim.Actors["C"].SelectMany(row => row));
    }
}
