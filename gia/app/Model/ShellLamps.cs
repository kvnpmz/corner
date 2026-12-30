using static Gia.Model;
using Polygons = System.Collections.Generic.List<Gia.Shell.Surface[]>;

namespace Gia;

public static partial class Shell
{
    /// Bring the rolled bezel out to the exact cut in the wing with a tangent at each end.
    static Polygons Fairing(Mesh m, Polygons panels, Vec center, Mat basis, Vec[] circle)
    {
        Vec axis = basis.Col(2);
        const double offset = .040;
        var border = circle.Select(c => new UV(c.X * .248, c.Y * .248 + offset)).ToArray();
        var planes = Outline(basis.Col(0), basis.Col(1), border);
        for (int i = 0; i < planes.Length; i++) planes[i].Limit += planes[i].Normal.Dot(center);
        var (rest, socket) = Cut(panels, [(-axis, .224 - axis.Dot(center)), ..planes]);

        Dictionary<Vec, Surface> loop = [];
        foreach (var polygon in socket)
            foreach (var point in polygon)
            {
                Vec p = point.P;
                foreach (var (normal, limit) in planes)
                {
                    if (Math.Abs(normal.ColumnDot(p) - limit) >= 1e-7) continue;
                    loop[new(Math.Round(p.X, 7), Math.Round(p.Y, 7), Math.Round(p.Z, 7))] = point;
                    break;
                }
            }
        var edge = loop.Values.Select(point =>
        {
            Vec local = basis.T.TransformRow(point.P - center);
            return (point, angle: Math.Atan2(local.Y - offset, local.X));
        }).OrderBy(p => p.angle).ToArray();
        int n = edge.Length;
        double step = Math.Tau / circle.Length;
        double[] rows = Steps(0, 1, 7);
        Vec[] points = new Vec[rows.Length * n], guide = new Vec[points.Length], wing = new Vec[n];
        for (int i = 0; i < n; i++)
        {
            var (point, angle) = edge[i];
            int sector = (int)Math.Floor(angle / step);
            double t = .5 + .5 * Math.Tan(angle - (sector + .5) * step) / Math.Tan(.5 * step);
            int first = (sector + circle.Length) % circle.Length;
            Vec rim = (1 - t) * circle[first] + t * circle[(first + 1) % circle.Length];
            Vec inside = center + basis.TransformRow(.148 * rim);
            Vec outside = point.P;
            wing[i] = point.N.Unit;
            Vec run = inside - outside;
            Vec tangent = run - run.Dot(wing[i]) * wing[i];
            double length = run.Length;
            Vec start = tangent.Unit * length;
            Vec finish = basis.TransformRow(-.88 * rim + .48 * Z).Unit * length * .50;
            for (int j = 0; j < rows.Length; j++)
            {
                double f = rows[j];
                points[n * j + i] = outside + f * f * (3 - 2 * f) * run + f * (1 - f) * ((1 - f) * start - f * finish);
                guide[n * j + i] = (1 - f) * wing[i] + f * axis;
            }
        }
        var faces = RingFaces(rows.Length, n);
        var (normals, _) = Normals(points, Tri(faces));
        wing.CopyTo(normals, 0);
        for (int i = 0; i < normals.Length; i++) normals[i] = (.72 * normals[i] + .28 * guide[i]).Unit;
        var paint = Material("paint");
        m.Add(points, faces, points.Select(Projection).ToArray(), paint.Colour, paint.Texture, spec: paint.Tag, n: normals);
        return rest;
    }

    static Polygons Headlight(Mesh m, int side, Polygons panels)
    {
        Vec center = new(side * .671, .699, 1.936);
        Mat basis = Ry(side * 15) * Rx(-38);
        const int count = 32;
        Vec[] circle = new Vec[count];
        for (int i = 0; i < count; i++)
        {
            var (s, c) = Math.SinCos(i * 2 * Math.PI / count);
            circle[i] = new(c, s, 0);
        }
        panels = Fairing(m, panels, center, basis, circle);
        using (m.At(center, .92 * basis * Rx(90)))
        {
            Material("trim").Lathe(m, O, [(-.008, .162), (.005, .163), (.009, .156)], count);
            Material("chrome").Lathe(m, O, [(.006, .158), (.017, .156), (.024, .149), (.026, .138), (.019, .13)], count, .74);
            Material("disc").Lathe(m, O, [(.019, .132), (.021, .127), (.021, .121)], count);
            Material("chrome").Lathe(m, O, [(.021, .124), (.025, .121), (.025, .117)], count);
        }
        using (m.At(center, .92 * basis))
        {
            UV[] levels = [(.119, .024), (.106, .035), (.077, .046), (.042, .053), (0, .056)];
            Vec[] dome = levels.SelectMany(level => circle.Select(c => c * level.U + Z * level.V)).ToArray();
            var lens = Material("lens");
            var map = dome.Select(p => new UV(p.X / .238 + .5, p.Y / .238 + .5)).ToArray();
            m.Add(dome, RingFaces(levels.Length, count), map, lens.Colour, lens.Texture, .92, lens.Tag);
        }
        return panels;
    }

    static Polygons Fascia(Mesh m, Polygons polys)
    {
        foreach (int side in new[] { -1, 1 })
        {
            Vec s = side * X;
            polys = Headlight(m, side, polys);
            polys = Stamp(m, polys, "trim", [(-Z, -1.78), ..Outline(s, Y,
                [(.562, .306), (.799, .306), (.864, .353), (.847, .45), (.602, .44)], .003)]);
            polys = Stamp(m, polys, "amber", [(-Z, -1.79), ..Outline(s, Y,
                [(.625, .463), (.85, .481), (.82, .507), (.619, .49)])]);
            polys = Stamp(m, polys, "trim", [(-s, -.929), (Y, .287), (-Z, .846), (Z, .762)]);
        }
        polys = Stamp(m, polys, "trim", [(-Z, -1.876), (Y, .274)]);
        polys = Stamp(m, polys, "cavity", [(-Z, -1.996), ..Outline(X, Y,
            [(-.511, .294), (.511, .294), (.426, .469), (-.426, .469)])]);
        foreach (double y in new[] { .331, .37, .409 })
        {
            Vec[] grille = Steps(-.43, .43, 9).Select(x => new Vec(x, y, 2.249 - .51 * x * x + (y - .37) * .31)).ToArray();
            Line(m, grille, .008, "disc");
        }
        Material("gold").Ball(m, (0, .682, 2.082), (.046, .016, .051), 8);
        var (body, patch) = Cut(polys, [(Z, -1.845), (Y, .943), (-Y, -.803), (X, .913), (-X, .913)]);
        using (m.At(Z * .024)) Emit(m, patch, "cavity");
        patch = Stamp(m, patch, "tail", [(Y, .912), (-Y, -.872), (X, .886), (-X, .886)]);
        foreach (int side in new[] { -1, 1 })
        {
            patch = Stamp(m, patch, "tail", [(Y, .856), (-Y, -.829), (-side * X, -.56), (side * X, .841)]);
            patch = Stamp(m, patch, "lamp", [(Y, .855), (-Y, -.837), (-side * X, -.425), (side * X, .539)]);
        }
        Emit(m, patch, "trim");
        body = Stamp(m, body, "underbody", [(Y, .432), (Z, -1.84)]);
        body = Stamp(m, body, "trim", [(Y, .587), (-Y, -.511), (Z, -2.107)]);
        foreach (int k in new[] { -1, 1 })
        {
            using var exhaust = m.At((k * .326, .33, -2.295), Rx(90));
            Material("chrome").Lathe(m, O, [(0, .074), (.095, .074)]);
            Material("cavity").Lathe(m, O, [(-.004, 0), (-.004, .059), (0, .065)]);
        }
        Material("trim").Box(m, (0, .594, -2.292), (.494, .164, .06));
        Material("plate").Quad(m, [(.235, .521, -2.324), (-.235, .521, -2.324), (-.235, .667, -2.324), (.235, .667, -2.324)]);
        return body;
    }
}
