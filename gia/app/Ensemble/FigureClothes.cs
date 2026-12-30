using static Gia.Model;
using static System.Math;

namespace Gia;

public sealed partial class Figure
{
    Coat? coat;
    (double Turn, bool Rail, double Seated) cut;
    SeatCache? seated;
    Tie? tie;
    Crown? crown;
    readonly record struct Leg(Vec Hip, Vec Knee, Vec Ankle, Mat Turn)
    {
        internal static Leg Read(Pose p, string side) =>
            new(p.P["upperleg01." + side], p.P["lowerleg01." + side], p.P["foot." + side], p.R["foot." + side]);
    }
    readonly record struct SeatPose((Surface Seat, double Minimum) Seat, Mat Turn, Vec Base, Vec Root, Mat Pelvis, Leg Left, Leg Right);
    sealed record SeatCache(SeatPose Key, Dictionary<string, float[]> Layers);

    public void Dress(Mesh m, Pose p)
    {
        if (Design.Dress)
        {
            Women.Dress(m, this, p);
            return;
        }
        Jacket(m, p);
        if (p.SeatKey != null) Seated(m, p);
        else Lower(m, p);
        if (Design.Tie == "tie") (tie ??= new(Design.Lean)).Draw(m, p);
        if (Design.Tie == "bow") Formal.Bow(m, p);
        if (Design.Crown) (crown ??= new(this, Design.CrownCentre, Design.CrownTilt)).Draw(m, p);
        if (Design.Cuffs != null) Suit.Cuffs(m, p, Design.Cuffs);
        if (Design.Shirt) Shirts.Dress(m, Key, p);
    }

    Rigid MakeBand()
    {
        Rigid m = new();
        int[] indices = [0, 1, 2, 4];
        Vec[][] profiles = indices.Select(j => Array.ConvertAll(Bands[j], q => q * .001)).ToArray();
        Vec[] tones = Array.ConvertAll(indices, i => Design.Tones[i] * Col(Design.Band));
        m.Rings(profiles, tones, Design.BandMap, .67, 4, tile: (2.82, .57), v: [0, .25, .5, 1]);
        return m;
    }

    public void Jacket(Mesh m, Pose p)
    {
        using var place = m.At(p.S, p.C);
        band.Draw(m);
        var key = (p.Turn, p.Rail, p.Sit);
        if (coat == null || key != cut)
        {
            coat = new(pattern, Design, p.Turn, p.Rail, p.Sit);
            cut = key;
        }
        coat.Draw(m, p);
    }

    public void Seated(Mesh m, Pose p)
    {
        SeatPose key = new(p.SeatKey!.Value, m.Rot, m.Pos, p.P["root"], p.R["root"], Leg.Read(p, "L"), Leg.Read(p, "R"));
        if (seated == null || key != seated.Key)
        {
            Mesh batch = new() { Pos = m.Pos, Rot = m.Rot };
            Lower(batch, p);
            seated = new(key, batch.Pack());
        }
        foreach (var (texture, vertices) in seated.Layers) m.Append(texture, vertices);
    }

    public void Lower(Mesh m, Pose p)
    {
        var d = Design;
        using (m.At(p.P["root"], p.R["root"]))
            m.Lathe((0, 0, .056), [(-.097,.093,.069), (-.035,.176,.125), (.054,.177,.125), (.145,.157,.102)],
                d.Seat, d.LegsMap, 12, .58, 8, tile: d.SeatTile, power: .83);
        foreach (var (s, side) in Bones.Sides)
        {
            var (hip, knee, ankle, turn) = Leg.Read(p, side);
            Vec u = (hip - knee).Unit, l = (knee - ankle).Unit;
            var belt = hip + p.R["root"] * new Vec(-.026 * s, .071, .003);
            ReadOnlySpan<(Vec Center, Vec Axis, double W, double D, double Value)> profile =
            [
                (ankle + .005 * Y, Y, .071,.079,.56),
                (ankle + .033 * Y, Y, .077,.081,.98),
                (Mix(ankle,knee,.54), l, .073,.082,.93),
                (Mix(ankle,knee,.88), l, .072,.077,.83),
                (knee, (u + l).Unit, .076,.091,1.04),
                (Mix(knee,hip,.22), u, .085,.097,.96),
                (Mix(knee,hip,.69), u, .096,.109,1.05),
                (hip - .014 * s * X, (u + Y).Unit, .103,.121,.81),
                (belt, Y, .087,.104,.55)
            ];
            var rings = new Vec[profile.Length][];
            var shade = new Vec[profile.Length * 10];
            var colour = Col(d.Legs);
            for (int row = 0; row < profile.Length; row++)
            {
                var (c, axis, width, depth, value) = profile[row];
                var x = (X - axis * axis.X).Unit;
                var z = x.Cross(axis);
                var q = rings[row] = new Vec[10];
                for (int i = 0; i < q.Length; i++)
                {
                    double t = i * 2 * PI / 10;
                    q[i] = c + (width * Sin(t)) * x + (depth * Cos(t)) * z + (.006 * Cos(t * 3 + row)) * axis;
                    shade[row * 10 + i] = value * (.91 + .1 * Cos(t) - .13 * Cos(2 * t + .47 * (row + 1))) * colour;
                }
                p.Cushion?.Invoke(q);
            }
            m.Rings(rings, shade, d.LegsMap, .62, 8, tile: d.LegsTile);
            using (m.At(ankle, turn)) Shoe(m, s);
        }
    }

    public void Shoe(Mesh m, int s)
    {
        ReadOnlySpan<(double Y, double H, double W, double D, double Offset)> shape =
        [
            (-.092,0,0,0,.067), (-.092,0,.061,.142,.067), (-.068,0,.062,.141,.067), (-.061,0,.060,.139,.067),
            (-.03,-.013,.057,.133,.067), (.007,-.021,.053,.085,.019), (.053,0,.045,.056,-.004), (.053,0,0,0,0)
        ];
        var rows = new Vec[shape.Length * 10];
        var colours = new Vec[rows.Length];
        for (int row = 0; row < shape.Length; row++)
        {
            var (y, h, w, d, offset) = shape[row];
            Vec colour = Col(Design.Shoes[row]);
            for (int i = 0; i < 10; i++)
            {
                double t = i * 2 * PI / 10, x = Sin(t), z = Cos(t);
                x = Sign(x) * Pow(Abs(x), .76);
                z = Sign(z) * Pow(Abs(z), .68);
                rows[row * 10 + i] = new(w * (x * (1 + .14 * z) - s * .05 * z), y + h * z, d * z + offset);
                colours[row * 10 + i] = colour * (.89 + .17 * z + .07 * x);
            }
        }
        m.Rings(rows, 10, colours, Design.ShoesMap, .39, 8, tile: (.4, .28));
    }
}
