using System.Text.Json.Nodes;
using System.Text.Json.Serialization;
using static Gia.Data;

namespace Gia;

public sealed record Animation(
    [property: JsonPropertyName("columns")] string[] Columns,
    [property: JsonPropertyName("actors")] Dictionary<string, double[][]> Actors,
    [property: JsonPropertyName("silent")] Dictionary<string, double[]> Silent)
{
    [JsonIgnore] public Dictionary<string, int> Slots { get; } = Columns.Select((c, i) => (c, i)).ToDictionary(p => p.c, p => p.i);

    /// Read a frame without mutating it, with an authored silent mouth in place of the spoken jaw.
    public double[] Row(string actor, int frame)
    {
        var copy = (double[])Actors[actor][frame].Clone();
        if (Silent[actor][frame] != 0) copy[Slots["jaw"]] = Silent[actor][frame];
        return copy;
    }

    public static double[][] Rows(int frames, int width) =>
        Enumerable.Range(0, frames).Select(_ => new double[width]).ToArray();

    public static Dictionary<string, double[][]> Silence(ScenePlan plan) =>
        plan.Setup.Actors.Keys().ToDictionary(k => k, k => Rows(plan.Frames, 4));
}

public static partial class Directions
{
    /// Layer placement, authored motion, speech, mood, gestures, reach and gaze in performance order.
    public static Animation Animate(ScenePlan plan, Dictionary<string, double[][]> art, IFilmHooks? hooks = null, bool aim = true)
    {
        int n = plan.Frames;
        var animation = new Animation(plan.Columns, [], []);
        var (columns, actors, silent) = animation;
        var slots = animation.Slots;
        var speech = Gestures.Speech.Select(c => slots[c]).ToArray();
        var stage = plan.Board["stage"] as JsonObject;
        var ground = stage == null ? null : new Ground(stage.O("starts"), plan.Beats, n);
        foreach (var (key, raw) in plan.Setup.Actors)
        {
            var track = actors[key] = Animation.Rows(n, columns.Length);
            silent[key] = new double[n];
            if (ground != null && stage!.O("starts").ContainsKey(key))
            {
                foreach (var (name, values) in Business.Placed(stage!, ground, key))
                    if (slots.TryGetValue(name, out var col))
                        for (int f = 0; f < n; f++) track[f][col] = values[f];
            }
            Require(art.TryGetValue(key, out var voice) && voice.Length == n, key, "supply articulation for the whole film");
            if (hooks != null)
                for (int f = 0; f < n; f++)
                {
                    var added = hooks.Base(key, f, (double[])voice[f].Clone());
                    if (added == null) continue;
                    if (added is JsonObject offsets)
                    {
                        foreach (var (name, value) in offsets)
                        {
                            Require(slots.TryGetValue(name, out int col), key, $"add to known columns at frame {f}");
                            track[f][col] += value.Num();
                        }
                    }
                    else
                    {
                        Require(added is JsonArray row && row.Count == columns.Length, key, $"return one value per rig column at frame {f}");
                        track[f] = added.Doubles();
                    }
                }
            foreach (var (name, value) in raw.Obj().O("rest"))
            {
                double v = value.Num();
                int col = slots[name];
                for (int f = 0; f < n; f++) track[f][col] += v;
            }
            for (int f = 0; f < n; f++)
            {
                Require(voice[f].Length == 4, key, "supply four articulation values per frame");
                for (int j = 0; j < 4; j++) track[f][speech[j]] = voice[f][j];
            }
        }
        var crew = new Crew(plan, actors, slots, hooks == null ? null : hooks.Prop);
        if (hooks is FilmHooks filmHooks) filmHooks.Attach(crew.Spot, crew.Prop);
        var life = new Life(plan, animation, art, crew);
        var owners = new Dictionary<(string, string, int), string>();
        foreach (var (key, raw) in plan.Beats)
        {
            var beat = raw.Obj();
            if (Verbs.Contains(beat.S("action"))) continue;
            string actor = beat.S("actor");
            var spec = plan.Specs.O(key);
            foreach (var (f, channel, value) in Gestures.Samples(spec, beat.I("start"), beat.I("peak"), beat.I("end")))
            {
                if (value == 0) continue;
                var at = (actor, channel, f);
                if (owners.TryGetValue(at, out var previous) && spec.S("blend") != "add")
                    throw new Failure($"{key}: {actor}.{channel} overlaps {previous} at {f}, move it or specify blend \"add\"");
                owners[at] = key;
                if (channel == "silent")
                {
                    Require(!plan.Events.Select(Data.Obj).Any(e => e.S("speaker") == actor && e.I("start") <= f && f < e.I("end")),
                        key, $"move silent mouth outside {actor}'s speech at {f}");
                    silent[actor][f] += value;
                }
                else actors[actor][f][slots[channel]] += value;
            }
        }
        if (aim)
        {
            Business.Stretch(crew, actors, slots);
            life.Finish();
        }
        foreach (var (name, track) in actors)
        {
            Require(track.All(r => r.All(double.IsFinite)) && silent[name].All(double.IsFinite), name, "fix nonfinite motion");
            if (slots.TryGetValue("blink", out var blink))
                foreach (var row in track) row[blink] = Math.Clamp(row[blink], 0, 1);
        }
        return animation;
    }
}
