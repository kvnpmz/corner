using static Gia.Model;
using static System.Math;

namespace Gia;

public static partial class Suit
{
    static double Cubic(double a, double b, double c, double d, double t) =>
        b + t * (c - a + t * (2 * (a - b) + c - d + t * (-a + b - c + d)));

    static int Sample(byte[] pixels, int stride, int i, double dx, double dy)
    {
        double Row(int j) => Cubic(pixels[j - 4], pixels[j], pixels[j + 4], pixels[j + 8], dx);
        return (int)Clamp(Cubic(Row(i - stride), Row(i), Row(i + stride), Row(i + 2 * stride), dy), 0, 255);
    }

    internal static byte[] TieLettering()
    {
        const int w = 576, n = w * 2;
        var font = Lettering.Font(118, true);
        byte[] mask = new byte[n * n];
        string[] words = ["NO", "PLANS", "TODAY"];
        for (int i = 0; i < words.Length; i++)
        {
            var text = words[i];
            var bounds = font.Bounds(text, "mm");
            int x = w + bounds.OffsetX, y = w - 150 + 150 * i + bounds.Baseline;
            font.Draw(mask, n, x, y, text, 2);
            font.Draw(mask, n, x, y, text);
        }
        byte[] rgba = new byte[n * n * 4];
        for (int i = 0; i < mask.Length; i++)
        {
            int a = mask[i];
            if (a == 0) continue;
            rgba[4 * i] = (byte)((243 * a + 127) / 255);
            rgba[4 * i + 1] = (byte)((231 * a + 127) / 255);
            rgba[4 * i + 2] = (byte)((193 * a + 127) / 255);
            rgba[4 * i + 3] = (byte)a;
        }
        foreach (var (offset, thickness) in new[] { (-262,7), (-240,4), (240,4), (262,7) })
            for (int y = w + offset - (thickness - 1) / 2; y <= w + offset + thickness / 2; y++)
                for (int x = w - 250; x <= w + 250; x++)
                {
                    int k = 4 * (y * n + x);
                    rgba[k] = 201;
                    rgba[k + 1] = 162;
                    rgba[k + 2] = 87;
                    rgba[k + 3] = 255;
                }
        return rgba;
    }

    internal static byte[] TiePainting()
    {
        const int w = 576, h = 1728, n = w * 2;
        var page = new Page(w, h, "1e1627");
        for (int i = -h; i < w + h; i += 20) page.Line([i, 0, i + h, h], "291f37", 5);
        var image = page.Bytes.ToArray();
        var rgba = TieLettering();
        double c = Round(Cos(Rad(-9)), 15), s = Round(Sin(Rad(-9)), 15);
        double offsetX = c * -w + s * -w + w, offsetY = -s * -w + c * -w + w;
        int start = (int)Round(h * .60) - w;
        for (int y = 0; y < n; y++)
            for (int x = w / 2; x < w / 2 + w; x++)
            {
                double ux = c * (x + .5) + s * (y + .5) + offsetX - .5;
                double uy = -s * (x + .5) + c * (y + .5) + offsetY - .5;
                int a = (int)Floor(ux), b = (int)Floor(uy);
                if (a < 1 || b < 1 || a + 2 >= n || b + 2 >= n) continue;
                int k = 4 * (b * n + a);
                int alpha = Sample(rgba, n * 4, k + 3, ux - a, uy - b);
                if (alpha == 0) continue;
                int dest = 3 * ((y + start) * w + x - w / 2);
                for (int j = 0; j < 3; j++)
                {
                    int channel = Sample(rgba, n * 4, k + j, ux - a, uy - b);
                    int colour = Min(255, 255 * channel / alpha);
                    image[dest + j] = (byte)((image[dest + j] * (255 - alpha) + colour * alpha + 127) / 255);
                }
            }
        return image;
    }

    public static PaintMap Tie(Painter paint)
    {
        var tone = ClothTone(96, 288);
        var source = new PaintMap(576, 1728, Array.ConvertAll(TiePainting(), x => x / 255f));
        var result = Art.Size(source, 96, 288);
        for (int i = 0; i < result.Data.Length; i++) result.Data[i] *= 1 + .6f * (tone[i / 3] - 1);
        return result * paint.Wash(96, 288, l: .06);
    }

    internal static Page PaperPainting()
    {
        const int n = 512;
        var page = new Page(n, n, "eab23c");
        for (int y = 0; y < n; y += 64)
            for (int x = -64; x < n + 64; x += 32)
            {
                page.Line([x,y+64, x+32,y, x+64,y+64], "f7cf62", 9);
                page.Line([x+6,y+64, x+38,y, x+70,y+64], "c98d27", 5);
            }
        const double stripe = 19.0 / 132;
        page.Rectangle([0,n - Round(stripe * n),n,n], "d2262f");
        foreach (var (at, thickness, colour) in new[] { (stripe,12,"ffdf7c"), (stripe + .02,5,"b9791e"), (.018,12,"ffdf7c") })
            page.Line([0,n - at * n,n,n - at * n], colour, thickness);
        return page;
    }

    public static PaintMap Paper(Painter paint) => Art.Size(PaperPainting().Image, 64) * paint.Wash(64, l: .07);
}
