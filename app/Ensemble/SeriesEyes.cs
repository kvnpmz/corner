using static Gia.Model;
using static Gia.Bones;
using static System.Math;

namespace Gia;

public static class SeriesEyes
{
    public static IReadOnlyDictionary<string, Vec> Irises { get; } = new Dictionary<string, Vec>
    {
        ["M"] = (132,100,62), ["G"] = (126,180,222), ["D"] = (100,156,94), ["E"] = (106,80,63),
        ["I"] = (83,133,121), ["O"] = (78,56,44), ["R"] = (139,112,67), ["X"] = (105,138,132),
        ["B"] = (98,63,39), ["S"] = (135,167,100), ["P"] = (106,145,186), ["C"] = (89,60,37),
        ["J"] = (109,76,48), ["V"] = (127,149,174), ["L"] = (119,82,51), ["K"] = (143,108,64),
        ["N"] = (95,71,48), ["A"] = (93,129,154), ["F"] = (122,90,51)
    };

    /// Return the series eye, keeping the two highlights and mixing back a little of the original sclera.
    public static RawMap Eyes(string key) => Eyes(Irises[key]);

    public static RawMap Eyes(Vec iris)
    {
        const int size = 384;
        var pixels = new byte[size * size * 3];
        int k = 0;
        for (int j = 0; j < size; j++)
            for (int i = 0; i < size; i++)
            {
                double x = (i - 192) / 192.0, y = (j - 192) / 192.0;
                double r = double.Hypot(x, y), a = Atan2(y, x);
                double first = (x + .115) * (x + .115) + (y + .14) * (y + .14);
                double second = (x - .152) * (x - .152) + (y - .081) * (y - .081);
                double grain = Sin(41 * a + .5 * Cos(13 * a)), ray = Cos(97 * a);
                double ring = Max(.80 + .17 * grain + .11 * ray - .55 * Sat((r - .29) / .046) + .24 * y, .12);
                double baseRing = .82 + .2 * grain + .14 * ray - .45 * Sat((r - .295) / .044);
                Vec normal = new Vec(102,64,34) * baseRing, red = new Vec(138,13,19) * ring;
                if (r >= .35)
                {
                    double t = Sat((r - .36) * 1.8);
                    normal = new(217 - 70 * t, 145 - 86 * t, 128 - 74 * t);
                    t = Sat((r - .37) * 1.68);
                    double v = Sat(.51 - y);
                    double branch = Gauss(Sin(12 * a + 1.1 * Sin(9 * r + 2 * a) + .4 * Sin(29 * r)) / .095) * t;
                    red = new(255 - 51 * t * t - 12 * v - 39 * branch, 32 - 19 * t - 9 * v, 40 - 19 * t - 8 * v);
                }
                if (r < .175) normal = (21,11,12);
                if (r < .193) red = (17,5,9);
                if (first < .046 * .046) normal = (255,224,190);
                if (first < .062 * .062) red = (255,244,220);
                if (second < .024 * .024) red = (255,136,99);
                bool shell = r is >= .193 and < .35 && first >= .062 * .062 && second >= .024 * .024;
                for (int channel = 0; channel < 3; channel++)
                {
                    int basis = unchecked((byte)(int)normal[channel]);
                    float mid = (basis + (int)Clamp(red[channel], 0, 255)) * .5f;
                    if (r >= .35) mid += .28f * (basis - mid);
                    float value = shell ? (float)(iris[channel] * ring) : MathF.Round(mid);
                    pixels[k++] = (byte)Clamp(value, 0, 255);
                }
            }
        return new(size, size, pixels);
    }
}

public static partial class Shirts
{
    public const string Words = "NO PLANS\nTODAY";

    /// Letter a shirt at a two-to-one aspect ratio with the original 14-pixel row spacing.
    public static RawMap Artwork(string key, string text = Words, int size = 118)
    {
        const int w = 768, h = 384;
        (string cloth, string ink) = key switch
        {
            "M" => ("1e1d29","fff4dc"), "G" => ("fffbf0","2c2230"),
            _ => throw new Failure($"{key}: supply a shirt design")
        };
        var font = Lettering.Font(size, true);
        string[] rows = text.Split('\n');
        int spacing = font.Bounds("A","la").Bottom + 14;
        double top = 191 - (rows.Length - 1) * spacing * .5;
        byte[] mask = new byte[w * h], pixels = new byte[w * h * 3];
        foreach (var row in rows)
        {
            var bounds = font.Bounds(row, "mm");
            font.Draw(mask, w, 384 + bounds.OffsetX, (int)top + bounds.Baseline, row);
            top += spacing;
        }
        byte[] front = Page.Ink(ink), back = Page.Ink(cloth);
        for (int i = 0; i < mask.Length; i++)
            for (int j = 0; j < 3; j++)
                pixels[3 * i + j] = (byte)((mask[i] * front[j] + (255 - mask[i]) * back[j] + 127) / 255);
        return new(w, h, pixels);
    }
}
