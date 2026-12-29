using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

public class ActingExample
{
    protected readonly JsonObject House = SceneSetup.ReadHouse(Path.Combine(Program.Home, "house"));
    protected JsonObject Scene = JsonNode.Parse("""
    {"version":1,"end":180,"actors":{"M":{},"G":{}},"cameras":{"main":[0,1.4,3,0,1,0,40]},
     "shots":[{"id":"open","at":0,"camera":"main","visible":["M","G"]}],"actions":[]}
    """)!.AsObject();
    protected JsonArray Events = [];
    protected JsonObject Actors => Scene.O("actors");
    protected JsonArray Shots => Scene.A("shots");
    protected JsonArray Cues => Scene.A("actions");
    protected JsonObject Cameras => Scene.O("cameras");
    protected ScenePlan Plan = null!;
    protected Animation Anim = null!;
    protected ScenePlan Resolve(bool length = false) => Plan = Directions.Resolve(Scene, Events, House, checkLength: length);
    protected Animation Play(Action<Dictionary<string, double[][]>>? edit = null, IFilmHooks? hooks = null)
    {
        Resolve();
        var art = Animation.Silence(Plan);
        edit?.Invoke(art);
        return Anim = Directions.Animate(Plan, art, hooks);
    }
    protected double Value(int frame, string column, string actor = "M") => Anim.Actors[actor][frame][Anim.Slots[column]];
    protected void Cue(string id, string actor, string action, JsonNode at, object? settings = null)
    {
        var cue = new JsonArray(id, actor, action, at);
        if (settings != null) cue.Add(Data.Node(settings));
        Cues.Add(cue);
    }
    protected void Shot(string id, JsonNode at, string camera = "main") =>
        Shots.Add(Data.Object(new { id, at, camera, visible = Actors.Keys().ToArray() }));
    protected static JsonObject Vectors(string name) => Files.Load(Path.Combine(Program.Home, "specs", "vectors", name + ".json")).Obj();
}

public sealed class DirectTests : ActingExample
{
    [Fact]
    public void Handoff()
    {
        var vector = Vectors("scene");
        Scene = vector.O("input").O("scene");
        Events = vector.O("input").A("events");
        foreach (var expect in vector.A("expected").Select(Data.Obj))
        {
            Events[0]!["end"] = expect.I("reply_end");
            var plan = Resolve(true);
            Assert.Equal(expect.I("frames"), plan.Frames);
            Assert.Equal(expect.I("samples_per_channel"), plan.Frames * Directions.Spf);
            Assert.Equal(expect.I("notice_peak"), plan.Beats.O("notice").I("peak"));
            var shots = plan.Board.A("shots");
            Assert.Equal(expect.A("shots").Count, shots.Count);
            foreach (var (item, target) in shots.Zip(expect.A("shots")))
            {
                var row = item.Obj();
                var actual = Data.Array(new object[] { row.S("id"), row.I("start"), row.I("end"), row.A("lines"), row.A("offscreen") });
                Assert.True(JsonNode.DeepEquals(target, actual), actual.ToJsonString());
            }
            var hold = shots[1].Obj().O("hold");
            Assert.Equal(expect.A("hold").Doubles(), new double[] { hold.I("start"), hold.I("end") });
            var cameras = Directions.CameraFrames(plan);
            foreach (var row in expect.A("cameras").Select(Data.Arr))
            {
                var cam = cameras[row[0].Int()];
                Assert.Equal(row[1].Str(), cam.Shot);
                Assert.Equal(row.Skip(2).Select(Data.Num), cam.Values());
            }
        }
    }

    [Fact]
    public void RejectEachBrokenInput()
    {
        var vector = Vectors("scene");
        foreach (var change in vector.A("reject_one_change_to_original").Select(Data.Obj))
        {
            var input = vector.O("input").DeepClone().AsObject();
            JsonNode parent = input;
            var path = change.A("path");
            foreach (var key in path.SkipLast(1)) parent = (key.IsInt() ? parent[key.Int()] : parent[key.Str()])!;
            var last = path[^1];
            if (last.IsInt()) parent[last.Int()] = change["value"]?.DeepClone();
            else parent[last.Str()] = change["value"]?.DeepClone();
            Scene = input.O("scene");
            Events = input.A("events");
            var error = Record.Exception(() => Directions.CameraFrames(Resolve(true)));
            Assert.True(error is Failure, change.S("reason") + " " + error);
        }
    }

    [Fact]
    public void WordAnchorsRespectSampleRemainders()
    {
        var vector = Vectors("word-cues");
        Scene = vector.O("input").O("scene");
        Events = vector.O("input").A("events");
        foreach (var expect in vector.A("expected").Select(Data.Obj))
        {
            Events[0]!["startSample"] = expect.I("startSample");
            var plan = Resolve(true);
            Assert.Equal(expect.I("hit"), Directions.When(plan, "moment.hit"));
            Assert.Equal(expect.O("beats").Keys().Order(), plan.Beats.Keys().Order());
            foreach (var (key, values) in expect.O("beats"))
            {
                var beat = plan.Beats.O(key);
                var actual = new JsonArray(beat.I("start"), beat.I("peak"), beat.I("end"), beat["until"]?.DeepClone());
                Assert.True(JsonNode.DeepEquals(values, actual), $"{key} {actual.ToJsonString()}");
            }
        }
    }

    [Fact]
    public void RollBackOnLateMoveAndRejectLinks()
    {
        var folder = Directory.CreateTempSubdirectory("publish-").FullName;
        try
        {
            var one = Path.Combine(folder, "one");
            File.WriteAllText(one, "previous");
            Directory.CreateDirectory(Path.Combine(folder, "stop"));
            var bundle = new Dictionary<string, byte[]> { ["one"] = [1], ["two"] = [2], ["stop"] = [3] };
            Assert.ThrowsAny<IOException>(() => Directed.Publish(folder, bundle));
            Assert.Equal("previous", File.ReadAllText(one));
            Assert.False(File.Exists(Path.Combine(folder, "two")));
            File.CreateSymbolicLink(Path.Combine(folder, "two"), one);
            Assert.Throws<Failure>(() => Directed.Publish(folder, bundle));
            Assert.Equal("previous", File.ReadAllText(one));
            Assert.Throws<Failure>(() => Directed.Publish(folder, new Dictionary<string, byte[]> { ["../outside"] = [1] }));
        }
        finally { Directory.Delete(folder, true); }
    }

    [Fact]
    public void SavedEditRejectsStaleAndPartialResults()
    {
        var folder = Directory.CreateTempSubdirectory("film-").FullName;
        try
        {
            var ctx = new Context(Program.Home, ["--project", folder, "direct", "30", "compile"]);
            ctx.Select("30");
            Scene["end"] = 1500;
            Cue("greet", "G", "nod", 20);
            string Input(string name) => Path.Combine(ctx.Film, name);
            Files.Write(Input("scene.lua"), FilmLua.Encode(Scene));
            Files.Write(Input("script.md"), "A silent nod.");
            Files.Write(Input("voices.lua"), "return {lines={},silent=true}");
            Files.Write(Input("out/saved-times.json"), "[]");
            Files.Write(Input("out/approved.json"), "{}");
            Files.Write(Input("out/take-decisions.json"), "{\"choices\":{}}");
            var compiled = Directed.Compile(ctx);
            var read = Directed.Load(ctx);
            Assert.True(JsonNode.DeepEquals(compiled.Plan.Board, read.Plan.Board));
            Assert.Equal(6, read.Animation.Row("G", 20)[read.Animation.Slots["pitch"]]);
            File.AppendAllText(Input("out/shots.json"), " ");
            Assert.Contains("shots.json", Assert.Throws<Failure>(() => Directed.Load(ctx)).Message);
            Directed.Compile(ctx);
            File.WriteAllText(Input("script.md"), "A silent smile.");
            Assert.Contains("script.md", Assert.Throws<Failure>(() => Directed.Load(ctx)).Message);
            File.WriteAllText(Input("script.md"), "A silent nod.");
            File.Delete(Input("out/animation.json"));
            Assert.Contains("animation.json", Assert.Throws<Failure>(() => Directed.Load(ctx)).Message);
        }
        finally { Directory.Delete(folder, true); }
    }

    [Fact]
    public void ProtectSpeechAndRejectBadOverrides()
    {
        Events.Add(Data.Object(new { id = "s", speaker = "M", start = 15, end = 25 }));
        Play(art => art["M"][20] = [.5, .4, .3, .2]);
        Assert.Equal(new double[] { .5, .4, .3, .2 }, Gestures.Speech.Select(c => Value(20, c)));
        Cue("lip", "M", "almost", 20);
        Assert.Contains("silent mouth", Assert.Throws<Failure>(() => Play()).Message);
        Cues.Clear();
        Assert.Throws<Failure>(() => Play(art => art["M"][20][1] = double.NaN));
    }
}
