namespace Gia;

public sealed record SubtitlePlate(int Width, int Height, byte[] Colour, byte[] Opacity);

public static partial class Subtitles
{
    static readonly Dictionary<(string Text, int Scale), SubtitlePlate> plates = [];
    static readonly Dictionary<string, (int[] Letters, int[] Outline)> cores = [];

    /// Size of the text area with its centre on the same pixel grid at full and half resolution.
    public static (int Width, int Height) Extent(string text)
    {
        var rows = text.Split('\n');
        return (4 * (int)Math.Ceiling(rows.Max(TextWidth) / 4), Leading * rows.Length);
    }

    static byte[] Shadow(byte[] mask, int width, int height)
    {
        const int passes = 3;
        const int one = 1 << 24;
        float variance = 7f * 7 / passes;
        int radius = (int)(MathF.Sqrt(12 * variance + 1) / 2 - .5f);
        float edge = (2 * radius + 1) * (radius * (radius + 1) - 3 * variance)
            / (6 * (variance - (radius + 1) * (radius + 1)));
        int central = (int)(one / (2 * (radius + edge) + 1));
        int outer = (one - (2 * radius + 1) * central) / 2;
        var input = (byte[])mask.Clone();
        var output = new byte[input.Length];
        void Blur(int rows, int size, int rowStep, int step)
        {
            for (int pass = 0; pass < passes; pass++)
            {
                for (int row = 0; row < rows; row++)
                {
                    int start = row * rowStep;
                    int sum = (radius + 1) * input[start];
                    for (int i = 1; i <= radius; i++) sum += input[start + i * step];
                    int left = input[start];
                    for (int x = 0; x < size; x++)
                    {
                        int right = input[start + Math.Min(x + radius + 1, size - 1) * step];
                        uint value = (uint)sum * (uint)central + (uint)(left + right) * (uint)outer;
                        output[start + x * step] = (byte)((value + one / 2) >> 24);
                        left = input[start + Math.Max(0, x - radius) * step];
                        sum += right - left;
                    }
                }
                (input, output) = (output, input);
            }
        }
        Blur(height, width, width, 1);
        Blur(width, height, 1, width);
        return input;
    }

    /// Build the letters, outline and soft shadow, pooling premultiplied colour for small previews.
    public static SubtitlePlate Plate(string text, int shrink = 1)
    {
        Data.Require(shrink is >= 1 and <= Width, "subtitles", "choose a preview scale from 1 to 720");
        lock (plates)
            if (plates.TryGetValue((text, shrink), out var plate)) return plate;
        var extent = Extent(text);
        int RoundUp(int n) => (n + 2 * Margin + shrink - 1) / shrink * shrink;
        int width = RoundUp(extent.Width), height = RoundUp(extent.Height);
        byte[] letters = new byte[checked(width * height)], outline = new byte[letters.Length];
        var rows = text.Split('\n');
        for (int i = 0; i < rows.Length; i++)
        {
            string row = rows[i];
            int left = (int)Math.Round((width - TextWidth(row)) / 2);
            int baseline = Margin + Leading * i + (int)Math.Round(.76 * Leading);
            font.Value.Draw(letters, width, left, baseline, row);
            font.Value.Draw(outline, width, left, baseline, row, Stroke);
        }
        var shadow = Shadow(outline, width, height);
        int w = width / shrink, h = height / shrink, area = shrink * shrink;
        var pixels = new byte[checked(w * h * 3)];
        var opacity = new byte[w * h];
        static byte Byte(double value) => (byte)Math.Round(Math.Clamp(value, 0, 255));
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                double red = 0, green = 0, blue = 0, alpha = 0;
                for (int dy = 0; dy < shrink; dy++)
                {
                    int k = (y * shrink + dy) * width + x * shrink;
                    double rowAlpha = 0;
                    for (int dx = 0; dx < shrink; dx++, k++)
                    {
                        double a = 1 - (1 - .6 * (shadow[k] / 255d)) * (1 - outline[k] / 255d);
                        double amount = shrink == 1 ? 1 : a, white = letters[k] / 255d;
                        red += amount * (14 + white * 241);
                        green += amount * (11 + white * 244);
                        blue += amount * (10 + white * 245);
                        rowAlpha += a;
                    }
                    alpha += rowAlpha;
                }
                double shown = alpha / area, divisor = shrink == 1 ? 1 : Math.Max(shown, 1e-6);
                int offset = y * w + x;
                pixels[3 * offset] = Byte(red / area / divisor);
                pixels[3 * offset + 1] = Byte(green / area / divisor);
                pixels[3 * offset + 2] = Byte(blue / area / divisor);
                opacity[offset] = Byte(255 * shown);
            }
        lock (plates)
        {
            if (plates.Count >= 256) plates.Clear();
            return plates[(text, shrink)] = new(w, h, pixels, opacity);
        }
    }

    /// Find the solid interiors of the white letters and their dark outline.
    public static (int[] Letters, int[] Outline) Cores(string text)
    {
        lock (cores)
            if (cores.TryGetValue(text, out var saved)) return saved;
        var plate = Plate(text);
        List<int> letters = [], outline = [];
        for (int i = 0; i < plate.Opacity.Length; i++)
        {
            if (plate.Opacity[i] < 254) continue;
            int green = plate.Colour[3 * i + 1];
            if (green >= 250) letters.Add(i);
            if (green <= 16) outline.Add(i);
        }
        lock (cores)
        {
            if (cores.Count >= 256) cores.Clear();
            return cores[text] = (letters.ToArray(), outline.ToArray());
        }
    }
}
