using static Gia.Model;
using static Gia.Shell;

namespace Gia;

public static partial class Cabin
{
    public const string Hide = "693b31", Saddle = "a16648", Cord = "db9d69", Dark = "38232a";
    public const string Black = "211c26", Wood = "9b5035";

    static CarMaterial Leather(string colour) => new(colour, "cloth", 56);

    static void Pipe(Mesh m, ReadOnlySpan<Vec> pts, double radius = .004, string colour = Cord, bool cap = true) =>
        m.Tube(pts, radius, colour, "grain", 6, spec: 57, cap: cap);

    /// Build a leather cushion with a squared profile and optional welt.
    public static void Pad(Mesh m, Vec center, Vec size, string colour, double tilt = 0, bool piping = false, double power = .43)
    {
        var (w, h, d) = size * .5;
        using var position = m.At(center, Rx(tilt));
        ReadOnlySpan<UV> levels = [(-1, 0), (-.99, .83), (-.79, .974), (-.53, 1), (.5, 1), (.82, .978), (.99, .85), (1, 0)];
        Span<Profile> profile = stackalloc Profile[levels.Length];
        for (int i = 0; i < levels.Length; i++)
        {
            var (y, s) = levels[i];
            profile[i] = new(h * y, w * s, d * s);
        }
        m.Lathe(O, profile, colour, "cloth", 16, .71, 56, (2, 1), power: power);
        if (piping)
        {
            double Rounded(double x) => Math.Sign(x) * Math.Pow(Math.Abs(x), power);
            var points = Steps(0, 2 * Math.PI, 17).Select(a =>
                new Vec(Rounded(Math.Sin(a)) * w * .976, h * .82, Rounded(Math.Cos(a)) * d * .976)).ToArray();
            Pipe(m, points, .0036, cap: false);
        }
    }

    public static void Seat(Mesh m, double x)
    {
        Pad(m, (x, .252, -.067), (.525, .087, .541), Hide, piping: true);
        Pad(m, (x, .292, -.072), (.347, .042, .5), Saddle);
        Pad(m, (x, .635, -.471), (.515, .702, .137), Hide, -12, true);
        Pad(m, (x, .636, -.414), (.356, .578, .055), Saddle, -12);
        foreach (int s in new[] { -1, 1 })
        {
            Pad(m, (x + s * .218, .293, -.059), (.091, .114, .49), "814232", -4, true);
            Pad(m, (x + s * .213, .613, -.422), (.105, .609, .143), "874732", -12, true);
            Material("chrome").Tube(m, [(x + s * .09, .935, -.542), (x + s * .09, 1.091, -.556)], .009);
        }
        for (int i = 0; i < 8; i++)
        {
            double v = .424 + i * ((.424 + .068) - .424);
            double z = -.384 - (v - .636) * .212;
            Pipe(m, [(x - .161, v, z - .008), (x, v, z), (x + .161, v, z - .008)], .003, "633327");
        }
        Pad(m, (x, 1.08, -.543), (.32, .187, .133), "904f38", -6, true);
        Pad(m, (x, 1.08, -.484), (.241, .133, .032), Saddle, -6);
    }

    public static void DoorCard(Mesh m, int side)
    {
        UV[] contour = [(-.47, .944), (-.414, .438), (-.344, .353), (.514, .353), (.575, .42), (.577, .924)];
        Vec[] inside = contour.Select(p => new Vec(side * .799, p.V, p.U)).ToArray();
        Vec[] back = inside.Select(p => p + side * .054 * X).ToArray();
        Vec center = inside.Aggregate((a, b) => a + b) / inside.Length;
        Vec reverse = back.Aggregate((a, b) => a + b) / back.Length;
        for (int i = 0; i < inside.Length; i++)
        {
            int j = i == 0 ? inside.Length - 1 : i - 1;
            Leather(Dark).Quad(m, [inside[i], inside[j], back[j], back[i]]);
            Leather(Hide).Quad(m, [inside[i], inside[j], center, center]);
            Leather(Dark).Quad(m, [back[j], back[i], reverse, reverse]);
        }
        Pad(m, (side * .791, .658, .066), (.044, .384, .832), "874832");
        Pad(m, (side * .79, .886, .055), (.06, .095, .985), Dark);
        m.Box((side * .762, .819, .071), (.021, .054, .833), Wood, "elm", 3, 59);
        foreach (double y in new[] { .788, .85 })
            Pipe(m, [(side * .75, y, -.348), (side * .75, y, .485)]);
        Pad(m, (side * .755, .569, .023), (.082, .076, .643), Hide, piping: true);
        Leather(Dark).Tube(m, [(side * .737, .573, .218), (side * .719, .63, .172),
            (side * .728, .774, .082), (side * .77, .788, .068)], .021);
        Material("trim").Box(m, (side * .749, .737, .312), (.047, .054, .151));
        Material("chrome").Box(m, (side * .719, .742, .312), (.016, .021, .111));
        using var at = m.At((side * .785, .487, .386), Rz(90 * side));
        Material("trim").Lathe(m, O, [(0, .082), (.014, .078), (.014, 0)], 14);
        for (int i = -3; i <= 3; i++)
            Material("disc").Box(m, (0, .016, i * .016), (.116 - .007 * Math.Abs(i), .004, .004));
    }

    public static void Helm(Mesh m)
    {
        using var at = m.At(Hub, Rx(Tilt));
        Vec[] path = Steps(0, Math.Tau, 33).Select(a => Radius * new Vec(Math.Cos(a), Math.Sin(a), 0)).ToArray();
        Leather("33232a").Tube(m, path, .016, soft: .78, cap: false, tile: (1, 4));
        foreach (int angle in new[] { 7, 173, -90 })
        {
            using var spoke = m.At(O, Rz(angle));
            Material("chrome").Box(m, (.098, 0, 0), (.14, .037, .018));
            Leather(Dark).Box(m, (.102, 0, -.009), (.127, .026, .008));
        }
        Pad(m, O, (.161, .109, .068), Dark);
        Material("gold").Ball(m, (0, 0, -.036), (.023, .023, .007));
    }

    public static void Dashboard(Mesh m)
    {
        Pad(m, (0, .818, .677), (1.469, .225, .343), Dark);
        Pad(m, (0, .905, .705), (1.396, .054, .304), "512e2a");
        m.Box((0, .825, .496), (1.47, .071, .032), Wood, "elm", 2.4, 59);
        foreach (double y in new[] { .78, .866 }) Pipe(m, [(-.717, y, .489), (.717, y, .489)]);
        Vec shaft = Rx(Tilt) * Z;
        Leather(Black).Tube(m, [Hub + shaft * .035, Hub + shaft * .236], .044);
        Pad(m, (SeatX, .915, .555), (.465, .182, .206), Black);
        foreach (var (x, r) in new[] { (SeatX, .068), (SeatX - .126, .05), (SeatX + .126, .05) })
        {
            using var dial = m.At((x, .918, .453), Rx(-90));
            Material("chrome").Lathe(m, O, [(0, r), (.008, r), (.008, r * .91)], 16);
            Material("cavity").Lathe(m, O, [(.007, r), (.007, 0)], 16);
            for (int a = -116; a < 125; a += 24)
            {
                using var tick = m.At(O, Ry(a));
                m.Box((0, .009, r * .76), (.004, .002, .011), "f9d290", "flat", spec: 58);
            }
            using var needle = m.At(O, Ry(x == SeatX ? -43 : 17));
            m.Box((0, .011, r * .32), (.004, .002, r * .82), "ff4b2b", "flat", spec: 58);
        }
        foreach (double x in new[] { -.633, -.079, .067, .662 })
        {
            Material("trim").Box(m, (x, .865, .469), (.132, .091, .026));
            for (int j = -2; j <= 2; j++)
                Material("disc").Box(m, (x, .865 + j * .015, .451), (.112, .004, .013));
        }
        Leather(Dark).Box(m, (0, .607, .569), (.242, .38, .21));
        Material("trim").Box(m, (0, .739, .45), (.227, .092, .055));
        m.Box((0, .746, .421), (.125, .039, .006), "4e9388", "flat", spec: 58);
        foreach (int k in new[] { -1, 1 })
        {
            Material("chrome").Ball(m, (k * .088, .744, .419), (.015, .015, .012), 8);
            for (int i = 0; i < 3; i++)
                Material("disc").Box(m, (k * (.021 + .037 * i), .664, .451), (.028, .012, .04));
        }
        Pad(m, (0, .349, .074), (.182, .288, .869), Dark);
        m.Box((0, .494, .154), (.154, .018, .353), Wood, "elm", 3, 59);
        Material("chrome").Tube(m, [(0, .502, .163), (0, .643, .11)], [.029, .014]);
        Leather(Black).Ball(m, (0, .648, .108), (.038, .036, .044));
        Pad(m, (0, .477, -.213), (.191, .079, .312), Hide, piping: true);
    }

    /// Assemble the brown cabin, with the door cards separate for their shared hinges.
    public static Dictionary<string, Mesh> Build()
    {
        Dictionary<string, Mesh> parts = [];
        var m = parts["tub"] = new();
        Leather(Dark).Box(m, (0, Floor - .01, -.054), (1.56, .02, 1.628));
        Leather(Dark).Box(m, (0, Floor - .01, .805), (1.08, .02, .09));
        Leather(Black).Box(m, (0, .485, .849), (1.03, .586, .046));
        foreach (var (s, key) in Bones.Sides)
        {
            Seat(parts["seat_" + key] = new(), s * SeatX);
            DoorCard(parts["card_" + key] = new(), s);
            Leather(Dark).Box(m, (s * .776, .269, .022), (.175, .118, 1.39));
            Material("chrome").Box(m, (s * .801, .326, .04), (.057, .011, .851));
            Leather(Hide).Box(m, (s * .762, .585, -.655), (.134, .747, .335));
            Leather(Dark).Box(m, (s * .746, .545, .684), (.102, .667, .131));
            Pipe(m, [(s * .712, .923, .609), (s * .614, 1.25, .185), (s * .63, 1.291, -.4),
                (s * .648, 1.247, -.637), (s * .699, .993, -1.147)], .029, Dark);
        }
        var shelf = parts["shelf"] = new();
        Pad(shelf, (0, .642, -.817), (1.37, .611, .124), Hide, -9);
        Pad(shelf, (0, .931, -1.01), (1.453, .071, .45), Saddle);
        Leather(Dark).Box(shelf, (0, .843, -1.608), (1.195, .036, .856));
        foreach (int s in new[] { -1, 1 })
        {
            Leather(Black).Box(shelf, (s * .585, .898, -1.595), (.046, .116, .875));
            Material("trim").Ball(shelf, (s * .419, .969, -1.04), (.109, .019, .087), 12);
        }
        Leather(Black).Box(shelf, (0, .887, -2.022), (1.166, .119, .037));
        foreach (int s in new[] { -1, 1 })
        {
            Leather(Dark).Box(shelf, (s * .685, .88, -1.658), (.186, .181, .046));
            Leather(Dark).Box(shelf, (s * .601, .912, -1.477), (.036, .145, .619));
        }
        var roof = parts["headliner"] = new();
        UV[] ribs = [(-.774, 1.338), (-.562, 1.387), (-.2, 1.417), (.015, 1.409), (.228, 1.363)];
        double[] widths = [-.643, -.46, 0, .46, .643];
        static Vec Point(double x, UV rib) => new(x, rib.V - .023 - .153 * x * x, rib.U);
        for (int i = 1; i < ribs.Length; i++)
            for (int j = 1; j < widths.Length; j++)
            {
                double x = widths[j - 1], x1 = widths[j];
                Leather("865844").Quad(roof, [Point(x, ribs[i - 1]), Point(x1, ribs[i - 1]),
                                              Point(x1, ribs[i]), Point(x, ribs[i])]);
            }
        foreach (var (z, y) in ribs[1..^1])
            Pipe(roof, Steps(-.62, .62, 7).Select(x => new Vec(x, y - .028 - .153 * x * x, z)).ToArray(), .007, Hide);
        Pad(roof, (0, 1.325, .119), (.206, .049, .114), Dark);
        roof.Box((0, 1.299, .119), (.16, .006, .079), "dfb080", "grain", spec: 58);
        Material("trim").Tube(roof, [(0, 1.321, .203), (0, 1.226, .233)], .012);
        Pad(roof, (0, 1.222, .228), (.256, .082, .044), Black);
        Material("disc").Box(roof, (0, 1.222, .205), (.229, .061, .005));
        Dashboard(parts["dash"] = new());
        Helm(parts["steering"] = new());
        return parts;
    }
}
