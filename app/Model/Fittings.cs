using System.Text.Json.Serialization;
using static Gia.Cabin;
using static Gia.Model;

namespace Gia;

public sealed partial record Pose
{
    [JsonIgnore] public Vec[] Strap { get; set; } = [];
}

/// Live riders and fittings for the coupe.
public static class Fittings
{
    public const int Prop = -28;
    public static readonly Vec GlassUp = new Vec(0, .484, -.875).Unit;
    public static readonly Vec GlassOut = new Vec(0, .875, .484).Unit;

    /// Build a seated pose from car-space channels and place it in the world.
    public static Pose Ride(int frame, bool driver, Controls controls = default, Vec pos = default, Mat? rot = null,
                            IReadOnlyDictionary<string, double>? channels = null)
    {
        double x = driver ? Hip.X : -Hip.X;
        var row = Perform.Row(("x", x), ("y", Hip.Y), ("z", Hip.Z), ("bx", -13),
                              ("lx", x + .2), ("rx", x - .2), ("ly", .74), ("ry", .74), ("lz", .13), ("rz", .13));
        if (channels != null)
            foreach (var (name, value) in channels) row[Perform.Index[name]] = value;
        row[Perform.Index["seat"]] = 1;
        return InCar(Perform.Pose(row, frame), driver, controls, pos, rot);
    }

    /// Solve hands and feet before moving the skeleton from car space into the world.
    public static Pose InCar(Pose p, bool driver, Controls controls = default, Vec pos = default, Mat? rot = null)
    {
        Dictionary<string, Arm> arms = [];
        Dictionary<string, Foot> ankles = [];
        var wheel = controls.Rotation("steering") * Rx(Tilt);
        foreach (var (s, side) in Bones.Sides)
        {
            bool outside = (s > 0) == driver;
            double x = Hip.X * (driver ? 1 : -1) + s * (outside ? .101 : .138);
            ankles[side] = new(new Vec(x, Floor + Perform.Ankle, outside ? .534 : .586), Ry(s * 4), Rx(-90));
            if (driver)
            {
                Vec radial = wheel * new Vec(s * Math.Cos(.22), Math.Sin(.22), 0);
                Vec point = Hub + Radius * radial;
                Vec fingers = new Vec(0, .29, 1).Unit;
                arms[side] = Hands.Spec(point - fingers * .084 + radial * .037,
                    (s * .39, -1, -.39), fingers, -radial, "wheel");
            }
            else
            {
                arms[side] = Hands.Spec(p.P["root"] + new Vec(s * .173, .304, .279),
                    (s * .255, -1, -.39), (-s * .31, -.04, 1), -Y, "lap");
            }
        }
        Hands.Repose(p, arms, ankles);
        if (driver)
            foreach (var (side, arm) in arms)
            {
                double error = (p.P["wrist." + side] - arm.Wrist).Length;
                if (error > .001) throw new Failure($"wheel grip {side} out of reach by {error:F4} m");
            }
        Mat basis = rot ?? Mat.Identity;
        p.S = pos + basis * p.S;
        p.H = pos + basis * p.H;
        p.Origin = pos + basis * p.Origin;
        p.C = basis * p.C;
        p.Seat = basis * p.Seat;
        p.P = p.P.ToDictionary(pair => pair.Key, pair => pos + basis * pair.Value);
        p.R = p.R.ToDictionary(pair => pair.Key, pair => basis * pair.Value);
        return p;
    }

    /// Project a shoulder belt against the dressed chest and lead it back to the door pillar.
    public static void Belt(Mesh m, Pose p, int side, Vec pos = default, Mat? rot = null)
    {
        const int count = 17;
        Span<UV> xy = stackalloc UV[count];
        for (int i = 0; i < count; i++)
        {
            double y = i == count - 1 ? .01 : i * ((.01 - (-.345)) / (count - 1)) - .345;
            xy[i] = new(side * (.106 + .708 * y), y);
        }
        var z = Suit.CastOn(xy, p.Coat, p.ChestFaces);
        if (z.Count(double.IsFinite) <= count / 2) throw new Failure("The belt missed the dressed chest.");
        int first = Array.FindIndex(z, double.IsFinite);
        Array.Fill(z, z[first], 0, first);
        for (int i = first + 1; i < count; i++)
        {
            if (double.IsFinite(z[i])) continue;
            int start = i - 1;
            while (i < count && !double.IsFinite(z[i])) i++;
            double slope = i == count ? 0 : (z[i] - z[start]) / (i - start);
            for (int j = start + 1; j < i; j++) z[j] = z[start] + slope * (j - start);
        }
        Mat r = rot ?? Mat.Identity;
        var pts = p.Strap = new Vec[count + 4];
        pts[0] = pos + r * new Vec(.174 * side, .42, -.07);
        for (int i = 0; i < count; i++)
            pts[i + 1] = p.C.TransformRow(new(xy[i].U, xy[i].V, z[i] + .014)) + p.S;
        pts[^3] = pos + r * new Vec(side * .522, .975, -.21);
        pts[^2] = pos + r * new Vec(side * .54, .98, -.31);
        pts[^1] = pos + r * new Vec(side * .805, 1.067, -.52);

        ReadOnlySpan<(double Offset, double Width, string Tint)> threads =
            [(0, .026, "202335"), (-.022, .0011, "595056"), (.022, .0011, "524757")];
        for (int i = 1; i < pts.Length; i++)
            foreach (var (ofs, w, tint) in threads)
            {
                Vec Edge(double dx) => r * new Vec(side * (dx + ofs) * .83, -(dx + ofs) * .57, ofs != 0 ? .0008 : 0);
                Vec left = Edge(-w), right = Edge(w), a = pts[i - 1], b = pts[i];
                m.Quad([a + left, a + right, b + right, b + left], tint, "cloth", tile: (.5, 2), spec: 56);
            }
        m.Box(pts[0], (.052, .07, .065), "5e3937", "metal", spec: 57, rot: r);
        m.Box(pts[^1], (.06, .08, .08), "272939", spec: 42, rot: r);
    }

    /// Add a parking slip with a raised orange head and three grey lines.
    public static void Ticket(Mesh m, Vec origin, Vec up, Vec outward, double flutter = 0)
    {
        Vec side = up.Cross(outward).Unit;
        const double w = .115, h = .24;
        Vec Point(double u, double v)
        {
            double bend = flutter * .03 * Math.Pow(v / h, 2);
            return origin + side * u + up * v + outward * (.0015 + bend);
        }
        void Slip(double u0, double u1, double v0, double v1, string colour, double lift = 0)
        {
            Vec n = outward * lift;
            m.Quad([Point(u0, v0) + n, Point(u1, v0) + n, Point(u1, v1) + n, Point(u0, v1) + n],
                   colour, "flat", spec: Prop);
        }
        Slip(-w / 2, w / 2, -.03, .06, "fffdf2");
        Slip(-w / 2, w / 2, .06, .13, "fffdf2");
        Slip(-w / 2, w / 2, .13, h - .03, "fffdf2");
        Slip(-w / 2, w / 2, h - .075, h - .03, "f2792a", .0007);
        foreach (double v in new[] { .035, .07, .105 })
            Slip(-w / 2 + .014, w / 2 - .024, v, v + .011, "8c8478", .0007);
    }

    /// Find a point on the windscreen by distance across and up from its foot.
    public static Vec Glass(double x, double s = 0, double lift = 0) =>
        new Vec(x, .995 - .02 * x * x, .922 - .42 * x * x) + GlassUp * s + GlassOut * lift;

    /// Draw the parked wipers and an optional ticket under the kerb-side blade.
    public static void Wipers(Mesh m, bool withTicket = true, double flutter = 0)
    {
        Span<Vec> blade = stackalloc Vec[7];
        foreach (var (pivot, tip) in new[] { (.52, .03), (-.03, -.52) })
        {
            for (int i = 0; i < blade.Length; i++)
            {
                double x = i == 6 ? tip : pivot + i * ((tip - pivot) / 6);
                blade[i] = Glass(x, .045 + .012 * Math.Abs(x - pivot), .014);
            }
            m.Tube(blade, .006, "15161a", "flat", 5, spec: Prop);
            m.Tube([Glass(pivot + .02 * Math.Sign(pivot), -.012, .012), Glass((pivot + tip) / 2, .05, .024)],
                   .0045, "2b2d33", "metal", 5, spec: Prop);
        }
        if (withTicket) Ticket(m, Glass(-.33, .035, .006), GlassUp, GlassOut, flutter);
    }
}
