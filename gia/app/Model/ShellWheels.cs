using static Gia.Model;
using Polygons = System.Collections.Generic.List<Gia.Shell.Surface[]>;
using Plane = (Gia.Vec Normal, double Limit);

namespace Gia;

public static partial class Shell
{
    public static readonly IReadOnlyDictionary<string, (double X, double Z, double Radius, double Width)> Axles =
        new Dictionary<string, (double, double, double, double)>
        {
            ["front"] = (.842, 1.170, .367, .262),
            ["rear"] = (.897, -1.255, .378, .296)
        };

    static Polygons Arch(Mesh m, Polygons polys, int side, string axle)
    {
        var (_, z, radius, _) = Axles[axle];
        const double depth = .546;
        Vec s = side * X;
        List<Plane> arc = [(-Z, -z + radius + .039), (Z, z + radius + .039)];
        foreach (double angle in Steps(.08, Math.PI - .08, 17))
        {
            Vec d = Z * Math.Cos(angle) + Y * Math.Sin(angle);
            arc.Add((d, d.Dot(new(0, radius, z)) + radius + .039));
        }
        var (rest, old) = Cut(polys, [(-s, -depth), ..arc]);
        var edges = Edges(old, arc.ToArray()).ToArray();
        foreach (var (a, b) in edges)
        {
            Vec c = a + (depth - a.Dot(s)) * s;
            Vec d = b + (depth - b.Dot(s)) * s;
            Material("cavity").Quad(m, [a, b, d, c]);
        }
        Material("underbody").Box(m, (side * (depth - .006), .493, z), (.013, .616, .842));
        foreach (var (a, b) in edges)
            if (Math.Min(a.Dot(s), b.Dot(s)) > .91) Line(m, [a, b], .006, "trim");
        return rest;
    }

    /// Build the rolling wheel and the brake that turns only with the steering.
    public static Vec Wheel(Mesh m, Mesh brake, int side, string axle)
    {
        var (lateral, z, r, width) = Axles[axle];
        Vec center = new(side * lateral, r, z);
        double h = width / 2, lip = axle == "front" ? .264 : .272;
        using var hub = m.At(center, Rz(-90 * side));
        using var caliper = brake.At(center, Rz(-90 * side));

        void Lathe(ReadOnlySpan<Profile> profile, string name, int count = 24, double soft = .56) =>
            Material(name).Lathe(m, O, profile, count, soft);

        Lathe([(-h + .015, lip), (-h, .314), (-h + .009, r - .022), (-h + .032, r),
               (h - .032, r), (h - .009, r - .022), (h, .319), (h, .291), (h - .005, lip)], "tyre", 32);
        Lathe([(h, .312), (h + .003, .309), (h, .306)], "trim", 32);
        Lathe([(-h + .015, 0), (-h + .015, lip), (h - .01, lip)], "cavity");
        Lathe([(h - .009, lip + .004), (h + .004, lip), (h + .005, lip - .011), (h - .017, lip - .022)], "chrome");
        Lathe([(h - .081, .205), (h - .073, .208), (h - .073, .077)], "disc");
        Lathe([(h - .073, .17), (h - .071, .172)], "rim");
        Lathe([(h - .074, 0), (h - .074, .078), (h - .002, .073), (h + .009, .053), (h + .009, 0)], "rim", 12);
        Lathe([(h + .009, .045), (h + .014, .04), (h + .014, 0)], "trim", 12);
        Lathe([(h + .014, .026), (h + .017, .022), (h + .017, 0)], "gold", 8);
        for (int i = 0; i < 5; i++)
        {
            using var spoke = m.At(O, Ry(72 * i));
            Material("chrome").Lathe(m, (0, h + .01, .055), [(0, .008), (.006, .007), (.006, 0)], 6);
            foreach (int k in new[] { -1, 1 })
            {
                Vec a = new(k * .003, h - .012, .065);
                Vec b = new(k * .032, h - .012, .052);
                Vec c = new(k * .078, h - .002, lip - .018);
                Vec d = new(k * .048, h - .002, lip - .018);
                Material("rim").Quad(m, [a, b, c, d]);
                Material("disc").Quad(m, [a, d, d - .031 * Y, a - .027 * Y]);
                Material("disc").Quad(m, [b, c, c - .031 * Y, b - .027 * Y]);
                Material("chrome").Quad(m, [a, d, d + k * .006 * X, a + k * .006 * X]);
            }
        }
        Material("caliper").Box(brake, (0, h - .057, -.182), (.145, .022, .064));
        Material("trim").Box(brake, (0, h - .045, -.184), (.086, .004, .014));
        return center;
    }
}
