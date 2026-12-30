using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Mixer
{
    public static readonly string[] Stems = ["dialogue", "atmosphere", "foley", "music"];
    public static readonly string[] Layers = [..Stems, "premix", "mix"];

    /// Keep dialogue on its declared intervals and compare the exact stem sum and master format.
    public static Dictionary<string, float[]> Verify(string folder, ScenePlan plan, JsonObject checks)
    {
        int samples = checked(plan.Frames * Sound.Spf);
        var layers = Layers.ToDictionary(k => k, k => Wave.ReadLayer(Files.Inside(folder, k + ".wav"), samples, k == "mix"));
        var dialogue = layers["dialogue"];
        var atmosphere = layers["atmosphere"];
        var foley = layers["foley"];
        var music = layers["music"];
        var premix = layers["premix"];
        var master = layers["mix"];
        var active = Active(plan.Events, samples);
        for (int i = 0; i < master.Length; i++)
        {
            if (dialogue[i] + atmosphere[i] + foley[i] + music[i] != premix[i])
                throw new Failure("premix: stem sum differs");
            if (!(Math.Abs(master[i]) < .89)) throw new Failure("mix: insufficient headroom");
            if (!active[i/2] && dialogue[i] != 0)
                throw new Failure("dialogue: place tails and reflections in atmosphere");
        }
        Require(Dsp.Std(master) > 0, "mix", "silent master");
        foreach (var e in plan.Events.Select(Data.Obj))
        {
            int start = e.I("startSample"), end = e.I("endSample");
            Require(Dsp.Std(dialogue.AsSpan(2*start, 2*(end-start))) > checks.N("min_speech", .055), e.S("id"), "weak dialogue stem");
        }
        Timing(plan, layers, checks);
        return layers;
    }

    static bool[] Active(JsonArray events, int samples)
    {
        var mask = new bool[samples];
        foreach (var e in events.Select(Data.Obj))
        {
            int start = e["startSample"].Int(), end = e["endSample"].Int();
            Require(start >= 0 && start < end && end <= samples, e.S("id"), "fit dialogue inside the film");
            mask.AsSpan(start, end - start).Fill(true);
        }
        return mask;
    }

    /// Hold the mix to its declared stretches of silence, audible passages and sound cues.
    public static void Timing(ScenePlan plan, IReadOnlyDictionary<string, float[]> layers, JsonObject checks)
    {
        int samples = plan.Frames * Sound.Spf;
        int Place(JsonNode? t) => t == null ? samples : t.IsString() ? checked(Directions.When(plan, t)*Sound.Spf) : t.Int();
        foreach (var rule in new[] { "silence", "audible" })
        {
            foreach (var row in checks.A(rule).Select(Data.Arr))
            {
                Require(row.Count is 2 or 3, rule, "give a layer, start and optional end");
                string name = row[0].Str();
                int a = Place(row[1]), b = row.Count == 3 ? Place(row[2]) : samples;
                Require(layers.TryGetValue(name, out var track) && a >= 0 && a < b && b <= samples,
                    rule, $"{name} samples {a} to {b} are outside this film");
                if (rule == "silence")
                {
                    for (int i = a*2; i < b*2; i++)
                        if (track[i] != 0)
                            throw new Failure($"{name}: expected silence between samples {a} and {b}, sound at frame {i/(2*Sound.Spf)}");
                }
                else
                {
                    for (int i = a; i < b; i += Sound.Rate/2)
                    {
                        int length = Math.Min(b-i, Sound.Rate/2);
                        if (i > a && length < Sound.Rate/4) continue;
                        Require(Db(track.AsSpan(i*2, length*2)) > -55, name, $"almost nothing at frame {i/Sound.Spf}");
                    }
                }
            }
        }
        foreach (var row in checks.A("lands").Select(Data.Arr))
        {
            Require(row.Count == 2, "lands", "give a layer and time");
            string name = row[0].Str();
            int at = Place(row[1]);
            Require(layers.TryGetValue(name, out var track) && at >= 0 && at < samples, "lands", $"{name} sample {at} is outside this film");
            int first = Math.Max(0, at - 4*Sound.Spf), end = Math.Min(samples, at + 5*Sound.Spf);
            var loud = new float[(end - first + 47) / 48];
            for (int i = first; i < end; i++)
            {
                int bin = (i-first)/48;
                loud[bin] = Math.Max(loud[bin], Math.Max(Math.Abs(track[i*2]), Math.Abs(track[i*2+1])));
            }
            float peak = loud.Max();
            Require(peak > .003, name, $"no sound within four frames of sample {at}");
            int start = first + System.Array.FindIndex(loud, v => v > .3f*peak)*48;
            double late = (double)(start-at)/Sound.Spf;
            Require(late is > -.1 and < 2, name, $"expected a sound at sample {at}, starts {Math.Abs(late):F1} frames {(late > 0 ? "late" : "early")}");
        }
    }

    /// Require voices alone only for films declaring that opening.
    public static JsonObject? Isolated(JsonArray events, IReadOnlyDictionary<string, float[]> layers, JsonObject checks,
        float[]? decoded = null)
    {
        const int guard = 2048;
        if (!checks.ContainsKey("isolated_until")) return null;
        int samples = layers["mix"].Length / 2;
        Require(checks["isolated_until"].IsInt(), "isolated_until", $"use a sample number up to {samples}");
        int until = checks["isolated_until"].Int();
        Require(until > 0 && until <= samples, "isolated_until", $"use a sample number up to {samples}");
        var alone = events.Select(Data.Obj).Where(e => e.I("startSample") < until).ToArray();
        Require(alone.Length > 0, "isolated_until", "no line starts before that sample");
        foreach (string stem in Stems.Skip(1))
        {
            var other = layers[stem];
            for (int i = 0; i < 2*until; i++)
                if (other[i] != 0) throw new Failure($"{stem}: starts at sample {i/2}, voices alone until {until}");
        }
        var silent = new bool[until];
        silent.AsSpan(0, Math.Max(0, until-guard)).Fill(true);
        foreach (var row in alone)
        {
            int a = Math.Max(0, row.I("startSample")-guard), b = Math.Min(until, row.I("endSample")+guard);
            silent.AsSpan(a, b-a).Clear();
        }
        var result = Object(new { until, lines = alone.Select(e => e.S("id")), silentSamples = silent.Count(v => v) });
        var later = events.Select(Data.Obj).FirstOrDefault(e => e.I("startSample") >= until);
        void Check(string kind, float[] track)
        {
            for (int i = 0; i < until; i++)
                if (silent[i] && (track[2*i] != 0 || track[2*i+1] != 0))
                    throw new Failure($"{kind}: unexpected sound at sample {i}, voices alone until {until}");
            double? Level(JsonObject line) => Db(track.AsSpan(2*line.I("startSample"),
                2*(line.I("endSample")-line.I("startSample"))));
            result[kind] = Object(new { first = Level(alone[0]), later = later == null ? null : Level(later) });
        }
        Check("pcm", layers["mix"]);
        if (decoded != null) Check("aac", decoded);
        return result;
    }
}
