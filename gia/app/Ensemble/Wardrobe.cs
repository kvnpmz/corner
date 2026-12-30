using static System.Math;
using static Gia.Batch;
using static Gia.Rotation;

namespace Gia;

public static partial class Wardrobe
{
    static Vec[] Surface((double Y, double Rx, double Rz, double Z)[] rows, Vec p, Mat turn, int width = 29, double arc = PI)
    {
        var result = new Vec[rows.Length * width];
        for (int i = 0; i < result.Length; i++)
        {
            var (y, rx, rz, z) = rows[i / width];
            double a = At(i % width, width, -arc, arc);
            result[i] = turn.TransformRow((rx * Sin(a), y, rz * Cos(a) + z)) + p;
        }
        return result;
    }

    /// Dress the neck, chest and optional jacket. Return the local transform for additions.
    public static Func<Vec, Vec> Torso(Batch b, Players.Actor actor, Vec h, Mat r, bool jacket = false)
    {
        string key = actor.Key;
        bool d = key == "D";
        var skin = Players.Skin(key, actor.OldCast);
        var fabric = Players.Fabric(key);
        Vec World(Vec p) => r.TransformRow(p) + h;
        b.Grid(Surface([
            (.022,.044,.052,-.026), (-.064,.052,.056,-.028), (-.10,.07,.074,-.023),
            (-.135,.104,.09,-.019), (-.185,.138,.102,-.01)
        ], h, r), 29, skin * .765, "hide", flip: true);
        (double Y, double Rx, double Rz, double Z)[] rows =
        [
            (-.106,.072,.074,-.022), (-.108,.12,.092,-.021), (-.127,.181,.101,-.022),
            (-.17,.216,.121,-.023), (-.238,.204,.139,-.02), (-.3,.186,.14,-.018),
            (-.381,.166,.124,-.014), (-.46,.152,.123,-.024), (-.515,.17,.132,-.024),
            (-.539,.176,.138,-.022), (-.557,.166,.124,-.022)
        ];
        if (d) rows = rows.Select(v => (v.Y, v.Rx * .9, v.Rz * 1.03, v.Z)).ToArray();
        b.Grid(Surface(rows, h, r), 29, fabric, "tee", flip: true);
        if (d)
        {
            var chain = new Vec[25];
            var heights = rows.Select(v => -v.Y).ToArray();
            var widths = rows.Select(v => v.Rx).ToArray();
            var depths = rows.Select(v => v.Rz).ToArray();
            var offsets = rows.Select(v => v.Z).ToArray();
            for (int i = 0; i < chain.Length; i++)
            {
                double a = At(i, chain.Length, -1.05, 1.05);
                double y = -.108 - .09 * Pow(Cos(a), 3);
                double x = .117 * Sin(a);
                double rx = Players.Interpolate(-y, heights, widths);
                double rz = Players.Interpolate(-y, heights, depths);
                double cz = Players.Interpolate(-y, heights, offsets);
                chain[i] = World((x, y, cz + .005 + rz * Sqrt(1 - x / rx * (x / rx))));
            }
            b.Tube(chain, .0019, Gold, m: 7, res: 5);
            b.Ball(World((0,-.207,.12)), (.008,.012,.005), Gold, m: 7, res: 8, turn: r);
        }
        b.Grid(Surface([
            (-.091,.065,.067,-.025), (-.091,.074,.076,-.024), (-.102,.089,.083,-.022), (-.105,.092,.084,-.022)
        ], h, r), 29, fabric * .74, "twill", flip: true);
        if (!d)
        {
            var panel = rows[3..7].Select(v => (v.Y, v.Rx + .002, v.Rz + .002, v.Z)).ToArray();
            b.Grid(Surface(panel, h, r, 17, jacket ? .46 : .724), 17, Vec.One, key + "print", flip: true);
        }
        if (jacket)
        {
            ReadOnlySpan<double> edges = [.51,.46,.455,.56,.55,.53,.425,.065,.01,.01,.01];
            foreach (int sign in new[] { -1, 1 })
            {
                var q = new Vec[rows.Length * 17];
                for (int i = 0; i < q.Length; i++)
                {
                    var (y, rx, rz, z) = rows[i / 17];
                    double edge = edges[i / 17];
                    double a = sign * (At(i % 17, 17, 0, PI) * (1 - edge / PI) + edge);
                    q[i] = World(((rx + .014)*Sin(a), y + .006, (rz + .015)*Cos(a) + z));
                }
                b.Grid(q, 17, Navy, "twill", flip: sign == 1);
                var fold = new Vec[18];
                var piping = new Vec[9];
                for (int i = 0; i < 9; i++)
                {
                    var l = q[i*17] + r.Col(2) * .004;
                    var o = q[i*17+2] + r.Col(2) * .012;
                    fold[2*i] = piping[i] = l;
                    fold[2*i+1] = i == 3 ? .66*l + .34*o : i >= 6 ? .83*l + .17*o : o;
                }
                b.Grid(fold, 2, Lapel, "twill", flip: sign == 1);
                b.Tube(piping, .0023, (.23,.29,.39), res: 5);
            }
            foreach (double y in new[] { -.415, -.492 }) b.Ball(World((0,y,.127)), .009, Gold, m: 7, res: 8);
            b.Box(World((.12,-.259,.14)), (.044,.009,.006), Lapel, "twill", turn: r * Euler(0,25,3));
            b.Box(World((.119,-.241,.139)), (.03,.013,.003), (.91,.81,.63), turn: r * Euler(0,32,6));
        }
        return World;
    }

    public static void Seated(Batch b, Players.Actor actor, Vec hip, Mat r)
    {
        var (p, n, uv, faces) = actor.Legs;
        var points = new Vec[p.Length];
        for (int i = 0; i < p.Length; i++)
        {
            double x = Clamp((p[i].Y - .145) / .095, 0, 1);
            var point = p[i] - Vec.UnitY * (.035 * x * x * (3 - 2*x));
            points[i] = r.TransformRow(point) + hip;
        }
        b.Add(points, n.Select(r.TransformRow).ToArray(), uv, faces, (.81, .82, .87), actor.Key + "6");
        foreach (int side in new[] { -1, 1 })
        {
            Vec foot = hip + r * new Vec(side * .177, -.328, .41);
            Mat turn = r * Euler(0, 7 * side);
            var shoe = Surface([
                (.070,.046,.05,0), (.017,.052,.061,0), (-.023,.057,.112,.041), (-.044,.06,.131,.059),
                (-.077,.061,.132,.06), (-.081,0,0,.06)
            ], foot, turn, 13);
            b.Grid(shoe[..52], 13, (.222,.155,.128), "hide", flip: true);
            b.Grid(shoe[39..], 13, (.098,.093,.096), "twill", flip: true);
        }
    }
}
