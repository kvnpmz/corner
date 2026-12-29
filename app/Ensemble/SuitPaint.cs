using static Gia.Dye;
using static Gia.Model;
using static Gia.Bones;
using static System.Math;

namespace Gia;

public sealed record SuitLook(string Kind, string Cloth, string Stripe, string? Pane, double Lapel, string Collar,
    string Shirt, string Wing, string Gold, string Button, bool Icing);

public static partial class Formal
{
    public static SuitLook Dinner { get; } = Suit.Marv with
    {
        Cloth = "efdcb7", Stripe = "efdbb7", Lapel = .135, Collar = "191827", Shirt = "fff4da", Wing = "fff4de",
        Icing = false, Gold = "af1926"
    };
    public static SuitLook Duty { get; } = Suit.Marv with
    {
        Cloth = "263953", Stripe = "293950", Lapel = 1.38, Collar = "16263c", Shirt = "cad5cc", Wing = "e7eee8",
        Icing = false, Gold = "e4b575"
    };
    public static SuitLook Tuxedo { get; } = Duty with
    {
        Cloth = "2e4665", Stripe = "324662", Shirt = "fffaf1", Wing = "fffaf1", Lapel = .30, Collar = "0b0c13",
        Gold = "af1926", Button = "0a0b10"
    };
}

public static partial class Suit
{
    public static SuitLook Marv { get; } = new("pinstripe", "1f3b3b", "3f6360", null, 1.14, "1a3233",
        "c7b38f", "d9ccb0", "d9a640", "141f20", true);
    public static SuitLook Gus { get; } = new("check", "502f2e", "603b39", "764945", 1.47, "482729",
        "c7b38f", "d9ccb0", "d9a640", "241516", false);

    const int BoardSize = 627;
    static Lazy<float[]> Brushes = new(MakeBrush);
    internal static void Refresh() => Brushes = new(MakeBrush);

    static float[] FoldTone(PaintMap map)
    {
        float[] values = new float[map.Width * map.Height];
        for (int i = 0; i < values.Length; i++)
        {
            int j = i * 3;
            values[i] = MathF.FusedMultiplyAdd(map.Data[j + 2], .114f,
                MathF.FusedMultiplyAdd(map.Data[j], .299f, map.Data[j + 1] * .587f));
        }
        return values;
    }

    internal static float[] ClothTone(int n, int? height = null)
    {
        var tone = FoldTone(Art.Size(Maps.Read("oil").Crop(634,633,615,615), n, height));
        float mean = Painter.Mean(tone);
        for (int i = 0; i < tone.Length; i++) tone[i] /= mean;
        return tone;
    }

    static float[] MakeBrush()
    {
        const int n = BoardSize;
        var source = FoldTone(Maps.Read("oil").Crop(634,633,615,615));
        double[] tone = new double[n * n];
        static int Wrap(int x) => x < 0 ? -x : x >= 615 ? 1228 - x : x;
        for (int y = 0; y < n; y++)
            for (int x = 0; x < n; x++) tone[y * n + x] = source[Wrap(y - 6) * 615 + Wrap(x - 6)];
        var soft = Gaussian(tone, n, 5, single: true);
        var broad = Array.ConvertAll(Gaussian(tone, n, 14, single: true), x => (float)x);
        float mean = Painter.Mean(broad);
        for (int i = 0; i < tone.Length; i++)
        {
            float fine = (float)tone[i] / (float)soft[i];
            broad[i] = Clamp(fine, .8f, 1.25f) * (1 + .55f * (broad[i] / mean - 1));
        }
        return broad;
    }

    internal static float[] Brush() => Brushes.Value;

    public static PaintMap Weave(SuitLook look, Painter paint)
    {
        const int n = 65;
        Vec cloth = Col(look.Cloth), stripe = Col(look.Stripe), pane = look.Pane == null ? O : Col(look.Pane);
        float[] tone = ClothTone(n);
        var wash = paint.Wash(n, l: .086).Data;
        var result = new Vec[n * n];
        for (int i = 0; i < result.Length; i++)
        {
            int x = i % n, y = i / n;
            Vec c = x % 5 == 2 ? stripe : cloth;
            if (look.Pane != null && (x % 13 == 6 || y % 13 == 6)) c = pane;
            result[i] = c * (1 + .8f * (tone[i] - 1)) * wash[i];
        }
        return Image(result, n);
    }

    sealed class Board
    {
        const int N = BoardSize, Fine = 3, K = N * Fine;
        internal readonly Vec[] Colour = new Vec[N * N];
        internal readonly double[] Cover = new double[N * N], Shade = new double[N * N], U = new double[N * N], V = new double[N * N];
        readonly Page page = new(K, K, "000000");

        internal Board()
        {
            Array.Fill(Shade, 1);
            for (int i = 0; i < Colour.Length; i++)
            {
                U[i] = (i % N + .5) / N - .5;
                V[i] = 1 - (i / N + .5) / N;
            }
        }

        internal double[] Shape(UV[] points, int side = 1, double? line = null)
        {
            page.Rectangle([0,0,K-1,K-1], "000000");
            double[][] path = Array.ConvertAll(points, q => new double[] { (int)((.5 + side * q.U) * K), (int)((1 - q.V) * K) });
            if (line.HasValue) page.Line(path.SelectMany(q => q).ToArray(), "ffffff", Max(1, (int)Round(line.Value * K)));
            else page.Polygon(path, "ffffff");
            var bytes = page.Bytes;
            var mask = new double[N * N];
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++)
                {
                    int sum = 0;
                    for (int j = 0; j < Fine; j++)
                    {
                        int k = 3 * ((y * Fine + j) * K + x * Fine);
                        sum += bytes[k] + bytes[k + 3] + bytes[k + 6];
                    }
                    mask[y * N + x] = ((sum + 4) / 9) / 255.0;
                }
            return mask;
        }

        internal void Cast(double[] alpha, double strength, double reach, double soft)
        {
            int d = (int)Round(reach * N);
            var diffuse = new double[N * N];
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++) diffuse[((y + d) % N) * N + (x + d / 2) % N] = alpha[y * N + x];
            var fallen = Gaussian(diffuse, N, soft);
            for (int i = 0; i < Colour.Length; i++)
            {
                double dark = 1 - strength * fallen[i] * (1 - alpha[i]);
                Colour[i] *= dark;
                Shade[i] *= dark;
            }
        }

        internal void Lay(double[] alpha, Func<int, Vec> colour, double shadow = 0, double reach = .012, double soft = 5)
        {
            if (shadow != 0) Cast(alpha, shadow, reach, soft);
            for (int i = 0; i < Colour.Length; i++)
            {
                if (alpha[i] == 0) continue;
                Colour[i] = Mix(Colour[i], colour(i), alpha[i]);
                Cover[i] = Max(Cover[i], alpha[i]);
            }
        }

        internal void Line(UV[] points, double width, double strength, bool cloth = true, int side = 1)
        {
            var mask = Gaussian(Shape(points, side, width), N, .8);
            for (int i = 0; i < Colour.Length; i++)
            {
                double value = 1 - strength * mask[i];
                Colour[i] *= value;
                if (cloth) Shade[i] *= value;
            }
        }
    }

    static double Mod(double a, double period) => a - Floor(a / period) * period;

    public static (PaintMap Front, PaintMap Key) Front(SuitLook look, Painter paint, Rng rng)
    {
        var b = new Board();
        var u = b.U;
        var v = b.V;
        Vec cloth = Col(look.Cloth), shirt = Col(look.Shirt), wing = Col(look.Wing), stripe = Col(look.Stripe), collar = Col(look.Collar);
        Vec pane = look.Pane == null ? O : Col(look.Pane);
        b.Lay(b.Shape([(.15,1), (.08,.6), (0,.215), (-.08,.6), (-.15,1)]), i => shirt * (.86 + .14 * Sat((v[i] - .2) / .6)));
        b.Line([(.012,.84), (.012,.22)], .004, .10, false);
        b.Line([(-.012,.84), (-.012,.22)], .004, .07, false);
        foreach (double height in new[] { .64, .47, .31 })
            for (int i = 0; i < u.Length; i++)
                b.Colour[i] *= 1 - .32 * Gauss(u[i] / .008) * Gauss((v[i] - height) / .010);
        for (int side = 1; side >= -1; side -= 2)
        {
            UV[] lapel =
            [
                (.15,1), (.08,.6), (0,.215), (.012,.19), (.10,.30), (.20,.45), (.285,.58),
                (.345,.665), (.275,.715), (.335,.775), (.33,.90), (.36,1)
            ];
            var a = b.Shape(lapel, side);
            var leaf = b.Shape([(.15,1), (.115,.80), (.275,.715), (.335,.775), (.33,.90), (.36,1)], side);
            b.Lay(a, i =>
            {
                double across = (side * u[i] * .475 - v[i] * .333) / .58;
                Vec colour = Mod(across / .048, 1) < .2 ? stripe : cloth;
                if (look.Pane != null)
                {
                    double along = (side * u[i] * .333 + v[i] * .475) / .58;
                    if (Mod(across / .048 + .5, 2.6) < .2 || Mod(along / .048, 2.6) < .2) colour = pane;
                }
                double roll = Gauss((side * u[i] - .19 * (v[i] - .215) - .018) / .022);
                return Mix(colour * look.Lapel, collar, leaf[i]) * (1 + .16 * roll);
            }, .42, .014, 6);
            b.Line([(.115,.80), (.275,.715)], .006, .38, false, side);
            b.Line(lapel[3..^1], .004, .25, side: side);
            a = b.Shape([(.016,.835), (.205,.615), (.19,1), (.016,1)], side);
            b.Lay(a, i => wing * (1 - .10 * Gauss((side * u[i] - .19) / .03) - .07 * Sat((.8 - v[i]) / .2)), .5, .016, 5);
            b.Line([(.016,.835), (.205,.615), (.19,.99)], .004, .16, false, side);
        }
        b.Line([(.275,.535), (.385,.552)], .007, .4);
        Vec gold = Col(look.Gold);
        var square = b.Shape([(.283,.538), (.288,.605), (.312,.568), (.33,.622), (.35,.574), (.372,.607), (.378,.552)]);
        b.Lay(square, i => gold * (.8 + .5 * Sat((v[i] - .54) / .08)), .35, .008, 3);
        b.Line([(.312,.568), (.318,.545)], .003, .25, false);
        b.Line([(.35,.574), (.352,.549)], .003, .25, false);
        var button = new double[u.Length];
        for (int i = 0; i < button.Length; i++)
            button[i] = Sat(1.5 - double.Hypot((u[i] + .006) / .021, (v[i] - .186) / .027) * 1.5);
        b.Cast(button, .4, .008, 3);
        Vec stud = Col(look.Button);
        b.Lay(button, i => stud * (1 + 1.6 * Gauss((u[i] + .011) / .008) * Gauss((v[i] - .196) / .009)));
        if (look.Icing) Icing(b, rng);
        var marks = Brush();
        var key = new Vec[u.Length];
        for (int i = 0; i < u.Length; i++)
        {
            b.Colour[i] *= 1 + .8f * (marks[i] - 1);
            key[i] = new(b.Cover[i], b.Shade[i] * (1 + .5f * (marks[i] - 1)), 1);
        }
        var map = Art.Size(Image(b.Colour, BoardSize), 101) * paint.Wash(101, l: .084);
        return (map, Art.Size(Image(key, BoardSize), 101));
    }

    static void Icing(Board b, Rng rng)
    {
        Vec cream = new(.95,.90,.76);
        var grain = Gaussian(rng.StandardNormal(b.Colour.Length), BoardSize, 2.2);
        double mean = grain.Average(), std = Sqrt(grain.Average(x => (x - mean) * (x - mean)));
        var mask = b.Shape([(0,.2), (.5,.2), (.5,1), (0,1)], -1);
        for (int i = 0; i < grain.Length; i++)
        {
            grain[i] /= std;
            double u = b.U[i] + .185, v = b.V[i] - .585;
            double smear = Gauss((u * .82 - v * .57) / .052) * Gauss((u * .57 + v * .82) / .024);
            mask[i] *= Sat((smear + .20 * grain[i] - .42) * 6);
        }
        b.Lay(mask, i => cream * (.9 + .07 * Clamp(grain[i], -1.5, 1.5)), .3, .004, 1.5);
        ReadOnlySpan<(double U, double V, double W, double H, int Turn)> chips =
        [
            (.205,.512,.021,.014,25), (.31,.712,.017,.012,-30), (-.305,.642,.019,.013,12), (-.262,.418,.017,.011,-18),
            (.232,.352,.019,.012,40), (-.098,.318,.015,.010,-35), (.142,.662,.013,.010,8), (-.345,.492,.014,.011,55),
            (.086,.402,.012,.009,-10), (-.215,.742,.015,.010,30), (.395,.455,.014,.010,-22), (-.135,.862,.012,.009,15)
        ];
        foreach (var (cu, cv, w, h, turn) in chips)
        {
            double c = Cos(Rad(turn)), s = Sin(Rad(turn));
            var jitter = rng.Uniform(.75, 1.2, 4);
            UV[] corners = [(-w * jitter[0],-h), (w,-h * jitter[1]), (w * jitter[2],h), (-w,h * jitter[3])];
            var a = b.Shape(Array.ConvertAll(corners, q => new UV(cu + q.U * c - q.V * s, cv + q.U * s + q.V * c)));
            Vec tint = cream * rng.Uniform(.9, 1);
            b.Lay(a, _ => tint, .34, .004, 1.2);
        }
    }
}
