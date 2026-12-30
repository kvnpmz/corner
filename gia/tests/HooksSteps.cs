using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
public sealed class HooksSteps : IDisposable
{
    static string Root => Environment.GetEnvironmentVariable("GIA_ROOT")
        ?? throw new InvalidOperationException("Run tests through gia.");
    readonly string folder = Directory.CreateDirectory(Path.Combine(Root, ".build", "tmp", Path.GetRandomFileName())).FullName;
    readonly List<FilmLua> states = [];
    JsonNode? first, second, repeat;
    ScenePlan? plan;
    FilmHooks? film;
    Exception? error;
    double[]? camera;
    (Vec At, Mat Turn) prop;
    readonly double[] speech = [.3, .2, .1, .4];

    FilmLua State(string film, string house, int seed = 0)
    {
        var state = new FilmLua(film, house, seed);
        states.Add(state);
        return state;
    }

    void FileAt(string name, string text) => Files.Write(Path.Combine(folder, name), text);

    [Given("two films with different local helpers and the same house module")]
    public void TwoFilms()
    {
        FileAt("house/scale.lua", "return function(x) return x * 3 end");
        FileAt("first/value.lua", "return 4");
        FileAt("second/value.lua", "return 9");
        foreach (var name in new[] { "first", "second" })
            FileAt(name + "/scene.lua", """
                local scale, value = require("scale"), require("value")
                return { draw = function() return {scale(value), math.random()} end }
                """);
    }

    [When("their directors call both helpers with the same seed")]
    public void BothHelpers()
    {
        var house = Path.Combine(folder, "house");
        var a = State(Path.Combine(folder, "first"), house, 34);
        var b = State(Path.Combine(folder, "second"), house, 34);
        first = a.Call("scene", "draw");
        repeat = a.Call("scene", "draw");
        second = b.Call("scene", "draw");
    }

    [Then("each film reads its own value and the shared scale")]
    public void PrivateHelpers()
    {
        Assert.Equal(12, first![0].Int());
        Assert.Equal(27, second![0].Int());
    }

    [Then("the second film starts with an independent copy of the random stream")]
    public void IndependentSeeds()
    {
        Assert.Equal(.004028243493043537, first![1].Num());
        Assert.Equal(first[1].Num(), second![1].Num());
        Assert.NotEqual(first[1].Num(), repeat![1].Num());
    }

    [Given("a scene with a valid local module")]
    public void Local()
    {
        FileAt("film/helper.lua", "return {frame=11}");
        FileAt("outside.lua", "return 9000");
        File.WriteAllBytes(Path.Combine(folder, "film", "compiled.lua"), [27, 76, 117, 97, 84]);
    }

    [When("the scene asks for {string}")]
    public void Request(string capability)
    {
        string source = capability switch
        {
            "the clock" => "os.clock()",
            "the file system" => "io.type(nil)",
            "a parent module" => "require('../outside')",
            "compiled code" => "require('compiled')",
            "native libraries" => "package.loadlib('bad', 'init')",
            "the debugger" => "debug.getregistry()",
            "an unseeded draw" => "math.randomseed()",
            _ => throw new ArgumentException(capability)
        };
        FileAt("film/scene.lua", "return " + source);
        var state = State(Path.Combine(folder, "film"), Path.Combine(Root, "house"));
        error = Record.Exception(() => state.Read("scene"));
        first = state.Read("helper");
    }

    [Then("Lua rejects the request and the local module still runs")]
    public void Rejected()
    {
        Assert.IsType<InvalidDataException>(error);
        Assert.Equal(11, first!["frame"].Int());
    }

    [Given("a film with a measured line and a named turn")]
    public void TimedFilm()
    {
        FileAt("scene.lua", """
            return {
                base = function(actor, f, events, speech)
                    local first = events[1].words[1]
                    events[1].words[1] = 999
                    events[1].id = "renamed"
                    local jaw = speech[1]
                    speech[1] = 0
                    return {x = when("line.offer.end-4"), y = first, z = jaw, bx = when("word.offer.start")}
                end,
                camera = function(f, shot)
                    return vec(when("line.offer.end-4"), f, 5), vec(0), shot.zoom
                end
            }
            """);
        FileAt("set.lua", """
            return {
                camera = function() error("the scene lens takes precedence") end,
                prop = function(name, f) return vec(f,when("moment.turn"),2), ry(90) end
            }
            """);
        var setup = new SceneSetup(Data.Object(new { actors = new { G = new { } } }), new());
        var events = Data.Array(new[] { new { id = "offer", start = 9, end = 53, text = "Start here", words = new[] {.25, .55} } });
        plan = new ScenePlan(setup, events, Data.Object(new { frames = 1680, moments = new { turn = 36 } }), new(), new(), []);
        film = new FilmHooks(State(folder, Path.Combine(Root, "house")), plan);
    }

    [When("the camera and the actor ask for a frame relative to the line")]
    public void ReadLineTime()
    {
        first = film!.Base("G", 21, speech);
        camera = film.Camera(21, Data.Object(new { zoom = 41 }));
    }

    [When("the set places a prop at the turn")]
    public void PlaceProp() => prop = film!.Prop("phone", 21);

    [Then("the actor and lens agree on the frame")]
    public void SharedClock()
    {
        Assert.Equal(49, first!["x"].Int());
        Assert.Equal(16, first["bx"].Int());
        Assert.Equal(new double[] {49,21,5,0,0,0,41}, camera);
    }

    [Then("the prop has the authored position and rotation")]
    public void PropTransform()
    {
        Assert.Equal(new Vec(21, 36, 2), prop.At);
        Assert.InRange((prop.Turn * Vec.UnitZ - Vec.UnitX).Length, 0, 1e-12);
    }

    [When("the base hook changes its private copy of the words")]
    public void ChangeLine()
    {
        first = film!.Base("G", 21, speech);
        film.Base("G", 130, speech);
        repeat = film.Base("G", 21, speech);
    }

    [Then("a later call sees the original word times and speech")]
    public void FreshCopy()
    {
        Assert.True(JsonNode.DeepEquals(first, repeat));
        Assert.Equal(.25, repeat!["y"].Num());
        Assert.Equal(.3, repeat["z"].Num());
    }

    [Then("the host still holds the original line")]
    public void Original()
    {
        Assert.Equal("offer", plan!.Events[0]!["id"].Str());
        Assert.Equal(.25, plan.Events[0]!["words"]![0].Num());
        Assert.Equal(.3, speech[0]);
    }

    public void Dispose()
    {
        foreach (var state in states) state.Dispose();
        Directory.Delete(folder, true);
    }
}
