using SkiaSharp;

namespace Gia;

public sealed partial class Page
{
    static (int First,int[] Weights)[] Taps(int source,int target) =>
        Filter(source,target).Select(pair => (pair.First,System.Array.ConvertAll(pair.Weights,
            v => (int)Math.Round(v*(1<<22),MidpointRounding.AwayFromZero)))).ToArray();

    /// Scale a decoded review frame with the same two cubic passes as the original contact sheets.
    internal void Picture(byte[] source,int x,int y,int w,int h)
    {
        const int width = Stillness.Width, height = Stillness.Height, half = 1<<21;
        if (w == width && h == height)
        {
            for (int row = 0; row < h; row++)
                source.AsSpan(row*w*3,w*3).CopyTo(pixels.AsSpan(((y+row)*Width+x)*3));
            return;
        }
        var across = Taps(width,w);
        var down = Taps(height,h);
        var resized = GC.AllocateUninitializedArray<byte>(height*w*3);
        int index = 0;
        for (int row = 0; row < height; row++)
            foreach (var (start,weights) in across)
            {
                int r = half,g = half,b = half, at = (row*width+start)*3;
                foreach (int k in weights)
                {
                    r += source[at++]*k;
                    g += source[at++]*k;
                    b += source[at++]*k;
                }
                resized[index++] = (byte)Math.Clamp(r>>22,0,255);
                resized[index++] = (byte)Math.Clamp(g>>22,0,255);
                resized[index++] = (byte)Math.Clamp(b>>22,0,255);
            }
        foreach (var (start,weights) in down)
        {
            int target = (y++*Width+x)*3;
            for (int j = 0; j < 3*w; j++)
            {
                int value = half, at = start*3*w+j;
                foreach (int k in weights) { value += resized[at]*k; at += 3*w; }
                pixels[target++] = (byte)Math.Clamp(value>>22,0,255);
            }
        }
    }

    internal void Label(FilmFont font,string text,int x,int y,string color)
    {
        if (text.Length == 0) return;
        var bounds = font.Bounds(text,"la");
        int left = Math.Max(0,x+bounds.Left), top = Math.Max(0,y+bounds.Top);
        int width = Math.Min(Width,x+bounds.Right)-left, height = Math.Min(Height,y+bounds.Bottom)-top;
        if (width <= 0 || height <= 0) return;
        var alpha = new byte[width*height];
        font.Draw(alpha,width,x-left,y+bounds.Baseline-top,text);
        var ink = Ink(color);
        for (int row = 0, i = 0; row < height; row++)
        {
            int at = ((row+top)*Width+left)*3;
            for (int col = 0; col < width; col++)
            {
                int opacity = alpha[i++];
                for (int c = 0; c < 3; c++,at++)
                    pixels[at] = (byte)((pixels[at]*(255-opacity)+ink[c]*opacity+127)/255);
            }
        }
    }

    /// Keep all three colour channels at full resolution on the review pages.
    internal byte[] Jpeg()
    {
        using var bitmap = new SKBitmap(new SKImageInfo(Width,Height,SKColorType.Rgba8888,SKAlphaType.Opaque));
        var data = bitmap.GetPixelSpan();
        for (int i = 0,j = 0; i < pixels.Length; i += 3,j += 4)
        {
            data[j] = pixels[i];
            data[j+1] = pixels[i+1];
            data[j+2] = pixels[i+2];
            data[j+3] = 255;
        }
        using var map = bitmap.PeekPixels();
        using var result = map.Encode(new SKJpegEncoderOptions(94,SKJpegEncoderDownsample.Downsample444,
            SKJpegEncoderAlphaOption.Ignore)) ?? throw new Failure("JPEG encoding failed");
        return result.ToArray();
    }
}
