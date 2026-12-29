using System.Collections.Concurrent;
using static Gia.Bones;

namespace Gia;

/// The fitted skeleton, its rest pose and the weights of the two hands.
public sealed class Rig
{
    public string[] Order { get; }
    public string[] Names { get; }
    public Dictionary<string, int> Index { get; } = new(StringComparer.Ordinal);
    public Dictionary<string, string?> Parent { get; } = new(StringComparer.Ordinal);
    public Dictionary<string, Vec> Head { get; } = new(StringComparer.Ordinal);
    public Dictionary<string, Vec> Tail { get; } = new(StringComparer.Ordinal);
    public Dictionary<string, Vec> Offset { get; } = new(StringComparer.Ordinal);
    public Vec[] Bind { get; }
    public string[] LimbRoots { get; }
    public Dictionary<string, Vec[]> Mouth { get; } = new(StringComparer.Ordinal);
    public Npz Hands { get; }
    readonly ConcurrentDictionary<(string Side, double A, double B, double C, double D), Fingers> fingers = new();
    sealed record Fingers(Mat Rest, string[] Names, Mat[] Axes, Mat[] Fans);

    public Rig(string? folder = null)
    {
        folder ??= Bones.Cast;
        var data = new Npz(Path.Combine(folder, "skeleton.npz"));
        Order = data["bones"].Strings();
        Names = data["names"].Strings();
        var parents = data["parent"].Strings();
        var heads = data["heads"].Vectors();
        var tails = data["tails"].Vectors();
        if (Order.Length != parents.Length || Order.Length != heads.Length || Order.Length != tails.Length)
            throw new InvalidDataException("The skeleton has inconsistent bind arrays.");
        for (int i = 0; i < Names.Length; i++) Index.Add(Names[i], i);
        for (int i = 0; i < Order.Length; i++)
        {
            string b = Order[i], p = parents[i];
            Parent.Add(b, p.Length == 0 ? null : p);
            if (p.Length > 0)
            {
                if (!Head.TryGetValue(p, out var basePoint)) throw new InvalidDataException($"Missing parent {p} of {b}.");
                Offset.Add(b, heads[i] - basePoint);
            }
            Head.Add(b, heads[i]);
            Tail.Add(b, tails[i]);
        }
        Bind = Names.Select(n => Head[n]).ToArray();
        HashSet<string> roots = new(StringComparer.Ordinal);
        foreach (var (_, side) in Sides)
            foreach (string name in new[] { "upperleg01", "upperarm01" })
                for (string? bone = name + "." + side; bone != null; bone = Parent[bone])
                    roots.Add(bone);
        LimbRoots = Order.Where(roots.Contains).ToArray();
        foreach (string name in new[] { "open", "parling", "pursing", "part-later" })
            Mouth.Add(name, data[name].Vectors());
        Hands = new Npz(Path.Combine(folder, "hands.npz"));
    }

    /// Apply world rotations before local offsets, evaluating each parent before its children.
    public (Dictionary<string, Mat> R, Dictionary<string, Vec> P) Solve(
        IReadOnlyDictionary<string, Mat>? world = null, IReadOnlyDictionary<string, Mat>? local = null,
        Vec? origin = null, bool rootsOnly = false)
    {
        var bones = rootsOnly ? LimbRoots : Order;
        var r = new Dictionary<string, Mat>(bones.Length, StringComparer.Ordinal);
        var p = new Dictionary<string, Vec>(bones.Length, StringComparer.Ordinal);
        foreach (string bone in bones)
        {
            string? parent = Parent[bone];
            Mat previous = parent == null ? Mat.Identity : r[parent];
            p.Add(bone, parent == null ? origin ?? Head[bone] : p[parent] + previous * Offset[bone]);
            if (world != null && world.TryGetValue(bone, out var turn)) r.Add(bone, turn);
            else if (local != null && local.TryGetValue(bone, out turn)) r.Add(bone, parent == null ? turn : previous * turn);
            else r.Add(bone, previous);
        }
        return (r, p);
    }

    public Vec Tip(IReadOnlyDictionary<string, Mat> r, IReadOnlyDictionary<string, Vec> p, string bone) =>
        p[bone] + r[bone] * (Tail[bone] - Head[bone]);

    public float[] Matrices(IReadOnlyDictionary<string, Mat> r, IReadOnlyDictionary<string, Vec> p)
    {
        var matrix = new float[Names.Length * 12];
        int dest = 0;
        for (int i = 0; i < Names.Length; i++)
        {
            var spin = r[Names[i]];
            Vec delta = p[Names[i]] - spin * Bind[i];
            for (int j = 0; j < 3; j++)
            {
                var row = spin.Row(j);
                matrix[dest++] = (float)row.X;
                matrix[dest++] = (float)row.Y;
                matrix[dest++] = (float)row.Z;
                matrix[dest++] = (float)delta[j];
            }
        }
        return matrix;
    }

    /// Blend each vertex's attached bone matrices at single precision before applying them to the double-precision skin.
    public (Vec[] Points, Mat[] Rotations) Skin(
        IReadOnlyDictionary<string, Mat> r, IReadOnlyDictionary<string, Vec> p,
        ReadOnlySpan<Vec> rest, RigWeights weights, float[]? matrices = null)
    {
        matrices ??= Matrices(r, p);
        if (weights.Rows != rest.Length || weights.Columns != Names.Length || matrices.Length != Names.Length * 12)
            throw new ArgumentException("The skin and the skeleton do not match.");
        var points = new Vec[rest.Length];
        var rotations = new Mat[rest.Length];
        Span<float> blend = stackalloc float[12];
        Span<float> odd = stackalloc float[8];
        int block = rest.Length / 12 * 12;
        int splitEnd = rest.Length - block >= 8 ? block + 8 : block;
        int paired = weights.Columns / 8 * 8;
        for (int i = 0; i < rest.Length; i++)
        {
            blend.Clear();
            bool split = i >= block && i < splitEnd;
            if (split) odd.Clear();
            for (int j = weights.Start[i]; j < weights.Start[i + 1]; j++)
            {
                int bone = weights.Bone[j], offset = 12 * bone;
                float w = weights.Amount[j];
                int k = 0;
                if (split && bone < paired && (bone & 1) != 0)
                    for (; k < 8; k++) odd[k] = MathF.FusedMultiplyAdd(w, matrices[offset + k], odd[k]);
                for (; k < blend.Length; k++) blend[k] = MathF.FusedMultiplyAdd(w, matrices[offset + k], blend[k]);
            }
            if (split)
                for (int k = 0; k < 8; k++) blend[k] += odd[k];
            var spin = new Mat(blend[0], blend[1], blend[2], blend[4], blend[5], blend[6], blend[8], blend[9], blend[10]);
            var v = rest[i];
            points[i] = new(spin.R0.Dot(v) + blend[3], spin.R1.Dot(v) + blend[7], spin.R2.Dot(v) + blend[11]);
            rotations[i] = spin;
        }
        return (points, rotations);
    }

    /// Solve a two-link leg with the knee pole in front of the hips.
    public void Plant(Dictionary<string, Mat> world, IReadOnlyDictionary<string, Vec> p, string side, Vec ankle, Mat toe)
    {
        string a = "upperleg01." + side, b = "lowerleg01." + side, c = "foot." + side;
        Vec femur = Head[b] - Head[a], shin = Head[c] - Head[b];
        Vec hip = p[a], line = ankle - hip;
        double d = line.Length, x = (femur.LengthSquared - shin.LengthSquared + d * d) / (2 * d);
        Vec forward = world["root"] * Vec.UnitZ;
        Vec pole = (forward - line.Unit * forward.Dot(line.Unit)).Unit;
        Vec knee = hip + x * line.Unit + Math.Sqrt(Math.Max(0, femur.LengthSquared - x * x)) * pole;
        world[a] = world["upperleg02." + side] = RotBetween(femur, knee - hip);
        world[b] = world["lowerleg02." + side] = RotBetween(shin, ankle - knee);
        world[c] = toe;
    }

    /// Swing the elbow towards its guide and clamp the wrist to the arm's reachable range.
    public (Vec Elbow, Vec Wrist) Reach(Dictionary<string, Mat> world, IReadOnlyDictionary<string, Vec> p,
        string side, Vec wrist, Vec guide)
    {
        string up = "upperarm01." + side, lo = "lowerarm01." + side, wr = "wrist." + side;
        Vec shoulder = p[up];
        double l1 = (Head[lo] - Head[up]).Length, l2 = (Head[wr] - Head[lo]).Length;
        Vec axis = (wrist - shoulder).Unit;
        double dist = Math.Clamp((wrist - shoulder).Length, Math.Abs(l1 - l2) + .001, l1 + l2 - .001);
        double x = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist);
        Vec pole = (guide - axis.Dot(guide) * axis).Unit;
        Vec elbow = shoulder + x * axis + pole * Math.Sqrt(Math.Max(0, l1 * l1 - x * x));
        Vec target = shoulder + dist * axis;
        world[up] = world["upperarm02." + side] = RotBetween(Head[lo] - Head[up], (elbow - shoulder).Unit);
        world[lo] = world["lowerarm02." + side] = RotBetween(Head[wr] - Head[lo], (target - elbow).Unit);
        return (elbow, target);
    }

    public (Vec Fwd, Vec Palm) HandFrame(string side, int s)
    {
        var fwd = Head["finger3-1." + side] - Head["wrist." + side];
        fwd /= fwd.Length;
        var across = Head["finger5-1." + side] - Head["finger2-1." + side];
        var palm = s * across.Cross(fwd);
        palm -= palm.Dot(fwd) * fwd;
        return (fwd, palm / palm.Length);
    }

    Fingers FitFingers(string side, int s, double[] spread)
    {
        var key = (side, spread[0], spread[1], spread[2], spread[3]);
        if (fingers.TryGetValue(key, out var cached)) return cached;
        var (fwd, palm) = HandFrame(side, s);
        var names = new string[15];
        var axes = new Mat[15];
        var fans = new Mat[4];
        for (int i = 0; i < 5; i++)
        {
            int finger = i < 4 ? i + 2 : 1;
            for (int j = 0; j < 3; j++) names[i * 3 + j] = $"finger{finger}-{j + 1}.{side}";
            var d = Head[names[i * 3 + 1]] - Head[names[i * 3]];
            var axis = (d / d.Length).Cross(palm);
            var skew = Rotation.Skew(axis / axis.Length);
            for (int j = 0; j < 3; j++) axes[i * 3 + j] = skew;
            if (i < 4) fans[i] = AxisAngle(palm, Model.Rad(spread[i] * s));
        }
        var fit = new Fingers(Frame(palm, fwd).T, names, axes, fans);
        if (fingers.Count >= 8) fingers.Clear();
        fingers.TryAdd(key, fit);
        return fit;
    }

    /// Turn the forearm and wrist and apply the three joint angles of each digit.
    public void Hand(Dictionary<string, Mat> world, Dictionary<string, Mat> local, string side,
        int s, Arm spec, double t, bool? ripple = null)
    {
        var fit = FitFingers(side, s, spec.Spread);
        Vec fwd = spec.Fwd / spec.Fwd.Length;
        Vec palm = spec.Palm - spec.Palm.Dot(fwd) * fwd;
        palm /= palm.Length;
        Mat hand = Frame(palm, fwd) * fit.Rest;
        string lower = "lowerarm01." + side, wrist = "wrist." + side;
        Mat forearm = world[lower];
        var f = forearm * (Head[wrist] - Head[lower]);
        f /= f.Length;
        double twist = TwistAbout(hand * forearm.T, f);
        world[lower] = AxisAngle(f, .45 * twist) * forearm;
        world["lowerarm02." + side] = AxisAngle(f, .9 * twist) * forearm;
        world[wrist] = hand;
        for (int i = 0; i < 5; i++)
        {
            var flex = i == 4 ? spec.Thumb : spec.Curl[i];
            if (i < 4 && (ripple ?? s > 0))
            {
                int k = 3 - i;
                double lift = 7 * Gauss((t - 2.44 - k * .105) / .28) + 1.7 * Math.Sin(t * 3 + k * .8);
                lift += 10 * Math.Pow(k / 3.0, 4) * Gauss((t - 4.08) / .15);
                flex -= new Vec(lift, .4 * lift, 0);
            }
            for (int j = 0; j < 3; j++)
            {
                int index = i * 3 + j;
                Mat turn = Rotation.Turn(fit.Axes[index], Model.Rad(flex[j]));
                local[fit.Names[index]] = i < 4 && j == 0 ? fit.Fans[i] * turn : turn;
            }
        }
    }
}
