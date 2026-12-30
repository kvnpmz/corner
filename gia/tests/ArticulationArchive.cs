using System.Text;
using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class ArticulationArchive
{
    [ArchiveFact]
    public void EveryLockedTakeMatchesItsDurationPlacementAndMouthTrack()
    {
        string root = Environment.GetEnvironmentVariable("GIA_ROOT")!;
        var config = new Settings(Path.Combine(root, "gia.toml"));
        var log = new StringBuilder();
        int total = 0, frames = 0, controls = 0;
        double worst = 0;
        for (int part = 18; part <= 56; part++)
        {
            string folder = Path.Combine(config.Text("paths.archive"), "part" + part);
            JsonNode Read(string name) => Files.Load(Path.Combine(folder, name + ".json"));
            var voices = Read("voices").Obj().O("lines");
            var selected = Read("approved").Obj();
            var setup = new SceneSetup(Read("cues").Obj(), new());
            var board = Read("shots").Obj();
            var events = new JsonArray();
            var takes = new Dictionary<string, float[]>();
            foreach (var line in Read("performance").Arr().Select(Data.Obj))
            {
                var id = line.S("id");
                var approved = selected.A(id);
                Assert.Equal(new[] { line.S("take"), line.S("path"), line.S("sha256") }, approved.Strings());
                Assert.Equal("library/vo/cache", Path.GetDirectoryName(approved[1].Str()));
                var source = Files.Inside(config.Text("paths.corner"), approved[1].Str());
                Assert.Equal(approved[2].Str(), Files.Sha(source));
                var x = Sound.Wav(source, part < 26 ? SpeechTrim.Core : SpeechTrim.Standard);
                Assert.Equal(line.I("samples"), x.Length);
                takes.Add(id, x);
                var entry = Data.Object(new { id, speaker = line.S("speaker"), samples = x.Length });
                var measured = Voicebank.Placed(entry, voices.O(id), events);
                foreach (string field in new[] { "startSample", "endSample", "start", "end" })
                    Assert.Equal(line[field].Int(), measured[field].Int());
                events.Add(measured);
                total++;
            }
            var plan = new ScenePlan(setup, events, board, new(), new(), []);
            var track = Articulation.Speech(plan, e => takes[e.S("id")]);
            var original = Read("articulation").Obj();
            Assert.Equal(original.Keys().Order(), track.Keys.Order());
            double maximum = 0;
            foreach (var (actor, rows) in track)
            {
                var expected = original.A(actor);
                Assert.Equal(expected.Count, rows.Length);
                for (int frame = 0; frame < rows.Length; frame++)
                {
                    var reference = expected[frame].Arr();
                    Assert.Equal(4, rows[frame].Length);
                    Assert.Equal(4, reference.Count);
                    for (int control = 0; control < 4; control++)
                    {
                        double difference = Math.Abs(reference[control].Num() - rows[frame][control]);
                        if (!(difference <= 1e-6))
                            Assert.Fail($"Part {part} {actor} frame {frame} control {control} difference {difference:R}");
                        maximum = Math.Max(maximum, difference);
                        controls++;
                    }
                }
            }
            frames += plan.Frames;
            worst = Math.Max(maximum, worst);
            log.AppendLine($"Part {part} lines {events.Count} frames {plan.Frames} maximum {maximum:G8}");
        }
        log.AppendLine($"Total lines {total} frames {frames} controls {controls} maximum {worst:G8}");
        Files.Write(Path.Combine(root, ".golden", "Articulation", "speech.txt"), log.ToString());
        Assert.Equal((808, 65556, 899040), (total, frames, controls));
    }
}
