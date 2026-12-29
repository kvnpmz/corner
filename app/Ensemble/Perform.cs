using static Gia.Model;
using static Gia.Bones;

namespace Gia;

/// Turn a standard animation row into a standing or seated pose.
public static class Perform
{
    public static readonly string[] Columns = ("x y z bx by bz pitch yaw roll jaw fric round wide smile blink brow gazeX gazeY seat hips " +
        "lx ly lz rx ry rz lopen ropen lcurl rcurl walk step cradle load").Split(' ');
    public static readonly Dictionary<string, int> Index = Columns.Select((key, index) => (key, index)).ToDictionary(pair => pair.key, pair => pair.index);
    public const double Root = .554, Ankle = .092;
    static readonly double[] Spine = [.2, .4, .6, .8, 1];
    static readonly double[] Neck = [.3, .58, .84, 1];
    static readonly string[] SpineBones = ["spine05", "spine04", "spine03", "spine02", "spine01"];
    static readonly string[] NeckBones = ["neck01", "neck02", "neck03", "head"];
    static readonly Lazy<Rig> Skeleton = new(() => new Rig());
    public static Rig Rig => Skeleton.Value;

    public static Mat Rot(double x = 0, double y = 0, double z = 0) => Rotation.Euler(x, y, z);

    public static double[] Row(params (string Channel, double Value)[] values)
    {
        var row = new double[Columns.Length];
        row[Index["seat"]] = 1;
        row[Index["lcurl"]] = row[Index["rcurl"]] = .3;
        foreach (var (name, value) in values) row[Index[name]] = value;
        return row;
    }

    public static Mat Turned(double x, double y, double z)
    {
        var (sx, cx) = Math.SinCos(Rad(x));
        var (sy, cy) = Math.SinCos(Rad(y));
        var (sz, cz) = Math.SinCos(Rad(z));
        return new(cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx,
                   sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx,
                   -sy, cy * sx, cy * cx);
    }

    /// Recover XYZ angles on the branch nearest the previous head direction.
    public static Vec Angles(Mat r, Vec near)
    {
        double yaw = Math.Asin(Math.Clamp(-r[2, 0], -1, 1));
        var one = new Vec(Deg(Math.Atan2(r[2, 1], r[2, 2])), Deg(yaw), Deg(Math.Atan2(r[1, 0], r[0, 0])));
        var two = one * new Vec(1, -1, 1) + 180;
        Vec Close(Vec v) => new(Data.Near(v.X, near.X), Data.Near(v.Y, near.Y), Data.Near(v.Z, near.Z));
        static double Sum(Vec v) => Math.Abs(v.X) + Math.Abs(v.Y) + Math.Abs(v.Z);
        one = Close(one);
        two = Close(two);
        return Sum(one - near) <= Sum(two - near) ? one : two;
    }

    static void Segment(ref Vec at, ref Mat spin, Mat goal, string[] bones, double[] steps)
    {
        var first = spin;
        var step = first.T * goal;
        double angle = Math.Acos(Math.Clamp((step.Trace - 1) / 2, -1, 1));
        var axis = new Vec(step[2, 1] - step[1, 2], step[0, 2] - step[2, 0], step[1, 0] - step[0, 1]) /
            (2 * Math.Max(Math.Sin(angle), 1e-9));
        var skew = new Mat(0, -axis.Z, axis.Y, axis.Z, 0, -axis.X, -axis.Y, axis.X, 0);
        for (int i = 0; i < steps.Length; i++)
        {
            at += spin * Rig.Offset[bones[i]];
            spin = first * Rotation.Turn(skew, angle * steps[i]);
        }
    }

    /// Compute the head origin and head rotation directly without solving hands or legs.
    public static (Vec Origin, Mat Spin) Head(double[] row)
    {
        var at = new Vec(row[0], row[1], row[2]);
        var spin = Turned(0, row[19], 0);
        Segment(ref at, ref spin, Turned(row[3], row[4], row[5]), SpineBones, Spine);
        Segment(ref at, ref spin, Turned(row[6], row[7], row[8]), NeckBones, Neck);
        return (at - spin * Rig.Head["head"], spin);
    }

    public static Vec Shoulder(double[] row, string side)
    {
        var at = new Vec(row[0], row[1], row[2]);
        var spin = Turned(0, row[19], 0);
        var chest = Turned(row[3], row[4], row[5]);
        Segment(ref at, ref spin, chest, SpineBones, Spine);
        return at + chest * (Rig.Offset["clavicle." + side] + Rig.Offset["shoulder01." + side] + Rig.Offset["upperarm01." + side]);
    }

    public static Vec[] Shoulders(double[][] rows, string side) => System.Array.ConvertAll(rows, row => Shoulder(row, side));

    /// Give each arm a resting wrist, hand axes and bend, using the seated and standing conventions.
    public static Arm Arm(double[] row, int s, string side, Vec origin, Mat chest)
    {
        int right = side == "R" ? 1 : 0;
        double opened = row[26 + right], curl = row[28 + right], seated = row[18], cradle = row[32], load = row[33];
        Vec wrist = new(row.AsSpan(20 + 3 * right, 3));
        Vec guide = Mix(new Vec(.55 * s, -1, -.6), new Vec(.48 * s, -1, .18), opened * (1 - seated));
        Vec finger = Mix(chest * new Vec(-.3 * s, -.10, .95), chest * new Vec(-.42 * s, .50, .76), opened).Unit;
        Vec palm = Mix(chest * new Vec(.08 * s, -1, -.08), chest * new Vec(-.80 * s, .42, -.30), opened).Unit;
        if (seated == 0)
        {
            double reach = Sat((wrist.Z - origin.Z - .125) * 4.5);
            finger = Mix(new Vec(-.08 * s, -1, .18), new Vec(-.25 * s, -.25, 1), reach).Unit;
            palm = Mix(new Vec(-s, 0, .03), new Vec(-.17 * s, -1, -.12), reach).Unit;
            if (opened != 0)
            {
                finger = Mix(finger, new Vec(-.23 * s, .92, -.22), opened).Unit;
                palm = Mix(palm, new Vec(-s, 0, -.12), opened).Unit;
            }
        }
        if (cradle != 0)
            finger = Mix(finger, s < 0 ? new Vec(.69, -.55, -.184) : new Vec(.6, -.65, .42), cradle).Unit;
        if (load != 0)
        {
            finger = Mix(finger, s < 0 ? new Vec(-s, .43, .41) : new Vec(-.32, .06, 1), load).Unit;
            palm = Mix(palm, new Vec(0, 1, -.1), load).Unit;
        }
        return new()
        {
            Wrist = wrist, Guide = Mix(chest * guide, new Vec(-.25, .12, -1), s > 0 ? cradle : 0),
            Fwd = finger, Palm = palm, Curl = Curls(curl), Spread = [-2, -1, 1, 2], Thumb = new(-10, 12, 8)
        };
    }

    internal static Vec[] Curls(double amount)
    {
        Vec Curl(int k) => new(k * amount, (k + 15) * amount, 21 * amount);
        return [Curl(29), Curl(37), Curl(42), Curl(49)];
    }

    /// Solve a complete animation frame on the fitted skeleton.
    public static Pose Pose(double[] row, int frame)
    {
        if (row.Length < Columns.Length) throw new ArgumentException("A performance row is missing channels.", nameof(row));
        double t = frame / 30.0;
        Vec origin = new(row[0], row[1], row[2]);
        Mat seat = Ry(row[19]), chest = Rot(row[3], row[4], row[5]), head = Rot(row[6], row[7], row[8]);
        Dictionary<string, Mat> world = new(40, StringComparer.Ordinal) { ["root"] = seat };
        Dictionary<string, Mat> local = new(30, StringComparer.Ordinal);
        var spine = Rotation.Slerp(seat, chest, Spine);
        var neck = Rotation.Slerp(chest, head, Neck);
        for (int i = 0; i < spine.Length; i++) world[SpineBones[i]] = spine[i];
        for (int i = 0; i < neck.Length; i++) world[NeckBones[i]] = neck[i];
        foreach (var (_, side) in Sides) world["clavicle." + side] = world["shoulder01." + side] = chest;
        var roots = Rig.Solve(world, origin: origin, rootsOnly: true).P;
        foreach (var (s, side) in Sides)
        {
            var ankle = origin + seat * new Vec(s * .139, 0, .45 - .035 * s);
            if (row[18] == 0)
            {
                ankle = seat * new Vec(s * .126, 0, .057 - .025 * s) + new Vec(origin.X, 0, 0);
                ankle = ankle with { Y = Math.Max(0, s * row[30]) * .08 };
                ankle += seat * new Vec(0, 0, s * row[31]) + new Vec(0, 0, origin.Z);
                ankle = Mix(ankle, origin + seat * new Vec(s * .096, -.341, .465 + .035 * s + .02 * Math.Sin(6 * t)), row[32]);
            }
            ankle = ankle with { Y = Ankle + (row[18] == 0 ? ankle.Y : 0) };
            Rig.Plant(world, roots, side, ankle, seat * Ry(s * 9));
            var bent = Arm(row, s, side, origin, chest);
            Rig.Reach(world, roots, side, bent.Wrist, bent.Guide);
            Rig.Hand(world, local, side, s, bent, t, false);
        }
        double talk = row[9] * (1 - .35 * row[10]), round = row[11];
        if (row[9] == 0 && row[18] == 0 && round > 0)
        {
            talk = .82 * round;
            round *= 2;
        }
        world["jaw"] = head * Rx(10 * talk);
        var (r, p) = Rig.Solve(world, local, origin);
        return new()
        {
            T = t, Frame = frame, Row = row, R = r, P = p, S = p["spine01"] + chest * new Vec(0, .133, .008), C = chest,
            H = p["head"] - r["head"] * Rig.Head["head"], Turn = .93, Rail = false, Sit = row[18],
            Blink = row[14], Smile = row[13], Brow = row[15], Gaze = row[16], Look = row[17], Talk = talk, Round = round,
            Wide = row[12], Origin = origin, Seat = seat
        };
    }
}
