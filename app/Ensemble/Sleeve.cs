using static Gia.Figure;
using static Gia.FigurePattern;
using static Gia.Model;
using static Gia.Bones;
using static System.Math;

namespace Gia;

sealed partial class Coat
{
    readonly record struct Section(int Axis, double U, double Width, double Depth, double V, double Value);
    readonly record struct Fold(double Width, double Depth, double Along, double Tone);
    static readonly Section[] Sections =
    [
        new(0,.326,.078,.079,.907 - .436 * .326,1.01),
        new(0,.596,.073,.074,.907 - .436 * .596,.96),
        new(0,.79,.073,.078,.907 - .436 * .79,.87),
        new(1,.96,.079,.073,.503,.88),
        new(2,.045,.079,.074,.463,.90),
        new(3,.174,.078,.073,.464 - .174 * .456,.97),
        new(3,.407,.073,.068,.464 - .407 * .456,1.02),
        new(3,.70,.062,.061,.464 - .70 * .456,.99),
        new(3,.804,.063,.055,.464 - .804 * .456,.97),
        new(3,.832,.054,.055,.464 - .832 * .456,.78),
        new(3,.851,.058,.053,.464 - .851 * .456,.93),
        new(3,.993,.051,.047,.464 - .993 * .456,.88),
        new(3,1,.016,.016,.464 - .456,.34)
    ];
    static readonly Fold[] Folds = SleeveSections();

    static Fold[] SleeveSections()
    {
        var folds = new Fold[Sections.Length * 10];
        int j = 0;
        foreach (var (_, _, r, d, v, _) in Sections)
            for (int i = 0; i < 10; i++)
            {
                double a = i * 2 * PI / 10;
                double f = 1 + .044 * Sin(5 * a + 14 * v) + .026 * Cos(3 * a - 22 * v);
                folds[j++] = new(r * Sin(a) * f, d * Cos(a) * f, .006 * Sin(2 * a + v * 10),
                    1 + .043 * Sin(4 * a - v * 13) - .098 * (1 - Cos(a)));
            }
        return folds;
    }

    static void FitSleeve(Pose p, int s, Span<Vec> arm, Span<double> tones)
    {
        string side = s > 0 ? ".L" : ".R";
        Vec sh = p.P["upperarm01" + side], e = p.P["lowerarm01" + side], w = p.P["wrist" + side];
        var upper = (e - sh).Unit;
        var lower = (w - e).Unit;
        Span<Vec> axes = stackalloc Vec[] { upper, (.84 * upper + .45 * lower).Unit, (.43 * upper + .85 * lower).Unit, lower };
        Span<Vec> x = stackalloc Vec[4], z = stackalloc Vec[4];
        Mat basis = p.Rail ? Mat.Identity : RotBetween(-p.C.Col(1), upper);
        for (int i = 0; i < axes.Length; i++)
        {
            x[i] = p.Rail ? axes[i].Cross(Z).Unit : RotBetween(upper, axes[i]) * basis * -p.C.Col(0);
            z[i] = x[i].Cross(axes[i]);
        }
        var r = p.C.T;
        for (int i = 0; i < Sections.Length; i++)
        {
            var (k, u, _, _, _, value) = Sections[i];
            Vec center = k < 2 ? Mix(sh, e, u) : Mix(e, w, u);
            for (int j = 0; j < 10; j++)
            {
                int order = (10 - (j - 1) * s) % 10;
                var (width, depth, along, tone) = Folds[10 * i + order];
                Vec cloth = center + width * x[k] + depth * z[k] + along * axes[k];
                if (p.Rail)
                {
                    cloth = cloth with { Y = Max(.001, cloth.Y) };
                    tone -= .31 * Ease((.046 - cloth.Y) / .045);
                }
                arm[i * 10 + j] = r.TransformRow(cloth - p.S) * 1000;
                tones[i * 10 + j] = value * tone;
            }
        }
    }

    public void Draw(Mesh m, Pose p)
    {
        var points = (Point[])geometry.Clone();
        var cloth = chart == null ? (Vec[])weave.Clone() : null;
        ReadOnlySpan<double> fade = [.03,.16,.44,.72,.9,1,.89,.58,.17], tint = [.90,.985,1.008];
        ReadOnlySpan<double> raise = [0,1,5,2];
        Span<Vec> arm = stackalloc Vec[130];
        Span<double> tones = stackalloc double[130];
        foreach (var (s, opening, rings) in sleeves)
        {
            FitSleeve(p, s, arm, tones);
            for (int j = 0; j < 9; j++)
            {
                var trace = arm[j] - Landmarks[^1][j + 6] * new Vec(s, 1, 1);
                for (int row = 1; row <= shoulders.Count; row++)
                {
                    int id = shoulders[row - 1][(N + (j + 6) * s) % N];
                    double u = row / 4.0;
                    Vec q = points[id].Position + trace * fade[j] * (u * u) * .83;
                    q += Y * (s * (2.4 * Sin(PI * p.Turn) + 1.05 * Sin(p.T * 2.1)) * u);
                    points[id] = points[id] with { Position = q };
                }
            }
            int inner = opening[^1];
            points[inner] = points[inner] with { Position = Mix(new Vec(134 * s, -113, 41), arm[9], .29) };
            for (int i = 0; i < rings.Length; i++)
                for (int j = 0; j < 10; j++)
                {
                    int id = rings[i][j];
                    Vec q = arm[i * 10 + j];
                    double v = tones[i * 10 + j];
                    if (i == 0)
                    {
                        q = Mix(points[opening[j]].Position, arm[10 + j], .41);
                        q += new Vec(j is >= 1 and <= 4 ? s : 0, j < 4 ? raise[j] : 0, j <= 2 ? 2 - j : 0);
                        if (cloth != null)
                        {
                            v = Mix(cloth[opening[j]].Z, tones[10 + j], .61);
                            if (j < 3) v *= tint[j];
                        }
                    }
                    points[id] = points[id] with { Position = q };
                    if (cloth != null) cloth[id] = cloth[id] with { Z = v };
                }
        }
        if (hem.Count > 0)
        {
            Vec root = p.P["root"] - p.S;
            Mat pelvis = p.R["root"], chest = p.C.T;
            for (int i = 0; i < seam.Length; i++)
            {
                Vec shift = chest.TransformRow(root + pelvis.TransformRow(seam[i])) * 1000 - rest[i];
                foreach (var (ring, weight, lift) in hem)
                {
                    int id = ring[i];
                    points[id] = points[id] with { Position = points[id].Position + weight * shift + Y * lift[i] };
                }
            }
        }
        Vec[] weaveMap = chart ?? Chart(cloth!);
        if (!p.Rail) chart = weaveMap;
        var shaped = Shape(points);
        var q3 = new Vec[shaped.Length];
        var uv = new UV[q3.Length];
        var tags = new double[q3.Length];
        for (int i = 0; i < shaped.Length; i++)
        {
            var (xyz, data) = shaped[i];
            q3[i] = xyz * .001;
            uv[i] = new(Clamp(data.X, .012, .99), Clamp(data.Y, -.68, .99));
            tags[i] = data.Z;
        }
        if (p.Press != null)
        {
            for (int i = 0; i < q3.Length; i++) q3[i] = m.Rot.TransformRow(q3[i]) + m.Pos;
            if (p.PressCoat != null) p.PressCoat(q3, triangles);
            else p.Press(q3);
            Mat rt = m.Rot.T;
            for (int i = 0; i < q3.Length; i++) q3[i] = (rt.TransformRow((q3[i] - m.Pos) * 1000)) * .001;
        }
        p.Coat = q3;
        p.CoatFaces = triangles;
        List<Face> chestFaces = [];
        foreach (var f in triangles)
            if (Max(tags[f.A], Max(tags[f.B], tags[f.C])) < tag + .2) chestFaces.Add(f);
        p.ChestFaces = chestFaces.ToArray();
        m.Add(q3, triangles, uv, Paint.Corners(weaveMap), texture, .62, tags);
    }
}
