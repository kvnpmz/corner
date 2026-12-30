using static System.Math;

namespace Gia;

public static partial class StageMaps
{
    const int Size = 1024;

    /// Brush the three layers of locks on Marv's close-up hair painting.
    internal static byte[] Sable()
    {
        var rng = new Rng(157);
        var pixels = new Page(Size, Size, "34221c").Bytes.ToArray();
        int[] strokes = [440, 700, 1020];
        double[] lengths = [1.1, .88, .48], widths = [1, .37, .13];
        byte[] light = [97, 68, 51], dark = [21, 13, 14];
        (double Offset, double Scale, int Opacity)[] stripes = [(0, 1, 82), (.96, .13, 58), (-.6, .07, 65)];
        var q = new UV[23];
        var points = new UV[46];
        var wave = Enumerable.Range(0, 23).Select(i => Sin(PI * Batch.At(i, 23))).ToArray();
        for (int step = 0; step < strokes.Length; step++)
            for (int stroke = 0; stroke < strokes[step]; stroke++)
            {
                double x = rng.Uniform(20, 1004), y = rng.Uniform(20, 1004);
                double a = -1.05 + .37 * Sin(.012*x + .009*y) - .86 * Tanh((x - 524) / 140) + rng.Normal(0, .12);
                if (y < 430) a = -1.74 + .37 * Sin(x*.014) - .85 * Tanh((x - 500) / 230) + rng.Normal(0, .13);
                UV d = new(Cos(a), Sin(a)), n = new(-d.V, d.U);
                double length = rng.Uniform(68, 204) * lengths[step];
                double width = length * rng.Uniform(.065, .192) * widths[step];
                double curve = rng.Uniform(-.18, .13);
                for (int i = 0; i < q.Length; i++)
                    q[i] = new UV(x, y) + (Batch.At(i,23) - .42) * length * d + wave[i] * length * curve * n;
                byte[] color = rng.Uniform() < .48 ? light : dark;
                foreach (var (offset, scale, alpha) in stripes)
                {
                    for (int i = 0; i < q.Length; i++)
                    {
                        UV p = q[i] + offset * width * n;
                        UV delta = n * width * scale * Pow(wave[i], .82) * (1.3 - Batch.At(i,23)*.6);
                        points[i] = p - delta;
                        points[^(i+1)] = p + delta;
                    }
                    Stroke(pixels, points, color, alpha);
                }
            }
        return pixels;
    }

    internal static void Coverage(UV[] points, int size, Action<int,int> pixel)
    {
        int top = (int)points.Min(p => p.V), bottom = (int)points.Max(p => p.V);
        Span<float> cuts = stackalloc float[46];
        Span<float> slopes = stackalloc float[46];
        for (int y = Max(0,top); y <= Min(size-1,bottom); y++)
        {
            int count = 0, horizon = size;
            for (int i = 0; i < points.Length; i++)
            {
                var p = points[i];
                var q = points[(i+1) % points.Length];
                int x0 = (int)p.U, x1 = (int)q.U, y0 = (int)p.V, y1 = (int)q.V;
                if (y < Min(y0,y1) || y > Max(y0,y1)) continue;
                if (y0 == y1) continue;
                float slope = (float)(x1-x0)/(y1-y0);
                float at = x0 + (y-y0)*slope;
                horizon = Min(horizon, (int)Floor(at + .5));
                if (y == Max(y0,y1) && y != bottom) continue;
                bool end = y == y0 || y == y1;
                if (end && Abs(slope) > 1)
                {
                    for (int j = 0; j < count; j++)
                    {
                        if (cuts[j] != at || slope * slopes[j] <= 0) continue;
                        int direction = Sign(slope) * (y == bottom ? -1 : 1);
                        float run = Min(Abs(slope),Abs(slopes[j]));
                        int next = (int)Floor(at + direction*run + .5);
                        if (Abs(next-at) > 1) cuts[j] = next-direction;
                        break;
                    }
                }
                cuts[count] = at;
                slopes[count++] = end ? slope : 0;
            }
            for (int i = 0; i < points.Length; i++)
            {
                if ((int)points[i].V != y) continue;
                int x0 = (int)points[i].U;
                int j = (i+1) % points.Length;
                if ((int)points[j].V != y)
                {
                    if (x0 >= 0 && x0 < size) pixel(x0,y);
                    continue;
                }
                int x1 = (int)points[j].U;
                int start = Min(x0,x1);
                if (start > 0 && top != bottom) start = Max(start,horizon);
                for (int x = Max(0,start); x <= Min(size-1,Max(x0,x1)); x++) pixel(x,y);
            }
            cuts[..count].Sort();
            for (int j = 0; j+1 < count; j+=2)
            {
                int first = Max(0,(int)Floor(cuts[j]+.5));
                int last = (int)CopySign(Ceiling(Abs(cuts[j+1])-.5),cuts[j+1]);
                for (int x = first; x <= Min(size-1,last); x++) pixel(x,y);
            }
        }
    }

    static void Stroke(byte[] pixels, UV[] points, byte[] color, int alpha)
    {
        int left = (int)points.Min(p => p.U), right = (int)points.Max(p => p.U);
        int top = (int)points.Min(p => p.V), bottom = (int)points.Max(p => p.V);
        int width = right - left + 1, height = bottom - top + 1;
        var mask = new bool[width * height];
        Coverage(points, Size, (x,y) =>
        {
            int k = (y-top)*width + x-left;
            if (mask[k]) return;
            mask[k] = true;
            int index = (y * Size + x) * 3;
            for (int j = 0; j < 3; j++)
                pixels[index+j] = (byte)((pixels[index+j] * (255 - alpha) + color[j] * alpha + 127) / 255);
        });
    }

    /// Apply three extended box passes in each direction at the original 0.84 pixel radius.
    internal static RawMap SableBlur(byte[] paint)
    {
        var temp = new byte[paint.Length];
        int stride = 3 * Size;
        for (int axis = 0; axis < 2; axis++)
            for (int pass = 0; pass < 3; pass++)
            {
                int step = axis == 0 ? 3 : stride;
                for (int y = 0; y < Size; y++)
                    for (int x = 0; x < stride; x++)
                    {
                        int i = y * stride + x;
                        int at = axis == 0 ? x/3 : y;
                        int a = at == 0 ? i : i-step, b = at == Size-1 ? i : i+step;
                        temp[i] = (byte)((paint[i]*7648 + (paint[a]+paint[b])*1176 + 5000) / 10000);
                    }
                (temp, paint) = (paint, temp);
            }
        return new(Size, Size, paint);
    }
}
