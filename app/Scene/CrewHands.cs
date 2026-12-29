using System.Text.Json.Nodes;
using static Gia.Business;
using static Gia.Data;
using HandStep = (int At, string? Key, string By);

namespace Gia;

public sealed partial class Crew
{
    /// Locate a shoulder before torso lean so a grip never depends on the lean it causes.
    public Vec Shoulder(string key, string side, int frame)
    {
        var p = Figure(key, frame);
        var bones = Perform.Rig.Head;
        return p.P["root"] + p.R["root"] * (bones["upperarm01." + side] - bones["root"]);
    }

    /// Find the contact point, its normal and how much solid lies behind it.
    public (Vec At, Vec Up, double Thick) Contact(string key, int frame)
    {
        var beat = Beats.O(key);
        var go = beat.O("hand");
        string side = go.S("side");
        var (at, spin, normal) = Spot(go["to"], frame, side);
        var (name, part) = go["to"].IsString() ? Split(go.S("to")) : ("", "");
        var body = Props.O(name)["solid"] as JsonObject;
        string where = go.O("grip").S("where", "origin");
        if (body == null || part != "" || where == "origin") return (at, normal, 0);
        int peak = beat.I("peak");
        string actor = beat.S("actor");
        var (old, turn, _) = Spot(go["to"], peak);
        bool pair = go.B("pair");
        Vec toward = pair ? turn.T * Figure(actor, peak).C.Col(0) * Sides[side]
                           : turn.T * (Shoulder(actor, side, peak) - old);
        var (local, up, thick) = Nearest(body, where, toward, pair);
        return (at + spin * local, spin * up, thick);
    }

    public (Vec Wrist, Vec Fwd, Vec Palm) Grip(string key) => grips.Get(key, BuildGrip);

    private (Vec, Vec, Vec) BuildGrip(string key)
    {
        var beat = Beats.O(key);
        var go = beat.O("hand");
        int f = beat.I("peak");
        string side = go.S("side");
        var row = go.O("grip");
        if (row.ContainsKey("wrist")) return Fixed(row, side);
        var p = Figure(beat.S("actor"), f);
        var (origin, spin, _) = Spot(go["to"], f, side);
        var (at, up, thick) = Contact(key, f);
        Vec mirror = new(Sides[side], 1, 1);
        Vec away = at - Shoulder(beat.S("actor"), side, f);
        Mat frame = Axes(up, away / away.Length + .12 * p.R["root"].Col(2));
        Vec fwd = frame * (Vec.From(row["fwd"]) * mirror);
        Vec palm = frame * (Vec.From(row["palm"]) * mirror);
        fwd /= fwd.Length;
        palm -= palm.Dot(fwd) * fwd;
        palm /= palm.Length;
        string where = row.S("where"), point = row.S("point"), shape = row.S("shape");
        Vec into = where switch { "top" => -up, "under" => up, _ => palm };
        if (point == "palm")
            thick += Hands.Flesh(side, shape, fwd, palm, into, where is not ("top" or "under")) - row.N("sink", .004);
        Arm spec = Hands.Touching(side, at - into * thick, -Vec.UnitY, fwd, palm, shape, point);
        return (spin.T * (spec.Wrist - origin), spin.T * fwd, spin.T * palm);
    }

    /// Keep the hand fixed to a prop, allowing only the declared pivot or offset.
    public (Vec Wrist, Vec Fwd, Vec Palm) Hold(string key, int frame)
    {
        var beat = Beats.O(key);
        var go = beat.O("hand");
        var (at, spin, _) = Spot(go["to"], frame, go.S("side"));
        var (wrist, fwd, palm) = Grip(key);
        Mat turned = spin;
        double pivot = go.O("grip").N("pivot");
        if (pivot != 0)
        {
            int peak = beat.I("peak");
            var (origin, was, _) = Spot(go["to"], peak, go.S("side"));
            Vec touching = was.T * (Contact(key, peak).At - origin);
            turned = Rotation.Slerp(spin, was, pivot);
            at += spin * touching;
            wrist -= touching;
        }
        if (go.ContainsKey("offset")) at += spin * Vec.From(go["offset"]);
        return (at + turned * wrist, turned * fwd, turned * palm);
    }

    public Vec Wrist(string key, int frame) => Hold(key, frame).Wrist;

    private Arm Carried(Arm arm, string key, int since, int f)
    {
        Pose old = Figure(key, since), now = Figure(key, f);
        Mat turn = now.C * old.C.T;
        return arm with
        {
            Guide = turn * arm.Guide, Fwd = turn * arm.Fwd, Palm = turn * arm.Palm,
            Wrist = now.S + turn * (arm.Wrist - old.S)
        };
    }

    private Arm Goal(string? key, string actor, string side, int f)
    {
        Pose p = Figure(actor, f);
        if (key == null) return Resting(p, side, Stage.O("rests").O(actor).S(side, "row"));
        var go = Beats.O(key).O("hand");
        Vec mirror = new(Sides[side], 1, 1);
        Vec shoulder = p.P["upperarm01." + side];
        Vec Elbow(Vec target)
        {
            var setting = (go["pose"] ?? go["grip"]).Obj();
            double high = go.ContainsKey("elbow") ? 1 : Ramp(target.Y - shoulder.Y, -.42, -.02);
            Vec low = new(.55, -1, -.6);
            return p.C * (Lerp(low, Vector(setting, "elbow", low), high) * mirror);
        }
        if (go["pose"] is JsonObject pose)
        {
            if (pose.ContainsKey("reach"))
            {
                Vec away = Spot(go["to"], f, side).At - shoulder;
                away /= away.Length;
                Vec palm = Axes(Vec.UnitY, away + 1e-6 * p.C.Col(2)) * (Vec.From(pose["palm"]) * mirror);
                Vec wrist = shoulder + pose.N("reach") * away;
                return Hands.Spec(wrist, Elbow(wrist), away, palm, pose.S("shape"));
            }
            Vec Axis(string field) => p.C * (Vec.From(pose[field]) * mirror * new Vec(-1, 1, 1));
            Vec at = shoulder + Axis("wrist");
            return Hands.Spec(at, Elbow(at), Axis("fwd"), Axis("palm"), pose.S("shape"));
        }
        if (Rest(go["to"])) return Resting(p, side, go.S("to"));
        if (Thing(key) is string name && Taken(actor, side, name, f) is int since)
            return Carried(Goal(key, actor, side, since), actor, since, f);
        var hold = Hold(key, f);
        return Hands.Spec(hold.Wrist, Elbow(hold.Wrist), hold.Fwd, hold.Palm, go.O("grip").S("shape"));
    }

    private static Arm Resting(Pose p, string side, string name)
    {
        int sign = Sides[side];
        if (name is "hang" or "auto")
        {
            Arm arm = Hands.Hang(p, sign);
            arm.Wrist += p.R["root"] * p.Swing.GetValueOrDefault(side);
            if (name == "auto" && p.Sit != 0)
            {
                Arm lap = Hands.Thigh(p, sign, "lap");
                Vec arc = p.Seat * new Vec(.07 * sign, .052, .04);
                return Hands.Blend(arm, (p.Sit, lap, arc));
            }
            return arm;
        }
        return name == "lap" ? Hands.Thigh(p, sign, "lap") : Hands.Settled(p, side);
    }

    private List<HandStep> StepsFor(string key, string side) => Steps.GetValueOrDefault((key, side)) ?? [];

    /// Solve the arm at a frame, releasing before departure and retaining any carried grip.
    public Arm Arm(string key, string side, int frame, int? last = null)
    {
        var steps = StepsFor(key, side);
        if (last == null)
        {
            Arm arm = Arm(key, side, frame, steps.Count - 1);
            if (Riding(key, side, frame).Grip is not JsonObject grip) return arm;
            var closed = Hands.Spec(Vec.Zero, Vec.Zero, Vec.UnitZ, -Vec.UnitY, grip.S("shape"));
            return arm with { Curl = closed.Curl, Thumb = closed.Thumb, Oppose = closed.Oppose, Spread = closed.Spread };
        }
        int i = last.Value;
        while (i >= 0 && frame < Begins(steps[i])) i--;
        if (i < 0) return Goal(null, key, side, frame);
        var (_, cue, by) = steps[i];
        int begin = Begins(steps[i]), land = Lands(steps[i]);
        Arm there = Goal(cue, key, side, frame);
        if (frame >= land) return there;
        string? previous = i > 0 ? steps[i - 1].Key : null;
        Arm here = Touches(previous) ? Carried(Arm(key, side, begin, i - 1), key, begin, frame)
                                     : Arm(key, side, frame, i - 1);
        double w = Ramp(frame, begin, land);
        double arc = i > 0 && Thing(cue) is string name && name == Thing(previous) ? 0 : Beats.O(by).O("hand").N("arc");
        string? holding = Touches(cue) ? cue : Touches(previous) ? previous : null;
        return Swing(here, there, w, side, arc, Figure(key, frame),
                     holding == null ? null : Beats.O(holding).O("hand").O("grip"));
    }

    public Dictionary<string, Arm> Arms(string key, int frame)
    {
        var rests = Stage.O("rests").O(key);
        var arms = new Dictionary<string, Arm>();
        foreach (string side in Sides.Keys)
            if (Steps.ContainsKey((key, side)) || rests.S(side, "row") is "lap" or "hang" or "auto" || Riding(key, side, frame).Name != null)
                arms[side] = Arm(key, side, frame);
        return arms;
    }

    /// List props held by each hand and those on the way to or from its grip.
    public IEnumerable<(string Name, string Side)> Grasps(string key, int frame)
    {
        foreach (string side in Sides.Keys)
        {
            var found = new SortedSet<string>(StringComparer.Ordinal);
            if (Riding(key, side, frame).Name is string ridden) found.Add(ridden);
            var steps = StepsFor(key, side);
            for (int i = 0; i < steps.Count; i++)
                if (Begins(steps[i]) <= frame && (i + 1 == steps.Count || frame < Lands(steps[i + 1]))
                    && Thing(steps[i].Key) is string name)
                    found.Add(name);
            foreach (string name in found) yield return (name, side);
        }
    }

    public bool Steady(string key, string side, string name, int frame)
    {
        if (Riding(key, side, frame).Name == name && Riding(key, side, frame - 1).Name == name) return true;
        var steps = StepsFor(key, side);
        for (int i = 0; i < steps.Count; i++)
            if (steps[i].Key != null && Lands(steps[i]) < frame && (i + 1 == steps.Count || frame < Begins(steps[i + 1]))
                && Thing(steps[i].Key) == name)
                return true;
        return false;
    }
}

public static partial class Business
{
    /// Carry fingertips over the object and swing the wrist around the actor's body.
    public static Arm Swing(Arm a, Arm b, double w, string side, double arc, Pose p, JsonObject? grip = null)
    {
        if (w >= 1) return b;
        int sign = Sides[side];
        var (fwd, palm) = Perform.Rig.HandFrame(side, sign);
        Mat from = Hands.HandTurn(side, a.Fwd, a.Palm), to = Hands.HandTurn(side, b.Fwd, b.Palm);
        Mat turned = Rotation.Slerp(from, to, w);
        var result = Arm.Lerp(a, b, w);
        result.Fwd = turned * fwd;
        result.Palm = turned * palm;
        if (grip != null)
        {
            Vec lead = Hands.ReachOf(side, grip.S("shape"), grip.S("point", "palm"));
            result.Wrist += ((1 - w) * from + w * to - turned) * lead;
        }
        double lift = arc * Math.Sin(Math.PI * w) * Math.Min(1, (b.Wrist - a.Wrist).Length / .25);
        Vec away = ((a.Wrist + b.Wrist) / 2 - p.P["root"]) * new Vec(1, 0, 1);
        double far = away.Length;
        double close = 1 - Ramp(far, .2, .36);
        Vec over = new Vec(0, .94, 0) + .34 * sign * p.R["root"].Col(0);
        result.Wrist += lift * ((1 - close) * over + 2 * close * away / Math.Max(far, 1e-6));
        return result;
    }
}
