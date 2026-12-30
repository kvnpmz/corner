using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

internal sealed record BusinessFilm(Crew Crew, Animation Animation)
{
    internal static string Root => Environment.GetEnvironmentVariable("GIA_ROOT")
        ?? throw new InvalidOperationException("Run tests through gia.");

    internal static JsonObject Scene(string props, bool seated = false)
    {
        var source = JsonNode.Parse("""
            {
              "version": 1, "end": 150, "actors": {"M": {"stand": [0,0,0]}},
              "cameras": {"one": [0,1.4,3,0,1,0,40]},
              "shots": [{"id": "all", "at": 0, "camera": "one", "visible": ["M"]}],
              "actions": []
            }
            """).Obj();
        source["props"] = JsonNode.Parse(props);
        if (seated)
        {
            source["actors"] = JsonNode.Parse("""{"M":{"sit":[0,-0.75,0]},"C":{"sit":[0,0.75,180]}}""");
            source.A("shots")[0].Obj().A("visible").Add("C");
            source["surfaces"] = JsonNode.Parse("""{"table":[0,0,1.4,0.9,0.75]}""");
        }
        return source;
    }

    internal static JsonObject Cup(double z = -.1)
    {
        var scene = Scene("""{"cup":{"at":[0,0.75,0],"solid":{"cylinder":[0.04,0.1]},"spots":{"rim":[0,0.1,0]}}}""", true);
        scene.O("props").O("cup").A("at")[2] = z;
        return scene;
    }

    internal static ScenePlan Plan(JsonObject scene) =>
        Directions.Resolve(scene, [], SceneSetup.ReadHouse(Path.Combine(Root, "house")), checkLength: false);

    internal static BusinessFilm Play(JsonObject scene, FilmLua? state = null)
    {
        var plan = Plan(scene);
        var hooks = state == null ? null : new FilmHooks(state, plan);
        var animation = Directions.Animate(plan, Animation.Silence(plan), hooks);
        var crew = new Crew(plan, animation.Actors, animation.Slots, hooks == null ? null : hooks.Prop, playback: true);
        hooks?.Attach(crew.Spot, crew.Prop);
        return new(crew, animation);
    }

    internal Vec Wrist(int f) => Crew.Pose("M", f).P["wrist.R"];
    internal Vec Tip(int f, params int[] fingers) => Hands.Grip(Crew.Pose("M", f), "R", fingers);
    internal double[] Column(string name) => Animation.Actors["M"].Select(row => row[Animation.Slots[name]]).ToArray();

    internal static void Range(IReadOnlyList<Vec> vectors, double limit)
    {
        Assert.NotEmpty(vectors);
        for (int axis = 0; axis < 3; axis++)
            Assert.True(vectors.Max(p => p[axis]) - vectors.Min(p => p[axis]) < limit);
    }
}

[Binding]
public sealed class BusinessSteps : IDisposable
{
    JsonObject source = null!;
    BusinessFilm film = null!, other = null!;
    string? folder;
    readonly List<FilmLua> states = [];

    [Given("a right hand takes a cup by the rim at frame {int} until frame {int}")]
    public void TakeCup(int peak, int release)
    {
        source = BusinessFilm.Cup();
        source.A("actions").Add(new JsonArray("take", "M", "hand", peak, Data.Object(new { side = "R", to = "cup", grip = "rim", until = release })));
    }

    [When("the cup moves into place on frame {int}")]
    public void MoveCup(int peak)
    {
        source.A("actions").Add(new JsonArray("push", "cup", "move", peak, Data.Object(new { to = new[] { .05, .75, .05 }, over = 30 })));
        film = BusinessFilm.Play(source);
    }

    [Then("the fingers keep their position relative to the rim during the hold")]
    public void SteadyFingers()
    {
        List<Vec> positions = [];
        for (int f = 30; f <= 100; f += 5)
        {
            var (at, turn) = film.Crew.Prop("cup", f);
            positions.Add((film.Tip(f, 3) - at) * turn);
        }
        BusinessFilm.Range(positions, .001);
        var point = positions[0];
        Assert.Equal(.1, point.Y, .001);
        Assert.Equal(.04, double.Hypot(point.X, point.Z), .001);
        Assert.Empty(film.Crew.Check());
    }

    [Then("the body can lean for a distant target")]
    public void Lean()
    {
        var far = BusinessFilm.Cup(.2);
        far.A("actions").Add(JsonNode.Parse("""["take","M","hand",40,{"side":"R","to":"cup","grip":"rim","until":90}]"""));
        other = BusinessFilm.Play(far);
        var lean = other.Column("bx");
        Assert.True(lean[60] > lean[0] + 5);
        Assert.Empty(other.Crew.Check(.001));
        far.A("actions")[0].Arr()[4].Obj()["lean"] = false;
        far.O("props").O("cup").A("at")[2] = .42;
        var still = BusinessFilm.Play(far);
        Assert.Equal(0, still.Column("bx").Max() - still.Column("bx").Min());
        Assert.Matches("take: M's right hand stops .* mm short of cup", Assert.Single(still.Crew.Check()));
    }

    [Then("after release the wrist and lean return toward rest")]
    public void Rest()
    {
        Assert.True((film.Wrist(140) - film.Wrist(0)).Length < .01);
        var lean = other.Column("bx");
        Assert.Equal(lean[0], lean[149], .01);
    }

    [Given("a phone starts in the actor's right pocket")]
    public void Pocket() => source = BusinessFilm.Scene("""{"phone":{"at":"M.pocket.R","solid":{"box":[0.07,0.14,0.01]}}}""");

    [When("the hand takes the phone and a move with that hand starts on the same frame")]
    public void TakePhone()
    {
        source["actions"] = JsonNode.Parse("""
            [["grab","M","hand",30,{"side":"R","to":"phone","grip":"card"}],
             ["mine","phone","move",30,{"with":"M.R"}],
             ["show","M","hand",70,{"side":"R","pose":"show"}]]
            """);
        film = BusinessFilm.Play(source);
    }

    [Then("the phone leaves the pocket and follows the wrist into a showing pose")]
    public void ShowPhone()
    {
        Assert.Equal(new[] { true, true, false, false }, new[] { 0, 29, 31, 80 }.Select(f => film.Crew.Stowed("phone", f)));
        Assert.True(film.Crew.Prop("phone", 80).At.Y > 1.2);
    }

    [Then("its position and orientation stay fixed relative to the grip")]
    public void PhoneGrip()
    {
        List<Vec> points = [], x = [], y = [], z = [];
        for (int f = 31; f < 150; f += 7)
        {
            var pose = film.Crew.Pose("M", f);
            var (at, turn) = film.Crew.Prop("phone", f);
            points.Add((pose.P["wrist.R"] - at) * turn);
            var orientation = turn.T * pose.R["wrist.R"];
            x.Add(orientation.Row(0));
            y.Add(orientation.Row(1));
            z.Add(orientation.Row(2));
        }
        foreach (var sample in new[] { points, x, y, z }) BusinessFilm.Range(sample, .002);
    }

    [Given("a box with a solid shape in front of the actor")]
    public void Box() => source = BusinessFilm.Scene("""{"box":{"at":"M.front","solid":{"box":[0.3,0.12,0.3]}}}""");

    [When("both hands take a tray grip and the actor walks")]
    public void Carry()
    {
        source["actions"] = JsonNode.Parse("""
            [["hold","M","hand",0,{"side":"both","to":"box","grip":"tray","rise":0}],
             ["go","M","walk",100,{"to":[0,1.2]}]]
            """);
        film = BusinessFilm.Play(source);
    }

    [Then("the hands support opposite sides and the box stays in front of the body")]
    public void Supports()
    {
        foreach (int f in new[] { 0, 60, 90, 120 })
        {
            var (at, turn) = film.Crew.Prop("box", f);
            var pose = film.Crew.Pose("M", f);
            Assert.Equal(.17, (pose.C.T * (at - pose.S)).Z - .15, 6);
            Vec left = (pose.P["wrist.L"] - at) * turn, right = (pose.P["wrist.R"] - at) * turn;
            Assert.True(left.X > .05);
            Assert.True(right.X < -.05);
            Assert.True(Math.Max(left.Y, right.Y) < .03);
        }
    }

    [Then("the completed poses pass the reach check")]
    public void Reach() => Assert.Empty(film.Crew.Check());

    [Given("the fingers pinch a named spot on a lid")]
    public void Lid()
    {
        source = BusinessFilm.Scene("""{"lid":{"at":[0,0.9,0.35],"solid":{"box":[0.3,0.01,0.2]},"spots":{"edge":[0,0,-0.1]}}}""");
        source.A("actions").Add(JsonNode.Parse("""["lift","M","hand",20,{"side":"R","to":"lid.edge","grip":"pinch","pivot":0}]"""));
    }

    [When("the lid turns through {int} degrees")]
    public void Open(int angle)
    {
        source.A("actions").Add(new JsonArray("open", "lid", "move", 70, Data.Object(new { turn = new[] { angle, 0, 0 }, over = 40 })));
        film = BusinessFilm.Play(source);
        var pivot = source.DeepClone().AsObject();
        pivot.A("actions")[0].Arr()[4].Obj()["pivot"] = 1;
        other = BusinessFilm.Play(pivot);
    }

    static double Angle(Crew crew)
    {
        Mat start = crew.Pose("M", 20).R["wrist.R"], end = crew.Pose("M", 90).R["wrist.R"];
        Mat delta = start.T * end;
        double trace = delta[0, 0] + delta[1, 1] + delta[2, 2];
        return Model.Deg(Math.Acos(Math.Clamp((trace - 1) / 2, -1, 1)));
    }

    [Then("the wrist can turn with it")]
    public void Turn() => Assert.True(Angle(film.Crew) > 45);

    [Then("choosing a full pivot lets the lid turn in the grip with little wrist rotation")]
    public void Pivot()
    {
        Assert.True(Angle(other.Crew) < 5);
        List<double> slip = [];
        for (int f = 20; f < 100; f += 8)
            slip.Add((other.Tip(f, 1, 2, 3) - other.Crew.Spot("lid.edge", f).At).Length);
        Assert.True(slip.Max() - slip.Min() < .004);
    }

    FilmLua NewState()
    {
        var lua = new FilmLua(folder!, Path.Combine(BusinessFilm.Root, "house"));
        states.Add(lua);
        return lua;
    }

    [Given("a hand holding a turning object with the base and object placed by Python")]
    public void Turning()
    {
        folder = Directory.CreateDirectory(Path.Combine(BusinessFilm.Root, ".build", "tmp", Path.GetRandomFileName())).FullName;
        Files.Write(Path.Combine(folder, "scene.lua"), """
            return {
                base = function(k, f, events, speech) return {y=.96, z=.001*f} end,
                prop = function(name, f) return vec(0,1.1,.4), ry(f) end
            }
            """);
        source = BusinessFilm.Scene("""{"box":"python"}""");
        source.O("actors")["M"] = new JsonObject();
        source.A("actions").Add(JsonNode.Parse("""["take","M","hand",0,{"side":"R","to":"box","grip":"under"}]"""));
        film = BusinessFilm.Play(source, NewState());
    }

    [When("the director offsets the grip in metres")]
    public void Offset()
    {
        var variant = source.DeepClone().AsObject();
        variant.A("actions")[0].Arr()[4].Obj()["offset"] = new JsonArray(.02, 0, -.04);
        other = BusinessFilm.Play(variant, NewState());
    }

    [Then("the wrist adjustment rotates with the object and preserves the palm orientation")]
    public void Rotated()
    {
        foreach (int f in new[] { 0, 60, 90 })
        {
            Assert.Equal(.001 * f, film.Column("z")[f], 12);
            var before = film.Crew.Arm("M", "R", f);
            var after = other.Crew.Arm("M", "R", f);
            Vec delta = Model.Ry(f) * new Vec(.02, 0, -.04);
            Assert.True((after.Wrist - before.Wrist - delta).Length < 1e-12);
            Assert.True((after.Palm - before.Palm).Length < 1e-12);
        }
        Assert.False(source.A("actions")[0].Arr()[4].Obj().ContainsKey("offset"));
    }

    public void Dispose()
    {
        foreach (var state in states) state.Dispose();
        if (folder != null) Directory.Delete(folder, true);
    }
}
