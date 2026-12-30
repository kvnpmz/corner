using static Gia.Model;
using Polygons = System.Collections.Generic.List<Gia.Shell.Surface[]>;
using Plane = (Gia.Vec Normal, double Limit);

namespace Gia;

public static partial class Shell
{
    static Polygons Door(Mesh body, Mesh panel, Mesh glass, Polygons polys, int side)
    {
        Vec s = side * X;
        Plane[] Border(double d) => [(-s, -.641), ..Outline(Z, Y,
            [(-.495, .977), (-.435, .426), (-.358, .329), (.532, .329), (.611, .39),
             (.621, .987), (.239, 1.260), (.107, 1.316), (-.36, 1.306), (-.488, 1.274)], d)];

        var (rest, skin) = Cut(polys, Border(0));
        Vec Inner(Vec p) => p + s * (Math.Min(p.Dot(s) - .036, .794) - p.Dot(s));
        foreach (var (a, b) in Edges(skin, Border(0)))
            Material("paint").Quad(body, [a, b, Inner(b), Inner(a)]);

        var (seam, center) = Cut(skin, Border(.007));
        foreach (var polygon in seam)
            for (int i = 0; i < polygon.Length; i++)
                polygon[i] = polygon[i] with { N = (polygon[i].N - .36 * Y).Unit };
        Emit(panel, seam, "paint");
        Plane[] Window(double d) => [(s, .855), (-s, -.65), ..Outline(Z, Y,
            [(-.47, 1.002), (.557, .967), (.574, .988), (.227, 1.242),
             (.093, 1.296), (-.35, 1.284), (-.463, 1.255)], d)];
        skin = Pane(panel, glass, center, Window);
        skin = Stamp(panel, skin, "trim", [(-s, -.875), (-Y, -.936), (Y, .974), (-Z, -.23)]);
        skin = Stamp(panel, skin, "chrome", [(-s, -.962), (-Y, -.955), (Z, .331)]);
        skin = Stamp(panel, skin, "trim", [(-s, -.919), (-Y, -.966), (Y, .997)]);
        Emit(panel, skin, "paint");
        Material("trim").Ball(panel, (side * .978, .774, -.315), (.013, .027, .099));
        Material("chrome").Box(panel, (side * .992, .779, -.312), (.019, .021, .161), Rx(2));
        return rest;
    }

    static Polygons Hatch(Mesh body, Mesh lid, Mesh glass, Polygons polys)
    {
        static Plane[] Border(double d) => [(-Y, -.952), (-Z, 2.066 - d), (Z, -.745 - d), (X, .589 - d), (-X, .589 - d)];
        var (rest, skin) = Cut(polys, Border(0));
        foreach (var (a, b) in Edges(skin, Border(0)))
            Material("trim").Quad(body, [a, b, b - Y * .066, a - Y * .066]);
        var (seam, center) = Cut(skin, Border(.013));
        foreach (var (a, b) in Edges(center, Border(.013)))
            Material("trim").Quad(lid, [a, b, b - Y * .023, a - Y * .023]);
        Emit(lid, seam, "trim");
        skin = Pane(lid, glass, center, d => Outline(X, Z,
            [(-.52, -.805), (.52, -.805), (.553, -1.595), (.506, -1.66), (-.506, -1.66), (-.553, -1.595)], d));
        foreach (double z in Steps(-1.973, -1.754, 5))
            skin = Stamp(lid, skin, "trim", [(X, .481), (-X, .481), (Z, z + .015), (-Z, -z + .015)]);
        Emit(lid, skin, "paint");
        return rest;
    }

    static Polygons Screens(Mesh m, Mesh glass, Polygons polys)
    {
        static Plane[] Windshield(double d) => [(-Y, -.922), ..Outline(X, Z,
            [(-.57, .222), (.57, .222), (.66, .35), (.767, .702), (.596, .815), (.32, .908),
             (0, .946), (-.32, .908), (-.596, .815), (-.767, .702), (-.66, .35)], d)];
        polys = Pane(m, glass, polys, Windshield);
        foreach (int side in new[] { 1, -1 })
        {
            Plane[] Quarter(double d) => [(-side * X, -.649), ..Outline(Z, Y,
                [(-1.13, 1.059), (-1.096, 1.034), (-.526, 1.009), (-.526, 1.271), (-.637, 1.249), (-.897, 1.149)], d)];
            polys = Pane(m, glass, polys, Quarter);
        }
        return polys;
    }
}
