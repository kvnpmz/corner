using System.Collections.Concurrent;
using static Gia.Bones;

namespace Gia;

public static class Hands
{
    public const double Scale = .84;
    public static Rig Rig => Perform.Rig;
    public static readonly IReadOnlyDictionary<string, (Vec[] Curl, Vec Thumb, double Oppose)> Shapes =
        new Dictionary<string, (Vec[], Vec, double)>(StringComparer.Ordinal)
        {
            ["rest"] = (Perform.Curls(.3), (-10, 12, 8), 0),
            ["loose"] = (Perform.Curls(.46), (-6, 14, 10), 6),
            ["flat"] = ([(3,5,3), (4,6,4), (5,7,4), (6,8,5)], (-12,8,4), 0),
            ["two"] = ([(5,7,4), (8,9,5), (84,94,58), (86,94,60)], (14,44,40), 58),
            ["pinch"] = ([(36,42,22), (42,46,24), (60,62,34), (66,66,36)], (4,22,18), 34),
            ["hold"] = ([(40,50,28), (44,52,30), (48,54,30), (52,56,32)], (-4,18,14), 12),
            ["cup"] = ([(24,30,18), (27,32,19), (30,34,20), (34,36,22)], (-14,10,8), 0),
            ["type"] = ([(21,30,19), (27,37,22), (32,36,20), (37,31,18)], (-19.34,4.15,6.07), 24.1),
            ["offer"] = ([(-13.73,38.48,41.18), (9.98,50.3,37.64), (32.72,44.41,31), (59.22,22.64,12.47)], (-40.21,25.91,18.28), 46.92),
            ["trigger"] = ([(-15,5,6), (47,61,33), (49,63,32), (51,61,34)], (-10,15,12), 0),
            ["wheel"] = ([(40,60,29), (47,61,33), (49,63,32), (51,61,34)], (-10,15,12), 0),
            ["lap"] = ([(10,15,9), (13,17,12), (16,19,13), (18,21,15)], (-10,15,12), 0),
            ["fist"] = ([(70,84,50), (74,86,52), (76,86,52), (78,86,54)], (16,30,26), 40),
            ["point"] = ([(4,6,4), (78,92,56), (82,94,58), (84,94,60)], (14,42,38), 52),
            ["slab"] = ([(1.4,2.1,1.26), (1.82,2.38,1.68), (2.24,2.66,1.82), (2.52,2.94,2.1)], (-10,15,12), 0)
        };
    public static readonly IReadOnlyDictionary<string, int[]> Points = new Dictionary<string, int[]>(StringComparer.Ordinal)
    {
        ["two"] = [2, 3], ["pinch"] = [1, 2, 3], ["index"] = [2], ["middle"] = [3],
        ["fingers"] = [2, 3, 4], ["thumb"] = [1], ["palm"] = []
    };

    static readonly ConcurrentDictionary<string, string[]> Branches = new();
    static readonly ConcurrentDictionary<(string Side, string Shape), BoundHand> Bound = new();
    static readonly ConcurrentDictionary<(string Side, string Shape), Vec[]> Skins = new();
    static readonly ConcurrentDictionary<(string Side, string Shape, string Point), Vec> Reaches = new();
    static readonly ConcurrentDictionary<string, (double[] Thumb, Face[] Faces)> HandMeshes = new();
    sealed record BoundHand(Dictionary<string, Mat> R, Dictionary<string, Vec> P, Vec Wrist, Mat Turn);

    public static string[] Below(string bone) => Branches.GetOrAdd(bone, static root =>
    {
        List<string> result = [];
        Stack<string> queue = new();
        void Add(string parent)
        {
            foreach (string name in Rig.Order)
                if (Rig.Parent[name] == parent) queue.Push(name);
        }
        Add(root);
        while (queue.TryPop(out string? child))
        {
            result.Add(child);
            Add(child);
        }
        return result.ToArray();
    });

    public static Arm Spec(Vec wrist, Vec guide, Vec fwd, Vec palm, string shape = "rest")
    {
        var (curl, thumb, oppose) = Shapes[shape];
        return new()
        {
            Wrist = wrist, Guide = guide, Fwd = fwd.Unit, Palm = palm.Unit,
            Curl = [.. curl], Thumb = thumb, Oppose = oppose,
            Spread = shape == "two" ? [-11, 8, 1, 2] : [-2, -1, 1, 2]
        };
    }

    public static void Fingers(Dictionary<string, Mat> world, Dictionary<string, Mat> local, string side, Arm arm, double t)
    {
        int s = Sign(side);
        Rig.Hand(world, local, side, s, arm, t, false);
        if (arm.Oppose == 0) return;
        var (fwd, palm) = Rig.HandFrame(side, s);
        string name = "finger1-1." + side;
        var thumb = (Rig.Head["finger1-2." + side] - Rig.Head[name]).Unit;
        var across = thumb - thumb.Dot(fwd) * fwd;
        double sense = across.Cross(palm).Dot(fwd) > 0 ? 1 : -1;
        local[name] = AxisAngle(fwd, Model.Rad(sense * arm.Oppose)) * local[name];
    }

    public static Mat HandTurn(string side, Vec fwd, Vec palm)
    {
        var (axis, normal) = Rig.HandFrame(side, Sign(side));
        Mat rest = Frame(normal, axis).T;
        fwd = fwd.Unit;
        palm -= palm.Dot(fwd) * fwd;
        return Frame(palm.Unit, fwd) * rest;
    }

    static BoundHand Bind(string side, string shape) => Bound.GetOrAdd((side, shape), static key =>
    {
        var (side, shape) = key;
        Dictionary<string, Mat> world = new() { ["lowerarm01." + side] = Mat.Identity }, local = new();
        var (fwd, palm) = Rig.HandFrame(side, Sign(side));
        Fingers(world, local, side, Spec(Vec.Zero, Vec.Zero, fwd, palm, shape), 0);
        world.Remove("lowerarm02." + side);
        var (r, p) = Rig.Solve(world, local);
        return new(r, p, p["wrist." + side], world["wrist." + side]);
    });

    /// Give the bind-space offset from the wrist to the centre of the requested contact points.
    public static Vec ReachOf(string side, string shape, string point) => Reaches.GetOrAdd((side, shape, point), static key =>
    {
        var (side, shape, point) = key;
        var (r, p, wrist, turn) = Bind(side, shape);
        Vec offset = default;
        if (point == "palm") offset = (p["finger3-1." + side] - wrist) * .6;
        else
        {
            var fingers = Points[point];
            foreach (var n in fingers) offset += Rig.Tip(r, p, $"finger{n}-3.{side}") - wrist;
            offset /= fingers.Length;
        }
        return turn.T * offset * Scale;
    });

    public static Vec[] SkinOf(string side, string shape) => Skins.GetOrAdd((side, shape), static key =>
    {
        var (side, shape) = key;
        var (r, p, wrist, turn) = Bind(side, shape);
        var rest = Rig.Hands[side + "xyz"].Vectors();
        var weights = new RigWeights(Rig.Hands[side + "weight"].Singles(), Rig.Names.Length);
        var skin = Rig.Skin(r, p, rest, weights).Points;
        for (int i = 0; i < skin.Length; i++) skin[i] = turn.T.TransformRow(skin[i] - wrist) * Scale;
        return skin;
    });

    /// Find how far the drawn hand extends from the palm towards a flat or rounded surface.
    public static double Flesh(string side, string shape, Vec fwd, Vec palm, Vec into, bool round = false)
    {
        Vec way = HandTurn(side, fwd, palm).T * into;
        var start = ReachOf(side, shape, "palm");
        double depth = double.NegativeInfinity;
        foreach (var point in SkinOf(side, shape))
        {
            Vec skin = point - start;
            double deep = skin.Dot(way);
            if (!round || (skin - deep * way).Length < .02) depth = Math.Max(depth, deep);
        }
        if (double.IsNegativeInfinity(depth)) throw new InvalidDataException("No palm points meet the rounded surface.");
        return depth;
    }

    public static Arm Touching(string side, Vec target, Vec guide, Vec fwd, Vec palm, string shape, string point) =>
        Spec(target - HandTurn(side, fwd, palm) * ReachOf(side, shape, point), guide, fwd, palm, shape);

    /// Mix weighted arm poses, adding a wrist arc through the middle of each move.
    public static Arm Blend(Arm basis, params (double Weight, Arm Spec, Vec Arc)[] moves)
    {
        double total = moves.Sum(m => Math.Max(0, m.Weight));
        if (total <= 1e-6) return basis with { };
        double scale = 1 / Math.Max(1, total), rest = 1 - Math.Min(1, total);
        Arm result = new() { Curl = new Vec[basis.Curl.Length], Spread = new double[basis.Spread.Length] };
        void Add(Arm arm, double w)
        {
            result.Wrist += w * arm.Wrist;
            result.Guide += w * arm.Guide;
            result.Fwd += w * arm.Fwd;
            result.Palm += w * arm.Palm;
            result.Thumb += w * arm.Thumb;
            result.Oppose += w * arm.Oppose;
            for (int i = 0; i < result.Curl.Length; i++) result.Curl[i] += w * arm.Curl[i];
            for (int i = 0; i < result.Spread.Length; i++) result.Spread[i] += w * arm.Spread[i];
        }
        foreach (var (weight, spec, _) in moves) Add(spec, Math.Max(0, weight) * scale);
        Add(basis, rest);
        foreach (var (weight, _, arc) in moves)
            if (weight is > 0 and < 1) result.Wrist += arc * Math.Sin(Math.PI * weight);
        return result;
    }

    public static Arm Blend(Arm basis, params (double Weight, Arm Spec)[] moves) =>
        Blend(basis, System.Array.ConvertAll(moves, m => (m.Weight, m.Spec, Vec.Zero)));

    /// Solve changed arms, feet and jaw while leaving all other bone rotations alone.
    public static Pose Repose(Pose p, Dictionary<string, Arm>? arms = null, Dictionary<string, Foot>? ankles = null, double? jaw = null)
    {
        var world = new Dictionary<string, Mat>(p.R);
        Dictionary<string, Mat> local = new();
        if (arms != null)
            foreach (var (side, arm) in arms)
            {
                foreach (var bone in Below("wrist." + side)) world.Remove(bone);
                Rig.Reach(world, p.P, side, arm.Wrist, arm.Guide);
                Fingers(world, local, side, arm, p.T);
            }
        if (ankles != null)
            foreach (var (side, foot) in ankles)
            {
                foreach (var bone in Below("foot." + side)) world.Remove(bone);
                var keep = world["root"];
                if (foot.Pole.HasValue) world["root"] = foot.Pole.Value;
                Rig.Plant(world, p.P, side, foot.Ankle, foot.Toe);
                world["root"] = keep;
            }
        if (jaw.HasValue)
        {
            foreach (var bone in Below("jaw")) world.Remove(bone);
            world["jaw"] = p.R["head"] * Model.Rx(10 * jaw.Value);
            p.Talk = jaw.Value;
        }
        (p.R, p.P) = Rig.Solve(world, local, p.P["root"]);
        return p;
    }

    public static Vec Drawn(Pose p, string side, Vec point) => Motion.Mix(p.P["wrist." + side], point, Scale);

    public static Vec Grip(Pose p, string side, int[]? fingers = null)
    {
        fingers ??= Points["pinch"];
        Vec total = default;
        foreach (int n in fingers) total += Drawn(p, side, Rig.Tip(p.R, p.P, $"finger{n}-3.{side}"));
        return total / fingers.Length;
    }

    public static (Vec Fwd, Vec Palm) HandAxes(Pose p, string side)
    {
        var (fwd, palm) = Rig.HandFrame(side, Sign(side));
        Mat turn = p.R["wrist." + side];
        return (turn * fwd, turn * palm);
    }

    public static Pose Body(IReadOnlyDictionary<string, double> channels, int frame) =>
        Perform.Pose(Perform.Columns.Select(name => channels[name]).ToArray(), frame) with { Channels = channels };

    public static Arm Settled(Pose p, string side) =>
        Perform.Arm(p.Row, Sign(side), side, new Vec(p.Row.AsSpan(0, 3)), p.C);

    public static Arm Thigh(Pose p, int s, string shape = "rest", double across = .17,
        double up = .118, double fore = .25, double elbow = .55) =>
        Spec(p.Origin + p.Seat * new Vec(s * across, up, fore), p.C * new Vec(elbow * s, -1, -.6),
            p.Seat * new Vec(-.30 * s, -.10, .95), p.Seat * new Vec(.08 * s, -1, -.08), shape);

    public static Arm Hang(Pose p, int s, string shape = "loose") =>
        Spec((p.Origin with { Y = 0 }) + p.Seat * new Vec(s * .238, .835, .045), p.C * new Vec(.55 * s, -1, -.6),
            p.Seat * new Vec(-.06 * s, -1, .16), p.Seat * new Vec(-s, 0, .03), shape);

    public static (double[] Thumb, Face[] Faces) HandData(string side) => HandMeshes.GetOrAdd(side, static s =>
    {
        float[] weights = Rig.Hands[s + "weight"].Singles();
        double[] thumb = new double[weights.Length / Rig.Names.Length];
        int[] indices = [Rig.Index["finger1-1." + s], Rig.Index["finger1-2." + s], Rig.Index["finger1-3." + s]];
        for (int i = 0; i < thumb.Length; i++)
        {
            int offset = i * Rig.Names.Length;
            thumb[i] = weights[offset + indices[0]] + weights[offset + indices[1]] + weights[offset + indices[2]];
        }
        return (thumb, Rig.Hands[s + "faces"].Faces());
    });

    /// Push a two-dimensional section of the posed hand clear of a cylinder.
    public static void Wrap(Span<UV> q, ReadOnlySpan<Face> faces, double radius)
    {
        var push = new UV[q.Length];
        var counts = new int[q.Length];
        for (int pass = 0; pass < 4; pass++)
        {
            System.Array.Clear(push);
            System.Array.Clear(counts);
            bool any = false;
            foreach (var face in faces)
            {
                var center = (q[face[0]] + q[face[1]] + q[face[2]]) * (1.0 / 3);
                var direction = center * (1 / (Math.Sqrt(center.U * center.U + center.V * center.V) + 1e-12));
                for (int i = 0; i < 3; i++)
                {
                    int k = face[i];
                    double d = radius - (direction.U * q[k].U + direction.V * q[k].V);
                    if (d <= 0) continue;
                    push[k] += d * direction;
                    counts[k]++;
                    any = true;
                }
            }
            if (!any) return;
            for (int i = 0; i < q.Length; i++) q[i] += push[i] * (1.0 / Math.Max(1, counts[i]));
        }
    }
}
