using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature = "Direct a performance from a scene and selected episode hooks")]
public sealed class GroundSteps
{
    static string Root => Environment.GetEnvironmentVariable("GIA_ROOT") ?? throw new InvalidOperationException("Run tests through gia.");
    static string House => Path.Combine(Root, "house");
    readonly JsonObject house = SceneSetup.ReadHouse(House);
    readonly List<(string Gait, Take Take)> routes = [];
    JsonObject scene = new();
    Take film = null!;
    Exception? error;
    int chosenFrame;

    sealed record Take(ScenePlan Plan, Animation Animation, Crew Crew)
    {
        public double At(int frame, string column) => Animation.Actors["M"][frame][Animation.Slots[column]];
        public Walk Walk => Assert.IsType<Walk>(Crew.Ground.Spans["M"][1].Go);
        public Pose Pose(int frame) => Crew.Pose("M", frame);
    }

    static JsonObject Scene(string start = """{"stand":[0,0,0]}""", string actions = "[]", int frames = 150) =>
        new()
        {
            ["version"] = 1, ["end"] = frames,
            ["actors"] = new JsonObject { ["M"] = JsonNode.Parse(start) },
            ["cameras"] = new JsonObject { ["one"] = new JsonArray(0, 1.4, 3, 0, 1, 0, 40) },
            ["shots"] = JsonNode.Parse("""[{"id":"all","at":0,"camera":"one","visible":["M"]}]"""),
            ["actions"] = JsonNode.Parse(actions)
        };

    Take Play(JsonObject data)
    {
        var plan = Directions.Resolve(data, [], house, checkLength: false);
        var animation = Directions.Animate(plan, Animation.Silence(plan));
        return new(plan, animation, new Crew(plan, animation.Actors, animation.Slots, playback: true));
    }

    static double Spread(Vec[] points) => Enumerable.Range(0, 3).Max(j => points.Max(v => v[j]) - points.Min(v => v[j]));

    [Given("a standing actor and a route to a destination with a final heading")]
    public void Waypoint() =>
        scene = Scene(actions: """[["go","M","walk",0,{"to":[1.2,1.6],"via":[[0,1]],"face":90}]]""", frames: 170);

    [When("the walk is timed to arrive on frame {int}")]
    public void Arrive(int frame)
    {
        chosenFrame = frame;
        foreach (string gait in house.O("gaits").Keys())
        {
            var copy = scene.DeepClone().AsObject();
            copy.A("actions")[0]![3] = frame;
            copy.A("actions")[0]![4]!["gait"] = gait;
            routes.Add((gait, Play(copy)));
        }
    }

    [Then("the actor reaches the destination on that frame for each built-in gait in the fixture")]
    public void Destination()
    {
        Assert.True(new[] { "walk", "stroll", "hurry", "creep" }.All(name => routes.Any(row => row.Gait == name)));
        foreach (var (_, take) in routes)
        {
            Assert.InRange(Math.Abs(take.At(chosenFrame, "x") - 1.2), 0, .02);
            Assert.InRange(Math.Abs(take.At(chosenFrame, "z") - 1.6), 0, .02);
            Assert.Equal(90, take.At(chosenFrame, "yaw"), 9);
            Assert.Equal(chosenFrame, take.Walk.Begin + take.Walk.Over);
            Assert.Empty(take.Crew.Check());
        }
    }

    [Then("the planted portions of the steps stay in place")]
    public void Planted()
    {
        foreach (var (gait, take) in routes)
        {
            int intervals = 0;
            Walk walk = take.Walk;
            foreach (var (s, side) in Bones.Sides)
            {
                var steps = walk.Prints[s];
                for (int j = 0; j < steps.Count; j++)
                {
                    double next = j + 1 < steps.Count ? steps[j + 1].Up : 1e4;
                    int first = Math.Max(0, (int)Math.Ceiling(walk.Begin + Math.Max(0, steps[j].Down)) + 5);
                    int end = Math.Min(take.Plan.Frames, (int)(walk.Begin + next) - 7);
                    if (end - first <= 1) continue;
                    var points = Enumerable.Range(first, end - first).Select(f => take.Pose(f).P["foot." + side]).ToArray();
                    Assert.True(Spread(points) < .002, $"{gait} {side} ankle slid from frame {first}");
                    intervals++;
                }
            }
            Assert.True(intervals > 0, $"No planted steps in {gait}");
        }
    }

    [Then("the walk track identifies successive left and right landings within one frame in the footfall example")]
    public void Footfalls()
    {
        var take = Play(Scene(actions: """[["go","M","walk",110,{"to":[0,2]}]]"""));
        double[] channel = Enumerable.Range(0, take.Plan.Frames).Select(i => take.At(i, "walk")).ToArray();
        var heard = Footsteps.Contacts(new Dictionary<string, double[]> { ["M"] = channel });
        var landed = take.Walk.Prints.SelectMany(pair => pair.Value.Skip(1).Select(p =>
            (At: Math.Round(take.Walk.Begin + p.Down), Side: pair.Key > 0 ? "L" : "R"))).OrderBy(p => p.At).ToArray();
        Assert.True(heard.Length >= 2);
        Assert.Equal(landed.Select(e => e.Side), heard.Select(e => e.Side));
        for (int i = 0; i < heard.Length; i++) Assert.InRange(Math.Abs(Math.Round(heard[i].Frame) - landed[i].At), 0, 1);
    }

    [Given("the walk needs more time than the frames before its arrival")]
    public void LongWalk() => scene = Scene(actions: """[["go","M","walk",20,{"to":[0,2]}]]""");

    [When("the actor first appears at frame zero")]
    public void FirstFrame() => film = Play(scene);

    [Then("part of the route has already been covered and the actor continues toward the destination")]
    public void Moving()
    {
        Assert.True(film.Walk.Begin < 0);
        Assert.True(1 < film.At(0, "z") && film.At(0, "z") < film.At(10, "z") && film.At(10, "z") < film.At(20, "z"));
        Assert.InRange(Math.Abs(film.At(20, "z") - 2), 0, .02);
    }

    [Then("overlapping a second walk for that actor is refused")]
    public void NoOverlap()
    {
        var bad = Scene(actions: """[["go","M","walk",90,{"to":[0,2]}],["on","M","walk",100,{"to":[2,2]}]]""");
        Assert.Matches("M.*let one walk finish", Assert.Throws<Failure>(() => Play(bad)).Message);
    }

    [Given("a standing actor walks to the door by frame {int}")]
    public void Door(int frame)
    {
        scene = Scene(actions: """[["go","M","walk",0,{"to":"door"}]]""");
        scene.A("actions")[0]![3] = frame;
        scene["marks"] = new JsonObject { ["door"] = new JsonArray(1, 0, 1) };
    }

    [When("a place cue seats that actor at frame {int}")]
    public void Sit(int frame)
    {
        scene.A("actions").Add(new JsonArray("seat", "M", "place", frame, new JsonObject { ["sit"] = new JsonArray(0, -.75, 0) }));
        film = Play(scene);
    }

    [Then("frame {int} still shows the actor at the door")]
    public void AtDoor(int frame)
    {
        Assert.InRange(Math.Abs(film.At(frame, "x") - 1), 0, .02);
        Assert.InRange(Math.Abs(film.At(frame, "z") - 1), 0, .02);
        Assert.Equal(0, film.At(frame, "seat"));
    }

    [Then("frame {int} uses the new seated position immediately")]
    public void Seated(int frame)
    {
        Assert.Equal(0, film.At(frame - 1, "seat"));
        Assert.Equal(1, film.At(frame, "seat"));
        Assert.Equal(0, film.At(frame, "x"));
        Assert.Equal(-.75, film.At(frame, "z"));
    }

    [Given("the scene has supplied an actor's starting pose")]
    public void StartPose() => scene = Scene("""{"stand":[0,0,0],"rest":{"by":2}}""");

    [When("^the episode supplies (no change|named offsets|a complete ordered row) on a frame$")]
    public void Custom(string choice)
    {
        var plan = Directions.Resolve(scene, [], house, checkLength: false);
        chosenFrame = choice switch { "no change" => 0, "named offsets" => 60, _ => 120 };
        var folder = Path.Combine(Root, ".build", "tmp", Path.GetRandomFileName());
        try
        {
            Files.Write(Path.Combine(folder, "scene.lua"), """
                return {
                    base = function(actor, f, events, speech)
                        if f < 50 then return nil end
                        if f < 100 then return {bx = 3} end
                        local row = {}
                        for i = 1, 34 do row[i] = i - 1 end
                        return row
                    end
                }
                """);
            using var state = new FilmLua(folder, House);
            var speech = Animation.Silence(plan);
            speech["M"][chosenFrame][0] = .36;
            var animation = Directions.Animate(plan, speech, new FilmHooks(state, plan));
            film = new(plan, animation, new Crew(plan, animation.Actors, animation.Slots));
        }
        finally
        {
            if (Directory.Exists(folder)) Directory.Delete(folder, true);
        }
    }

    [Then("^the base for that frame is (the placed pose|the placed pose plus those offsets|the supplied row before rest and speech)$")]
    public void Base(string expected)
    {
        double lean = expected switch { "the placed pose" => 1, "the placed pose plus those offsets" => 4, _ => Perform.Index["bx"] };
        Assert.Equal(lean, film.At(chosenFrame, "bx"));
        bool whole = expected == "the supplied row before rest and speech";
        Assert.Equal(whole ? Perform.Index["by"] + 2 : 2, film.At(chosenFrame, "by"));
        Assert.Equal(.36, film.At(chosenFrame, "jaw"));
    }

    [Given("an actor has neither a seated nor a standing start")]
    public void NoStart() => scene = Scene("{}");

    [When("the filmmaker asks to place the actor in a seat on frame {int}")]
    public void Unplaced(int frame)
    {
        scene.A("actions").Add(new JsonArray("chair", "M", "place", frame, new JsonObject { ["sit"] = new JsonArray(1, -.75, 0) }));
        error = Record.Exception(() => Play(scene));
    }

    [Then("the error names the cue and actor and asks for an initial sit or stand")]
    public void Diagnose()
    {
        Assert.Matches("chair.*M.*initial.*sit.*stand", Assert.IsType<Failure>(error).Message);
        var noSit = Scene("""{"seat":0.4}""");
        Assert.Matches("M.*seat.*sit", Assert.Throws<Failure>(() => Play(noSit)).Message);
        var noHeading = Scene(actions: """[["chair","M","place",50,{"sit":"door"}]]""");
        noHeading["marks"] = new JsonObject { ["door"] = new JsonArray(1, 0, 2) };
        Assert.Matches("chair.*heading", Assert.Throws<Failure>(() => Play(noHeading)).Message);
        var badStart = Scene("""{"stand":"door"}""");
        badStart["marks"] = noHeading.O("marks").DeepClone();
        Assert.Matches("M.*heading", Assert.Throws<Failure>(() => Play(badStart)).Message);
    }

    [When("the actor starts standing and the seat has a position and heading")]
    public void StartsStanding()
    {
        scene.O("actors").O("M")["stand"] = new JsonArray(0, 0, 0);
        film = Play(scene);
    }

    [Then("the actor occupies the seat from frame {int}")]
    public void Occupies(int frame)
    {
        Assert.Equal(0, film.At(frame - 1, "seat"));
        foreach (int f in new[] { frame, frame + 10 })
        {
            Assert.Equal(1, film.At(f, "x"));
            Assert.Equal(-.75, film.At(f, "z"));
            Assert.Equal(1, film.At(f, "seat"));
        }
    }

    [Given("a seated actor and a place cue to stand over {int} frames ending on a bell at frame {int}")]
    public void Bell(int over, int frame)
    {
        scene = Scene("""{"sit":[1,2,90]}""", """
            [["up","M","place","moment.bell",{"stand":true}],
             ["down","M","place",80,{"sit":true,"over":30}],
             ["again","M","place",110,{"stand":[1.38,2,90],"over":25}],
             ["go","M","walk",155,{"to":[2,2],"over":39}]]
            """, 170);
        scene["moments"] = new JsonObject { ["bell"] = frame };
        scene.A("actions")[0]![4]!["over"] = over;
    }

    [When("the action plays")]
    public void Action() => film = Play(scene);

    [Then("the actor starts forward at frame {int} and lifts with planted feet")]
    public void Rise(int start)
    {
        Assert.Equal(start, film.Plan.Beats.O("up").I("start"));
        Assert.True(film.At(19, "bx") > 20);
        Assert.Equal(.554, film.At(19, "y"), 9);
        foreach (string side in new[] { "L", "R" })
        {
            var feet = Enumerable.Range(20, 50).Select(f => film.Pose(f).P["foot." + side]).ToArray();
            Assert.True(Spread(feet) < .001);
        }
        Assert.NotNull(film.Pose(18).SeatKey);
        Assert.Null(film.Pose(41).SeatKey);
    }

    [Then("at frame {int} the actor is standing {int} centimetres forward facing the same direction")]
    public void Forward(int frame, int centimetres)
    {
        Assert.Equal(0, film.At(frame, "seat"));
        Assert.Equal(centimetres / 100.0, film.At(frame, "x") - film.At(0, "x"), 12);
        Assert.Equal(film.At(0, "z"), film.At(frame, "z"), 12);
        Assert.Equal(film.At(0, "hips"), film.At(frame, "hips"), 12);
    }

    [Then("the actor can sit back down, rise again and start a walk")]
    public void Return()
    {
        Assert.Equal(1, film.At(80, "x"), 12);
        Assert.Equal(1, film.At(80, "seat"));
        Assert.Equal(1.38, film.At(110, "x"), 12);
        Assert.Equal(2, film.At(160, "x"), 12);
        Assert.Empty(film.Crew.Check());
        foreach (var (f, count) in new[] { (0, 3), (40, 2), (80, 3) })
        {
            var shades = Studio.Shades(Studio.Under(film.Pose(f)));
            Assert.Equal(count, shades.Count);
            Assert.Equal(0, shades.At[0][1], 3);
        }
    }

    [Then("both feet are planted where a walk meets a seat change")]
    public void Meeting()
    {
        var take = Play(Scene(actions: """
            [["arrive","M","walk",70,{"to":[0,2],"over":50}],
             ["down","M","place",100,{"sit":true,"over":30}],
             ["up","M","place",140,{"stand":true,"over":30}],
             ["leave","M","walk",190,{"to":[0,4],"over":50}]]
            """, frames: 200));
        Assert.Empty(take.Crew.Check());
        foreach (var (_, side) in Bones.Sides)
            foreach (int join in new[] { 70, 140 })
            {
                var feet = Enumerable.Range(join - 1, 3).Select(f => take.Pose(f).P["foot." + side]).ToArray();
                Assert.True(Spread(feet[..2]) < .04 && Spread(feet[1..]) < .04);
                Assert.Equal(.092, feet[1].Y, 3);
            }
    }

    [Then("overlapping changes of place and a turn during the rise are refused")]
    public void Disallowed()
    {
        var overlap = Scene("""{"sit":[1,2,90]}""", """
            [["up","M","place","moment.bell",{"stand":true,"over":30}],["early","M","place",54,{"sit":true,"over":22}]]
            """);
        overlap["moments"] = new JsonObject { ["bell"] = 40 };
        Assert.Contains("finish", Assert.Throws<Failure>(() => Play(overlap)).Message);
        var turn = Scene("""{"sit":[1,2,90]}""", """[["wrong","M","place",40,{"stand":[0,1,180],"over":20}]]""");
        Assert.Contains("heading", Assert.Throws<Failure>(() => Play(turn)).Message);
    }
}
