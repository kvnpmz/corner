using System.Text.Json.Nodes;
using static Gia.Business;
using static Gia.Data;

namespace Gia;

public sealed partial class Crew
{
    /// Tell whether the film places anything or the actor has hand cues.
    public bool Used(string? key = null) => Plan.Board.ContainsKey("stage") || Plan.Setup.Stage != null ||
        Steps.Keys.Any(step => key == null || step.Actor == key);

    /// Give staging its own copy of the actor's finished pose.
    public Pose Pose(string key, int frame)
    {
        var body = Figure(key, frame);
        return Finish(key, body with
        {
            P = new(body.P), R = new(body.R), Swing = new(body.Swing), Row = (double[])body.Row.Clone()
        }, frame);
    }

    /// Set the feet, arms, table, seat and hand contact on a posed actor.
    public Pose Finish(string key, Pose p, int frame)
    {
        if (!Used(key)) return p;
        Ready(p, key, frame);
        var arms = Arms(key, frame);
        bool placed = Stage.O("starts").ContainsKey(key);
        var feet = placed ? Ground.Feet(key, frame) : [];
        if (arms.Count != 0 || feet.Count != 0) Hands.Repose(p, arms, feet);
        Surface? seat = null;
        if (placed)
        {
            var (begin, now, go) = Ground.Span(key, frame);
            if (go is SeatChange change && frame < begin + change.Over) now = change.Seat;
            if (now.S("kind") == "sit") seat = new Surface(now.N("x"), now.N("z"), .47, .47, now.N("seat"), now.N("heading"));
        }
        var tables = Stage.O("surfaces").Select(row => Surface.From(row.Value.Arr())).ToArray();
        if (tables.Length != 0 || seat != null) Furniture.Around(p, tables, seat);
        var on = Grasps(key, frame).Where(pair => Props.O(pair.Name).ContainsKey("solid")).ToArray();
        if (on.Length != 0)
        {
            var table = p.Touch;
            p.Touch = (side, points) =>
            {
                table?.Invoke(side, points);
                foreach (var (name, hand) in on)
                {
                    if (side != hand) continue;
                    var (at, spin) = Prop(name, frame);
                    for (int i = 0; i < points.Length; i++) points[i] = (points[i] - at) * spin;
                    KeepOut(Props.O(name).O("solid"), points);
                    for (int i = 0; i < points.Length; i++) points[i] = at + spin * points[i];
                }
            };
        }
        return p;
    }

    /// Report misses on up to five visible samples of each grip and nine of each walking foot.
    public List<string> Check(double near = .012, Func<string, int, Pose>? actual = null)
    {
        var output = new List<string>();
        if (!Used()) return output;
        actual ??= Pose;
        int n = Plan.Frames;
        IEnumerable<int> Seen(string actor, int a, int b, int count = 5)
        {
            var on = new List<int>();
            for (int f = Math.Max(0, a); f < Math.Min(n, b); f++)
                if (Shot(f).A("visible").Any(v => v.Str() == actor)) on.Add(f);
            if (on.Count == 0) yield break;
            int previous = -1;
            for (int j = 0; j < count; j++)
            {
                int index = (int)Math.Round(j * (on.Count - 1.0) / (count - 1));
                if (index != previous) yield return on[index];
                previous = index;
            }
        }
        (double Miss, int Frame) Worst(string actor, IEnumerable<int> frames, string bone, Func<int, Vec> wanted)
        {
            (double Miss, int Frame) worst = default;
            foreach (var f in frames)
            {
                double gap = (actual(actor, f).P[bone] - wanted(f)).Length;
                if (gap >= worst.Miss) worst = (gap, f);
            }
            return worst;
        }
        static string Which(string side) => side == "L" ? "left" : "right";
        foreach (var ((actor, side), steps) in Steps)
            for (int i = 0; i < steps.Count; i++)
            {
                var step = steps[i];
                if (!Touches(step.Key)) continue;
                int end = i + 1 < steps.Count ? Begins(steps[i + 1]) : n;
                var (miss, f) = Worst(actor, Seen(actor, Lands(step), end), "wrist." + side, t => Arm(actor, side, t).Wrist);
                if (miss > near)
                    output.Add($"{step.Key!.Split('/')[0]}: {actor}'s {Which(side)} hand stops {1000 * miss:F0} mm " +
                               $"short of {Beats.O(step.Key).O("hand")["to"]} on frame {f}, bring them closer or let the body lean");
            }
        foreach (var (actor, spans) in Ground.Spans)
            foreach (var (begin, _, go) in spans)
            {
                if (go == null) continue;
                foreach (var side in Sides.Keys)
                {
                    var (miss, f) = Worst(actor, Seen(actor, begin, begin + go.Over, 9), "foot." + side, t => go.Feet(t)[side].Ankle);
                    if (miss <= near) continue;
                    string advice = go is SeatChange ? "check the seat height and distance to the standing position"
                                                      : "give the walk more time or a shorter step";
                    output.Add($"{actor}'s {Which(side)} foot is {1000 * miss:F0} mm off its step on frame {f}, {advice}");
                }
            }
        return output;
    }
}
