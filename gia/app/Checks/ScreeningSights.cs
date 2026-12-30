using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Screening
{
    /// Cache the most recent landmarks when several checks use the same pose.
    public static Func<string,int,FaceMarks> Faces(Play play)
    {
        var saved = new Dictionary<(string, int), FaceMarks>();
        Queue<(string, int)> order = [];
        return (actor, frame) =>
        {
            var key = (actor, frame);
            if (saved.TryGetValue(key, out var value)) return value;
            var face = Eyes.Face(play, actor, frame);
            if (saved.Count >= 24) saved.Remove(order.Dequeue());
            order.Enqueue(key);
            return saved[key] = face;
        };
    }

    /// Offer up to four settled frames of each visible look, accounting for a return from a temporary cue.
    public static IEnumerable<(string Actor, JsonNode Target, int[] Frames, double Limit)> Sights(
        ScenePlan plan, double limit = 8, int spots = 4)
    {
        var beats = plan.Beats;
        var looks = beats.Keys().Where(key => beats.O(key).ContainsKey("look"));
        foreach (var group in looks.GroupBy(k => beats.O(k).S("actor")))
        {
            string actor = group.Key;
            var steps = Acting.Chain(group, beats);
            for (int i = 0; i < steps.Count; i++)
            {
                var (at, key, by) = steps[i];
                if (key == null) continue;
                var look = beats.O(key).O("look");
                var target = look["to"];
                if (target == null || target is JsonArray { Count: 2 } || look.A("miss").Any(value => value.Num() != 0)) continue;
                var manner = beats.O(by).O("look");
                int settled = at + Math.Max(0, manner.I("lag") + manner.I("head") - manner.I("eyes"));
                int last = i+1 < steps.Count ? steps[i+1].At - beats.O(steps[i+1].By).O("look").I("eyes") : plan.Frames;
                foreach (var shot in plan.Board.A("shots").Select(Data.Obj))
                {
                    int a = Math.Max(settled, shot.I("start")), b = Math.Min(last, shot.I("end"));
                    if (a >= b || !shot.A("visible").Strings().Contains(actor)) continue;
                    int n = Math.Min(spots, b-a);
                    int[] frames = Enumerable.Range(0, n).Select(j => (int)Batch.At(j, n, a, b-1)).Distinct().ToArray();
                    yield return (actor, target, frames, limit + look.N("cheat"));
                }
            }
        }
    }

    static Vec Aimed(Play play, Func<string,int,FaceMarks> face, JsonNode target, int frame)
    {
        if (!target.IsString()) return Vec.From(target);
        string name = target.Str();
        var stage = play.Show.Plan.Board.O("stage");
        if (name.Contains('.') || stage.O("props").ContainsKey(name) || stage.O("marks").ContainsKey(name))
            return play.Crew.Spot(name, frame).At;
        return face(name, frame).Centre;
    }

    /// Measure explicit requests first, then visible automatic looks outside hidden shots.
    public static JsonArray Aims(Play play, Func<string,int,FaceMarks>? face = null)
    {
        face ??= Faces(play);
        var hidden = Eyes.Keys(play.Checks, "hidden");
        JsonArray result = [];
        void Measure(string actor, JsonNode target, int[] frames, double limit)
        {
            Require(frames.Length > 0, actor, "missing gaze frames");
            foreach (int f in frames)
            {
                Require((uint)f < play.Frames, $"frame {f}", "sightline outside film");
                var a = face(actor, f);
                var b = Aimed(play, face, target, f);
                result.Add(Object(new
                {
                    frame = f, actor, at = target.IsString() ? target.Str() : "a fixed point", limit,
                    angle = Eyes.Sightline(a, b), eye = a.Centre, target = b
                }));
            }
        }
        foreach (var row in play.Checks.A("sights").Select(Data.Arr))
        {
            Require(row.Count == 4 && row[1] != null, "sights", "give actor, target, frames and degree limit");
            Measure(row[0].Str(), row[1]!, row[2].Arr().Select(Data.Int).ToArray(), row[3].Num());
        }
        foreach (var (actor, target, frames, limit) in Sights(play.Show.Plan))
        {
            var shown = frames.Where(f => !hidden.Contains(play.Cut[f].S("id")) &&
                Eyes.Project(play.Show.Cameras[f], face(actor, f).Centre) != null).ToArray();
            if (shown.Length != 0) Measure(actor, target, shown, limit);
        }
        return result;
    }

    public static JsonArray Sightlines(Play play, Func<string,int,FaceMarks>? face = null)
    {
        var rows = Aims(play, face);
        foreach (var row in rows.Select(Data.Obj))
        {
            double angle = row.N("angle"), limit = row.N("limit");
            Require(angle < limit, $"frame {row.I("frame")}",
                $"{row.S("actor")} looks past {row.S("at")}, sightline error {angle:F2} degrees, limit {limit}");
        }
        return rows;
    }

    public static JsonArray Covered(Play play, SubtitleTrack track, Func<string,int,FaceMarks>? face = null, IReadOnlySet<string>? hidden = null)
    {
        face ??= Faces(play);
        hidden ??= Eyes.Keys(play.Checks, "hidden");
        return track.Covered(play.Show.Cameras, (actor, frame) =>
        {
            var a = face(actor, frame);
            return (a.Left, a.Right, a.Mouth);
        }, hidden);
    }

    /// Check exact sightlines, projection and caption placement, then sample eyes through the delivery codec.
    public static string[] Early(Play play, SubtitleTrack track, Func<int[],IEnumerable<(int Frame,byte[] Image)>>? draw = null)
    {
        draw ??= frames => Movie.Studio(play.Context, play.Show, frames, 720, 4);
        var hidden = Eyes.Keys(play.Checks, "hidden");
        var shots = play.Shots.Where(s => !hidden.Contains(s.S("id"))).ToArray();
        var face = Faces(play);
        Sightlines(play, face);
        string stills = $"See gia direct {play.Context.Episode} rehearse";
        List<string> warnings = [];
        foreach (var row in Covered(play, track, face, hidden).Select(Data.Obj))
        {
            string cure = row["place"] is { } place
                ? $"Put subtitles = {place.Str()} on that shot in scene.lua."
                : "No height is free of faces in that shot.";
            warnings.Add($"a subtitle covers {row.S("actor")}'s face in {row.S("shot")}. {cure} {stills} {row.I("frame")}");
        }
        Dictionary<int,(string Shot, string Actor)> owner = [];
        foreach (var shot in shots)
        {
            var (actor, frames) = Eyes.Opened(play, shot);
            if (actor != null)
                foreach (int f in frames) owner[f] = (shot.S("id"), actor);
        }
        var samples = Eyes.Samples(play, track, owner, draw, flaggedOnly: true);
        foreach (var row in samples.Select(Data.Obj).OrderBy(s => s["warning"] == null))
        {
            var frames = row.A("frames").Concat(row.A("covered")).Select(Data.Int).Order().ToArray();
            string some = string.Join(',', new[] { frames[0], frames[frames.Length/2], frames[^1] }.Distinct());
            string reason = row["warning"] is { } error ? $"encoded risk, {error.Str()}" : $"live only ({row.S("raw")}), encoded sample clear";
            string red = row["redPerEye"] is JsonArray a ? "[" + string.Join(", ", a.Select(x => x.Num())) + "]" : "None";
            warnings.Add($"{row.S("actor")}'s eyes in {row.S("shot")}: {reason}, red L/R {red}. {stills} {some}");
        }
        return warnings.ToArray();
    }
}
