using System.Text.Json;
using System.Text.Json.Nodes;
using Xunit.Abstractions;

namespace Gia.Tests;

public sealed class GroundTests(ITestOutputHelper log)
{
    static string Root => Environment.GetEnvironmentVariable("GIA_ROOT") ?? throw new InvalidOperationException("Run tests through gia.");
    static JsonObject Parse(string json) => JsonNode.Parse(json)!.AsObject();

    static SceneSetup Example()
    {
        string house = Path.Combine(Root, "house");
        using var lua = new FilmLua(house, house);
        var scene = Parse("""
            {
              "actors":{"M":{"sit":[0.13,-0.69,6.5]}},
              "marks":{"door":[-0.52,1.175,2.59],"desk":[-1.2,0,-0.08],"front":[0.015,1.1,0.225]},
              "gaits":{"tiptoe":{"swing":0.03,"step":0.31}}
            }
            """);
        var setup = new SceneSetup(scene, lua.Read("footwork").Obj());
        setup.Own = Footwork.Tables(scene, setup.House);
        setup.Here["M"] = Footwork.Placed(setup.Actors.O("M"), setup.Marks, "M");
        return setup;
    }

    [Fact]
    public void ARouteCanRiseRoundCornersWalkBackSitAndCutToATurn()
    {
        var setup = Example();
        var starts = setup.Here.DeepClone().AsObject();
        var cues = JsonNode.Parse("""
            [
              {"actor":"M","id":"rise","do":"place","at":34,"over":27,"stand":true},
              {"actor":"M","id":"step","do":"walk","at":117,"over":79,"to":"door","gait":"tiptoe","via":[[0.48,0.75],[0.14,1.55]],"face":"front"},
              {"actor":"M","id":"return","do":"walk","at":202,"over":80,"to":"desk","gait":"stroll","keep":true},
              {"actor":"M","id":"sit","do":"place","at":251,"over":37,"sit":true},
              {"actor":"M","id":"cut","do":"place","at":288,"stand":[-0.23,0.2,-20]},
              {"actor":"M","id":"turn","do":"walk","at":298,"face":127.5,"leaving":true}
            ]
            """)!.AsArray();
        JsonObject beats = [];
        foreach (var node in cues)
        {
            var cue = node.Obj();
            var spec = cue.S("do") == "place" ? Footwork.Place(cue, new(), setup) : Footwork.Walk(cue, new(), setup);
            beats[cue.S("id")] = new JsonObject
            {
                ["actor"] = "M", ["start"] = cue.I("at") + spec.I("begin"), ["peak"] = cue.I("at"),
                ["ground"] = spec.O("ground").DeepClone()
            };
        }
        var ground = new Ground(starts, beats, 400);
        var rows = ground.Rows("M");
        Assert.Equal(.5545378639186204, rows["y"][16], 12);
        Assert.Equal(-27.818517983209595, rows["hips"][81], 10);
        Assert.Equal(.020304859106541565, rows["swing"][81], 12);
        Assert.Equal(.7859242708490323, rows["walk"][195], 11);
        Assert.Equal(.821438196891604, rows["y"][225], 12);
        Assert.Equal(127.5, rows["yaw"][319], 10);
        Assert.Equal(.18967810246908987, ground.Feet("M", 81)["R"].Ankle.Y, 12);
        Assert.Equal(.991458621379995, ground.Feet("M", 81)["L"].Toe[1, 1], 12);
        Assert.Empty(ground.Feet("M", 272));
        Assert.Equal(16, Assert.IsType<Walk>(ground.Span("M", 299).Go).Over);
        Assert.Equal(ground.Feet("M", 330)["L"], ground.Feet("M", 360)["L"]);

        beats.O("return")["peak"] = 162;
        Assert.Throws<Failure>(() => new Ground(starts, beats, 400));
        if (Environment.GetEnvironmentVariable("GIA_EXTENDED_VECTORS") == "1") CompareArchive();
    }

    [Fact]
    public void RejectImpossibleStartsGaitsAndChairChanges()
    {
        var setup = Example();
        Assert.Throws<Failure>(() => Footwork.Placed(Parse("""{"sit":[1,2,3],"stand":[0,0,0]}"""), setup.Marks, "M"));
        Assert.Throws<Failure>(() => Footwork.Placed(Parse("""{"stand":[1,2,3],"seat":0.5}"""), setup.Marks, "M"));
        Assert.Throws<Failure>(() => Footwork.Tables(Parse("""{"gaits":{"zip":{"sway":-1}}}"""), setup.House));
        Assert.Throws<Failure>(() => Footwork.Place(Parse("""{"id":"cut","actor":"M","over":3,"stand":true}"""), new(), setup));
        Assert.Throws<Failure>(() => Footwork.Walk(Parse("""{"id":"go","actor":"M","to":"door"}"""), new(), setup));
        var before = setup.Here.O("M");
        var after = Footwork.Place(Parse("""{"id":"up","actor":"M","over":21,"stand":[0,3.1,6.5]}"""), new(), setup).O("ground");
        Assert.Throws<Failure>(() => new SeatChange(before, after, 20, "M"));
        Assert.Throws<Failure>(() => Footwork.Walk(Parse("""{"id":"go","actor":"M","to":"lost"}"""), new(), setup));
        Assert.Throws<Failure>(() => Footwork.Walk(Parse("""{"id":"go","actor":"M","to":"door","step":0.1}"""), new(), setup));
        Assert.Throws<Failure>(() => Footwork.Walk(Parse("""{"id":"go","actor":"M","to":"door","over":4.5}"""), new(), setup));
    }

    [Fact]
    public void ClearanceIsSmoothedWithoutLosingItsPeak()
    {
        var eased = Footwork.Eased([0, 0, 0, 3, 0, 0, 0], 1);
        Assert.Equal([0d, 1, 2, 3, 2, 1, 0], eased);
    }

    void CompareArchive()
    {
        int cases = 0, comparisons = 0;
        double worst = 0;
        string current = "", location = "";
        void Check(double seen, double expected)
        {
            comparisons++;
            double error = Math.Abs(seen - expected);
            if (error > worst || !double.IsFinite(error))
            {
                worst = error;
                location = $"{current} {seen:R} vs {expected:R}";
            }
        }
        foreach (var line in File.ReadLines(Path.Combine(Root, ".golden", "Ground", "ground.jsonl")))
        {
            using var document = JsonDocument.Parse(line);
            var data = document.RootElement;
            string actor = data.GetProperty("actor").GetString()!;
            string id = data.GetProperty("film") + "/" + actor;
            JsonObject starts = new() { [actor] = JsonNode.Parse(data.GetProperty("start").GetRawText()) };
            var beats = Parse(data.GetProperty("beats").GetRawText());
            var ground = new Ground(starts, beats, data.GetProperty("frames").GetInt32());
            var rows = ground.Rows(actor);
            foreach (var column in data.GetProperty("rows").EnumerateObject())
            {
                current = id + " " + column.Name;
                var values = rows[column.Name];
                int i = 0;
                foreach (var sample in column.Value.EnumerateArray()) Check(values[i++], sample.GetDouble());
                Assert.Equal(values.Length, i);
            }
            foreach (var sample in data.GetProperty("feet").EnumerateArray())
            {
                int frame = sample[0].GetInt32();
                current = id + " foot " + frame;
                var feet = ground.Feet(actor, frame);
                Assert.Equal(sample[1].GetPropertyCount(), feet.Count);
                foreach (var (side, foot) in feet)
                {
                    var wanted = sample[1].GetProperty(side);
                    for (int j = 0; j < 3; j++)
                    {
                        Check(foot.Ankle[j], wanted[0][j].GetDouble());
                        for (int k = 0; k < 3; k++) Check(foot.Toe[j, k], wanted[1][j][k].GetDouble());
                    }
                }
            }
            var steps = data.GetProperty("steps");
            Assert.Equal(steps.GetArrayLength(), ground.Spans[actor].Count);
            for (int i = 0; i < steps.GetArrayLength(); i++)
            {
                var span = ground.Spans[actor][i];
                Assert.Equal(steps[i].GetProperty("begin").GetInt32(), span.Begin);
                if (span.Go is not Walk walk) continue;
                current = id + " print";
                Check(walk.Stop, steps[i].GetProperty("stop").GetDouble());
                foreach (var (side, prints) in walk.Prints)
                {
                    var wanted = steps[i].GetProperty("prints").GetProperty(side.ToString());
                    Assert.Equal(wanted.GetArrayLength(), prints.Count);
                    for (int j = 0; j < prints.Count; j++)
                    {
                        Check(prints[j].Up, wanted[j][0].GetDouble());
                        Check(prints[j].Down, wanted[j][1].GetDouble());
                        Check(prints[j].Effort, wanted[j][2].GetDouble());
                    }
                }
            }
            cases++;
        }
        log.WriteLine($"{cases} placements, {comparisons} values, maximum absolute difference {worst:R} at {location}");
        Assert.Equal(73, cases);
        Assert.True(worst <= 5e-13, location);
    }
}
