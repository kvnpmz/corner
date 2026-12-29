namespace Gia;

/// Draw three noise fields at different scales from a single stream.
public sealed class Painter(int seed = 1138)
{
    public Rng Random { get; } = new(seed);

    public PaintMap Wash(int w, int? h = null, double l = .065)
    {
        int height = h ?? w;
        float[] Field(int f)
        {
            int x = w/f, y = height/f;
            return Art.Spread(new PaintMap(x,y,Random.StandardNormalFloat(x*y),1),w,height).Data;
        }
        var a = Field(1);
        var b = Field(3);
        var c = Field(7);
        for (int i = 0; i < a.Length; i++) a[i] = 1 + (float)l*(a[i]+.7f*b[i]+.38f*c[i]);
        return new(w,height,a,1);
    }

    static float Partial(ReadOnlySpan<float> x)
    {
        if (x.Length > 128)
        {
            int mid = x.Length/2 & ~7;
            return Partial(x[..mid]) + Partial(x[mid..]);
        }
        int i = 0;
        float sum = -0f;
        if (x.Length >= 8)
        {
            Span<float> lane = stackalloc float[8];
            x[..8].CopyTo(lane);
            for (i = 8; i+8 <= x.Length; i+=8)
                for (int j = 0; j < 8; j++) lane[j] += x[i+j];
            sum = ((lane[0]+lane[1])+(lane[2]+lane[3]))+((lane[4]+lane[5])+(lane[6]+lane[7]));
        }
        for (; i < x.Length; i++) sum += x[i];
        return sum;
    }

    public static float Mean(float[] x) => Partial(x) / x.Length;

    public PaintMap Mineral(PaintMap source, int n, double amt)
    {
        var a = Art.Size(source,n);
        float mean = Mean(a.Data);
        var variance = new float[a.Data.Length];
        for (int i = 0; i < variance.Length; i++)
        {
            float x = a.Data[i] - mean;
            variance[i] = x*x;
        }
        float sd = MathF.Sqrt(Mean(variance));
        for (int i = 0; i < variance.Length; i++) a.Data[i] = 1+(float)amt*(a.Data[i]-mean)/sd;
        return a * Wash(n,l:.05);
    }
}
