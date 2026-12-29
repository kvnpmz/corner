using static System.Math;
using static Gia.Batch;
using static Gia.Rotation;

namespace Gia;

public static partial class Wardrobe
{
    public static readonly Vec Navy = new(.094, .145, .246);
    public static readonly Vec Lapel = new(.18, .25, .37);
    public static readonly Vec Gold = new(1, .738, .255);

    public static void Ring(Batch b, Vec p, Mat r)
    {
        var q = new Vec[33 * 9];
        var n = new Vec[q.Length];
        for (int k = 0; k < q.Length; k++)
        {
            double a = At(k % 33, 33, 0, 2*PI), v = At(k / 33, 9, 0, 2*PI);
            Vec normal = new(Sin(a) * Cos(v), Cos(a) * Cos(v), Sin(v));
            q[k] = r.TransformRow(new Vec(Sin(a), Cos(a), 0) * .015 + normal * .00265) + p;
            n[k] = r.TransformRow(normal);
        }
        b.Grid(q, 33, Gold, m: 7, n: n);
        (double Y, double Radius)[] cuts = [(.015,.003), (.023,.009), (.026,.005), (.0261,0)];
        Vec[] colors = [(.65,.84,1), (1,.986,.955), (.43,.72,.85)];
        Vec Corner(int j, int i)
        {
            var (y, radius) = cuts[j];
            double a = At(i, 9, 0, 2*PI);
            return r.TransformRow((radius * Sin(a), y, radius * Cos(a))) + p;
        }
        for (int i = 0; i < 8; i++)
            for (int j = 0; j < 3; j++)
                b.Grid([Corner(j,i), Corner(j,i+1), Corner(j+1,i), Corner(j+1,i+1)], 2, colors[(i+j) % 3], m: 7);
        foreach (int i in new[] { -1, 1 })
            b.Tube([p + r * new Vec(.004*i, .014, 0), p + r * new Vec(.008*i, .024, 0)], .0015, Gold, m: 7, res: 6);
    }

    /// Form a hand from the wrist and return the pinch contact for props.
    public static Vec Hand(Batch b, Vec wrist, Mat r, Vec color, string style = "loose", int side = 1)
    {
        Vec World(Vec p) => r.TransformRow(p) + wrist;
        b.Ball(wrist, (.029,.034,.026), color, "hide", res: 6, turn: r);
        b.Ball(World((0,.04,0)), (.04,.052,.022), color, "hide", res: 8, turn: r);
        ReadOnlySpan<double> lengths = [.073, .078, .072, .059];
        ReadOnlySpan<double> segments = [.46, .31, .23];
        for (int i = 0; i < 4; i++)
        {
            double x = (i - 1.5) * .017 * side;
            double curl = style switch
            {
                "grip" => 1.45, "loose" => .55, "touch" => .27, "wave" => .13, "pinch" => i == 0 ? .42 : 1.56,
                _ => throw new ArgumentException($"Unknown early hand style {style}.", nameof(style))
            };
            var finger = new Vec[4];
            finger[0] = World((x,.058,0));
            double angle = 0;
            for (int j = 0; j < 3; j++)
            {
                angle = curl * (.25 + j * .92);
                double length = lengths[i] * segments[j];
                finger[j+1] = finger[j] + r * new Vec(x * (style == "wave" ? .24 : .11), length * Cos(angle), length * Sin(angle));
            }
            if (style == "pinch")
                for (int j = 0; j < 4; j++) finger[j] += r * new Vec(0, .006, 0);
            b.Tube(finger, [.011, .010, .0087, .0065], color, "hide", res: 6, axis: r.Col(0));
            b.Ball(finger[^1], .0071, color * 1.02, res: 5);
            if (style is "touch" or "wave")
            {
                var direction = r * Euler(angle * 180 / PI);
                b.Ball(finger[^1] - direction * new Vec(0,.0054,.0065), (.0046,.0068,.0017),
                    color * new Vec(1.047,1.091,1.152), res: 6, turn: direction);
            }
            if (i == 0 && style == "pinch")
                b.Ball(finger[^1] + r * new Vec(0,.003,-.006), (.0049,.0078,.0022),
                    color * new Vec(1.032,1.15,1.21), res: 8, turn: r * Euler(48));
        }
        Vec[] path = style switch
        {
            "pinch" => [(-.023,.028,0), (-.042,.058,.031), (-.043,.091,.044), (-.035,.123,.036)],
            "touch" => [(-.022,.023,.002), (-.042,.044,.01), (-.047,.077,.019), (-.035,.091,.026)],
            "wave" => [(-.022,.016,0), (-.049,.042,.009), (-.069,.078,.007)],
            _ => [(-.026,.023,.004), (-.04,.05,.027), (-.018,.071,.042)]
        };
        var thumb = path.Select(p => World(p * new Vec(side, 1, 1))).ToArray();
        b.Tube(thumb, Enumerable.Range(0, thumb.Length).Select(i => At(i, thumb.Length, .018, .009)).ToArray(), color, "hide", res: 6);
        b.Ball(thumb[^1], .009, color, res: 5);
        return World((-.034 * side, .126, .033));
    }

    public static Vec Arm(Batch b, string key, Vec a, Vec e, Vec w, Mat r, string style, int side, bool jacket = false, bool oldCast = false)
    {
        var color = Players.Skin(key, oldCast);
        var cloth = jacket ? Navy : Players.Fabric(key);
        var v = e - a;
        var l = w - e;
        if (jacket)
            b.Tube([a - v*.16, a, a + .38*v, a + .82*v, e, e + .12*l, e + .29*l, w - .12*l, w],
                [.04, .079, .073, .056, .064, .055, .057, .041, .042], cloth, "tee", res: 13);
        else
        {
            b.Tube([a + v*.29, a + v*.65, e, e + .29*l, w - .08*l, w, w + .082*l],
                [.053, .048, .039, .044, .029, .027, .022], color, "hide", res: 11);
            b.Tube([a - .17*v, a, a + .22*v, a + .52*v, a + .57*v, a + .58*v],
                [.034, .072, .073, .064, .065, .045], cloth, "tee", res: 14);
            b.Tube([a + .513*v, a + .529*v], .065, cloth * .77, "twill", res: 14);
        }
        if (key == "D")
            foreach (double d in new[] { .12, .158 })
                b.Tube([w - d*l, w - (d + .018)*l], .032, (.984,.68,.234), m: 7, res: 12);
        if (jacket)
        {
            foreach (double d in new[] { .11, .16, .21 })
                b.Ball(w - l*d + Unit(l.Cross(Vec.UnitZ)) * (.042 * side), .0055, Gold, m: 7, res: 6);
            b.Tube([w - .014*Unit(l), w + .004*Unit(l), w + .006*Unit(l)], [.043,.042,.025], cloth, "twill", res: 14, axis: r.Col(0));
        }
        return style == "custom" ? w : Hand(b, w, r, color, style, side);
    }
}
