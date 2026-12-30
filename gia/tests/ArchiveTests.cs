using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text;

namespace Gia.Tests;

public sealed class ArchiveFactAttribute : FactAttribute
{
    public ArchiveFactAttribute()
    {
        if (Environment.GetEnvironmentVariable("GIA_ARCHIVES") != "1")
            Skip = "Set GIA_ARCHIVES=1 to compare the local reference films";
    }
}

public sealed class ArchiveTests
{
    static void Same(JsonNode? expected, JsonNode? got, string path)
    {
        if (expected is JsonObject a && got is JsonObject b)
        {
            Assert.Equal(a.Keys().Order(), b.Keys().Order());
            foreach (var (k, v) in a) Same(v, b[k], $"{path}.{k}");
        }
        else if (expected is JsonArray c && got is JsonArray d)
        {
            Assert.Equal(c.Count, d.Count);
            for (int i = 0; i < c.Count; i++) Same(c[i], d[i], $"{path}[{i}]");
        }
        else if (expected.IsNumber() && got.IsNumber())
        {
            double error = Math.Abs(expected.Num() - got.Num());
            if (error != 0 && (expected.IsInt() || error > 1e-12))
                Assert.Fail($"{path} expected {expected}, got {got}");
        }
        else if (!JsonNode.DeepEquals(expected, got))
            Assert.Fail($"{path} expected {expected}, got {got}");
    }

    [ArchiveFact]
    public void CompiledScenes()
    {
        string root = Environment.GetEnvironmentVariable("GIA_ROOT")!;
        var config = new Settings(Path.Combine(root, "gia.toml"));
        var house = SceneSetup.ReadHouse(root + "/house");
        var log = new StringBuilder();
        var failures = new List<string>();
        int films = 0, frames = 0, shots = 0, beats = 0;
        long samples = 0;
        for (int n = 18; n <= 56; n++)
        {
            try
            {
                string original = Path.Combine(config.Text("paths.archive"), "part" + n);
                string work = Path.Combine(root, ".golden", "Scene", "converted", n.ToString());
                string Input(string name) => Path.Combine(original, name + ".json");
                JsonNode Read(string name) => Files.Load(Input(name));
                var hooks = new RecordedHooks(Path.Combine(root, ".golden", "Hooks", n.ToString()));
                var cues = Read("cues").Obj();
                var voices = Read("voices").Obj();
                Files.Write(Path.Combine(work, "scene.lua"), ConvertFilm.Scene(cues, translateHooks: false));
                Files.Write(Path.Combine(work, "voices.lua"), FilmLua.Encode(voices, true));
                using var lua = new FilmLua(work, Path.Combine(root, "house"));
                var scene = lua.Read("scene").Obj();
                Same(voices, lua.Read("voices"), "voices");
                Same(cues, scene, "cues");
                var plan = Directions.Resolve(scene, Read("performance").Arr(), house, hooks.Columns);
                Same(Read("shots"), plan.Board, "board");
                Same(Read("direction")["beats"], plan.Beats, "beats");
                var art = JsonSerializer.Deserialize<Dictionary<string, double[][]>>(File.ReadAllBytes(Input("articulation")))!;
                var animation = Directions.Animate(plan, art, hooks);
                var crew = new Crew(plan, animation.Actors, animation.Slots, hooks.Prop);
                var cameras = Directions.CameraFrames(plan, hooks, (name, f) =>
                {
                    var (at, turn, _) = crew.Spot(name, f);
                    return (at, turn);
                });
                var expected = Read("cameras")["frames"].Arr();
                Assert.Equal(expected.Count, cameras.Length);
                for (int f = 0; f < cameras.Length; f++) Same(expected[f], cameras[f].Json(), $"camera[{f}]");
                var target = JsonSerializer.Deserialize<Animation>(File.ReadAllBytes(Input("animation")))!;
                Assert.Equal(target.Columns, animation.Columns);
                Assert.Equal(target.Actors.Keys.Order(), animation.Actors.Keys.Order());
                Assert.Equal(target.Silent.Keys.Order(), animation.Silent.Keys.Order());
                double worst = 0;
                string location = "";
                var counts = new Dictionary<string, int>();
                int mismatches = 0;
                void Check(double a, double b, string actor, int frame, string column)
                {
                    samples++;
                    var delta = Math.Abs(a - b);
                    if (!double.IsFinite(delta)) Assert.Fail($"Nonfinite {actor} {frame} {column}");
                    if (delta > worst)
                    {
                        worst = delta;
                        location = $"{actor} {frame} {column} wanted {a:R}, got {b:R}";
                    }
                    if (delta <= 1e-6) return;
                    counts[column] = counts.GetValueOrDefault(column) + 1;
                    mismatches++;
                }
                foreach (var (actor, rows) in target.Actors)
                {
                    var got = animation.Actors[actor];
                    Assert.Equal(rows.Length, got.Length);
                    Assert.Equal(target.Silent[actor].Length, animation.Silent[actor].Length);
                    for (int f = 0; f < rows.Length; f++)
                    {
                        Check(target.Silent[actor][f], animation.Silent[actor][f], actor, f, "silent");
                        if (rows[f].Length != got[f].Length) Assert.Fail($"Wrong width for {actor}, frame {f}");
                        for (int i = 0; i < rows[f].Length; i++) Check(rows[f][i], got[f][i], actor, f, target.Columns[i]);
                    }
                }
                frames += plan.Frames;
                shots += plan.Board.A("shots").Count;
                beats += plan.Beats.Count;
                films++;
                log.AppendLine($"{n} frames {plan.Frames} max {worst:G5} at {location} differences {mismatches} {string.Join(" ", counts)}");
                if (mismatches > 0) failures.Add($"{n} {mismatches} motion samples, max {worst:G5} at {location}");
            }
            catch (Exception ex)
            {
                failures.Add($"{n} {ex.Message}");
                log.AppendLine($"{n} FAILED {ex}");
            }
        }
        log.AppendLine($"{films} films, {frames} frames, {shots} shots, {beats} beats, {samples} motion samples.");
        Files.Write(Path.Combine(root, ".golden", "Scene", "movement.txt"), log.ToString());
        Assert.True(failures.Count == 0, string.Join("\n", failures));
        Assert.Equal((39, 65556, 1136, 1968), (films, frames, shots, beats));
        Assert.True(samples > 5_000_000);
    }
}
