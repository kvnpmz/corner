using SkiaSharp;

namespace Gia;

/// Painting operations use single precision with the source engine's cell coverage and accumulation order.
public static class Art
{
    public static PaintMap Read(string path) => Decode(File.ReadAllBytes(path));

    public static PaintMap Decode(byte[] bytes)
    {
        var info = SKBitmap.DecodeBounds(bytes);
        if (info.Width <= 0 || info.Height <= 0 || (long)info.Width * info.Height > 64_000_000)
            throw new InvalidDataException("Unreadable or oversized image");
        using var bitmap = SKBitmap.Decode(bytes, new SKImageInfo(info.Width,info.Height,SKColorType.Rgba8888,SKAlphaType.Unpremul))
            ?? throw new InvalidDataException("Unreadable image");
        var rgb = new float[info.Width*info.Height*3];
        var pixels = bitmap.GetPixelSpan();
        for (int y = 0, i = 0; y < info.Height; y++)
            for (int x = 0, j = y*bitmap.RowBytes; x < info.Width; x++, j+=4)
            {
                rgb[i++] = pixels[j]/255f;
                rgb[i++] = pixels[j+1]/255f;
                rgb[i++] = pixels[j+2]/255f;
            }
        return new(info.Width,info.Height,rgb);
    }

    internal static byte Pixel(float value) => (byte)(Math.Clamp(value*.5f,0,1)*255f+.5f);
    internal static byte Pixel(double value) => (byte)(Math.Clamp(value*.5,0,1)*255+.5);

    /// Reverse rows and halve the values for the shader which doubles them at lookup.
    public static byte[] Pixels(PaintMap image)
    {
        var bytes = new byte[image.Data.Length];
        int n = image.Width*image.Channels;
        for (int y = 0; y < image.Height; y++)
        {
            int start = (image.Height-y-1)*n;
            for (int i = 0; i < n; i++) bytes[y*n+i] = Pixel(image.Data[start+i]);
        }
        foreach (var (index,value,pixel) in image.Rounding)
            if (image.Data[index] == value) bytes[(image.Height-1-index/n)*n+index%n] = pixel;
        return bytes;
    }

    static (int At, float Weight)[][] Cover(int source, int target)
    {
        double scale = 1.0/((double)target/source);
        var all = new (int,float)[target][];
        for (int d = 0; d < target; d++)
        {
            double first = d*scale, last = first+scale, cell = Math.Min(scale, source-first);
            int b = Math.Min((int)Math.Floor(last),source-1), a = Math.Min((int)Math.Ceiling(first),b);
            var entries = new List<(int,float)>();
            if (a-first > 1e-3) entries.Add((a-1,(float)((a-first)/cell)));
            for (int k = a; k < b; k++) entries.Add((k,(float)(1/cell)));
            if (last-b > 1e-3) entries.Add((b,(float)(Math.Min(Math.Min(last-b,1),cell)/cell)));
            all[d] = entries.ToArray();
        }
        return all;
    }

    static float[] Blocks(PaintMap im, int w, int h, int fx, int fy)
    {
        int c = im.Channels;
        var a = new float[w*h*c];
        float scale = 1f/(fx*fy);
        for (int y = 0, m = 0; y < h; y++)
            for (int x = 0; x < w; x++)
                for (int ch = 0; ch < c; ch++)
                {
                    int offset = (y*fy*im.Width+x*fx)*c+ch;
                    float Value(int i) => im.Data[offset + (i/fx*im.Width + i%fx)*c];
                    float t = 0;
                    int k = 0;
                    for (; k+4 <= fx*fy; k+=4) t += Value(k)+Value(k+1)+Value(k+2)+Value(k+3);
                    for (; k < fx*fy; k++) t += Value(k);
                    a[m++] = t*scale;
                }
        return a;
    }

    static float[] Gather(PaintMap im, int w, int h)
    {
        var xs = Cover(im.Width,w);
        var ys = Cover(im.Height,h);
        int c = im.Channels;
        var rows = new float[im.Height*w*c];
        for (int y = 0, m = 0; y < im.Height; y++)
            for (int x = 0; x < w; x++)
                for (int channel = 0; channel < c; channel++)
                {
                    float s = 0;
                    foreach (var (k,weight) in xs[x]) s += im.Data[(y*im.Width+k)*c+channel]*weight;
                    rows[m++] = s;
                }
        var output = new float[h*w*c];
        for (int y = 0; y < h; y++)
            foreach (var (k,weight) in ys[y])
                for (int i = 0; i < w*c; i++) output[y*w*c+i] += rows[k*w*c+i]*weight;
        return output;
    }

    static (int A,int B,float F)[] Place(int source, int target, bool centred)
    {
        var taps = new (int,int,float)[target];
        double grow = (double)target/source, step = centred ? (double)source/target : 1.0/grow;
        for (int i = 0; i < target; i++)
        {
            double x = centred ? (i+.5)*step-.5 : i*step;
            int cell = (int)Math.Floor(x);
            float f = (float)((i+1)-(cell+1)*grow);
            taps[i] = (Math.Clamp(cell,0,source-1),Math.Clamp(cell+1,0,source-1),
                       centred ? (float)(x-cell) : f <= 0 ? 0 : f-MathF.Floor(f));
        }
        return taps;
    }

    static float[] Enlarge(PaintMap im, int w, int h, bool centred)
    {
        var xt = Place(im.Width,w,centred);
        var yt = Place(im.Height,h,centred);
        int c = im.Channels;
        var rows = new float[im.Height*w*c];
        var output = new float[h*w*c];
        float Lerp(float a, float b, float f) => centred ? MathF.FusedMultiplyAdd(b-a,f,a) : a*(1-f)+b*f;
        for (int y = 0, m = 0; y < im.Height; y++)
            foreach (var (a,b,f) in xt)
                for (int k = 0, p = y*im.Width*c; k < c; k++)
                {
                    float first = im.Data[p+a*c+k];
                    rows[m++] = !centred && a == im.Width-1 ? first : Lerp(first,im.Data[p+b*c+k],f);
                }
        for (int y = 0; y < h; y++)
        {
            var (a,b,f) = yt[y];
            for (int i = 0; i < w*c; i++) output[y*w*c+i] = Lerp(rows[a*w*c+i],rows[b*w*c+i],f);
        }
        return output;
    }

    public static PaintMap Size(PaintMap image, int w, int? h = null)
    {
        int height = h ?? w;
        if (w <= 0 || height <= 0) throw new ArgumentOutOfRangeException(nameof(w));
        double sx = 1/((double)w/image.Width), sy = 1/((double)height/image.Height);
        float[] result = (image.Width == w && image.Height == height) ? [..image.Data] :
            sx < 1 || sy < 1 ? Enlarge(image,w,height,false) :
            Math.Abs(sx-Math.Round(sx)) < 2.220446049250313e-16 && Math.Abs(sy-Math.Round(sy)) < 2.220446049250313e-16 ?
            Blocks(image,w,height,(int)Math.Round(sx),(int)Math.Round(sy)) : Gather(image,w,height);
        return new(w,height,result,image.Channels);
    }

    public static PaintMap Spread(PaintMap image, int w, int? h = null)
    {
        int height = h ?? w;
        if (image.Channels != 1 || Math.Min(w,height) < 1) throw new ArgumentException("Expected a scalar field");
        return new(w,height,image.Width == w && image.Height == height ? [..image.Data] : Enlarge(image,w,height,true),1);
    }
}
