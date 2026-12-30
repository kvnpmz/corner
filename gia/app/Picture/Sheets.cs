using SkiaSharp;
using System.Text;

namespace Gia;

public sealed record Sheet(int Width, int Height, byte[] Png);

public sealed unsafe partial class FilmFont
{
    /// Return a hinted whole-pixel advance for an unshaped label.
    internal int LabelAdvance(Rune letter)
    {
        lock (sync)
        {
            ObjectDisposedException.ThrowIf(face == 0, this);
            Check(FT_Load_Glyph(face,FT_Get_Char_Index(face,(nuint)letter.Value),0));
            Check(FT_Get_Glyph(((FaceInfo*)face)->Slot,out var glyph));
            try { return (int)(((Bitmap*)glyph)->AdvanceX >> 16); }
            finally { FT_Done_Glyph(glyph); }
        }
    }
}

public static class Sheets
{
    private static readonly Lazy<FilmFont> Label = new(() => new FilmFont(
        Files.Inside(Program.Home, "library", "fonts", "Aileron-Regular.ttf"), 13));

    private static int Pixels(int width, int height)
    {
        if (width <= 0 || height <= 0 || (long)width*height > 64_000_000) throw new Failure("Invalid picture dimensions");
        return width * height;
    }

    /// Encode one picture at its own resolution without labels or borders.
    public static Sheet Plain(byte[] rgb, int width, int height) =>
        new(width,height,Encode(rgb,width,height,SKEncodedImageFormat.Png,100));

    internal static byte[] Encode(byte[] rgb, int width, int height, SKEncodedImageFormat format, int quality)
    {
        if (rgb.Length != 3*Pixels(width,height)) throw new Failure("Expected a complete RGB picture");
        var info = new SKImageInfo(width, height, SKColorType.Rgba8888, SKAlphaType.Opaque);
        using var bitmap = new SKBitmap(info);
        var dest = bitmap.GetPixelSpan();
        for (int i = 0, j = 0; i < rgb.Length; i += 3, j += 4)
        {
            dest[j] = rgb[i];
            dest[j+1] = rgb[i+1];
            dest[j+2] = rgb[i+2];
            dest[j+3] = 255;
        }
        using var encoded = bitmap.Encode(format, quality) ?? throw new Failure($"{format} encoding failed");
        return encoded.ToArray();
    }

    private static void Caption(byte[] page, int width, int height, int x, int y, string words)
    {
        var font = Label.Value;
        var letters = new List<(string Text,int X,int Baseline)>();
        int start = x, top = height, end = x, bottom = y, pen = x;
        foreach (var letter in words.EnumerateRunes())
        {
            var text = letter.ToString();
            var bounds = font.Bounds(text,"la");
            letters.Add((text,pen+4,y+2+bounds.Baseline));
            start = Math.Min(start,pen+bounds.Left);
            top = Math.Min(top,y+bounds.Top);
            bottom = Math.Max(bottom,y+bounds.Bottom+5);
            end = Math.Max(end,pen+bounds.Right+8);
            pen += font.LabelAdvance(letter);
        }
        start = Math.Max(0,start);
        top = Math.Max(0,top);
        end = Math.Min(width,Math.Max(end,pen+8));
        bottom = Math.Min(height,bottom);
        if (start >= end || top >= bottom) return;
        int stride = end - start;
        var alpha = new byte[(bottom-top)*stride];
        foreach (var letter in letters) font.Draw(alpha,stride,letter.X-start,letter.Baseline-top,letter.Text);
        for (int row = top, pos = 0; row < bottom; row++)
            for (int i = start, at = (row*width+start)*3; i < end; i++, at += 3)
                page[at] = page[at+1] = page[at+2] = alpha[pos++];
    }

    /// Place the requested labels on pre-sized pictures with two pixels between adjacent cells.
    public static Sheet Page(IEnumerable<byte[]> pictures, IReadOnlyList<string> labels, int width, int height,
                             bool wide = false, int group = 1)
    {
        var (columns, w, h) = Selections.Layout(labels.Count, width, height, wide, group);
        int stepX = w+Selections.Gap, stepY = h+Selections.Gap;
        int targetWidth = columns*stepX-Selections.Gap, targetHeight = ((labels.Count-1)/columns+1)*stepY-Selections.Gap;
        var page = new byte[3*Pixels(targetWidth, targetHeight)];
        for (int i = 0; i < page.Length; i += 3)
        {
            page[i] = 0x17;
            page[i+1] = 0x1a;
            page[i+2] = 0x20;
        }
        using var source = pictures.GetEnumerator();
        for (int i = 0; i < labels.Count; i++)
        {
            if (!source.MoveNext() || source.Current.Length != w*h*3)
                throw new Failure($"Expected picture {i+1} at {w}x{h}");
            int x = i%columns*stepX, y = i/columns*stepY;
            for (int j = 0; j < h; j++)
                source.Current.AsSpan(j*w*3, w*3).CopyTo(page.AsSpan(((y+j)*targetWidth+x)*3));
            Caption(page, targetWidth, targetHeight, x, y, labels[i]);
        }
        if (source.MoveNext()) throw new Failure("More pictures than labels");
        return Plain(page, targetWidth, targetHeight);
    }

    public static byte[] Crop(byte[] rgb, int width, int height, (int X, int Y, int W, int H) crop)
    {
        var (x,y,w,h) = crop;
        if (rgb.Length != 3*Pixels(width,height) || x < 0 || y < 0 || w < 1 || h < 1 || x > width-w || y > height-h)
            throw Failure.Usage($"the crop must lie inside the {width}x{height} picture");
        var output = new byte[w*h*3];
        for (int j = 0; j < h; j++) rgb.AsSpan(((y+j)*width+x)*3, w*3).CopyTo(output.AsSpan(j*w*3));
        return output;
    }

    private const int Precision = 22;
    private static (int First, int[] Weights)[] Filter(int source, int target, bool box, bool cubic)
    {
        static double Sinc(double x) => x == 0 ? 1 : Math.Sin(Math.PI*x)/(Math.PI*x);
        double scale = (double)source / target, stretch = Math.Max(1, scale), span = stretch*(box ? .5 : cubic ? 2 : 3);
        var result = new (int, int[])[target];
        for (int i = 0; i < target; i++)
        {
            double centre = (i+.5)*scale;
            int first = Math.Max(0,(int)(centre-span+.5)), last = Math.Min(source,(int)(centre+span+.5));
            var values = new double[last-first];
            double total = 0;
            for (int j = first; j < last; j++)
            {
                double x = (j-centre+.5)/stretch;
                double distance = Math.Abs(x);
                double weight = box ? x is > -.5 and <= .5 ? 1 : 0 :
                    cubic ? distance < 1 ? (1.5*distance-2.5)*distance*distance+1 :
                        distance < 2 ? (((distance-5)*distance+8)*distance-4)*-.5 : 0 :
                    x is >= -3 and < 3 ? Sinc(x)*Sinc(x/3) : 0;
                total += values[j-first] = weight;
            }
            result[i] = (first, Array.ConvertAll(values, weight =>
                (int)Math.Round(weight / total * (1<<Precision), MidpointRounding.AwayFromZero)));
        }
        return result;
    }

    /// Resample with independent horizontal and vertical Lanczos passes.
    public static byte[] Resize(byte[] rgb, int width, int height, int w, int h) => Resize(rgb, width, height, w, h, false);

    internal static byte[] Resize(byte[] rgb, int width, int height, int w, int h, bool box, bool cubic = false)
    {
        if (rgb.Length != 3*Pixels(width, height)) throw new Failure("Expected a complete RGB picture");
        Pixels(w, h);
        if (width != w && height > h && height-h > 2*(width-w))
            return Resize(Resize(rgb,width,height,width,h,box,cubic),width,h,w,h,box,cubic);
        const int half = 1 << (Precision-1);
        if (width != w)
        {
            var horizontal = Filter(width, w, box, cubic);
            var rows = GC.AllocateUninitializedArray<byte>(3*Pixels(w,height));
            for (int row = 0, offset = 0; row < height; row++)
                foreach (var (start, weights) in horizontal)
                {
                    int r = half, g = half, b = half, at = (row*width+start)*3;
                    foreach (int k in weights)
                    {
                        r += rgb[at++]*k;
                        g += rgb[at++]*k;
                        b += rgb[at++]*k;
                    }
                    rows[offset++] = (byte)Math.Clamp(r>>Precision, 0, 255);
                    rows[offset++] = (byte)Math.Clamp(g>>Precision, 0, 255);
                    rows[offset++] = (byte)Math.Clamp(b>>Precision, 0, 255);
                }
            rgb = rows;
        }
        if (height == h) return rgb;
        var vertical = Filter(height, h, box, cubic);
        var target = GC.AllocateUninitializedArray<byte>(3*w*h);
        int index = 0;
        foreach (var (start, weights) in vertical)
            for (int col = 0; col < w*3; col++)
            {
                int c = half, at = start*w*3+col;
                foreach (int k in weights) { c += rgb[at]*k; at += w*3; }
                target[index++] = (byte)Math.Clamp(c>>Precision, 0, 255);
            }
        return target;
    }
}
