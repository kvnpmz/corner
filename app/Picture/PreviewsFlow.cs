using System.Numerics;

namespace Gia;

public static partial class PreviewMotion
{
    private const int Radius = 7, Side = 15, Area = Side*Side, Border = Side+1;
    private const float Unit = 1f/(1<<20);

    /// A reflected border supplies pixels for the windows that overlap the edge of the frame.
    private sealed class Plane
    {
        internal readonly int Width, Height, Stride;
        internal readonly byte[] Pixels;

        internal int At(int x, int y) => (y+Border)*Stride+x+Border;

        internal Plane(int width, int height, byte[]? grey = null)
        {
            (Width,Height,Stride) = (width,height,width+2*Border);
            Pixels = new byte[Stride*(height+2*Border)];
            if (grey == null) return;
            if (grey.Length != width*height) throw new Failure("Expected a complete motion grid");
            for (int y = 0; y < Height; y++) grey.AsSpan(y*Width,Width).CopyTo(Pixels.AsSpan(At(0,y)));
            Reflect();
        }

        private static int Fold(int i, int count)
        {
            if (count <= 1) return 0;
            int index = Math.Abs(i)%(2*count-2);
            return index < count ? index : 2*count-2-index;
        }

        private void Reflect()
        {
            for (int y = 0; y < Height; y++)
                for (int i = 0; i < Border; i++)
                {
                    Pixels[At(-1-i,y)] = Pixels[At(Fold(-1-i,Width),y)];
                    Pixels[At(Width+i,y)] = Pixels[At(Fold(Width+i,Width),y)];
                }
            for (int i = 0; i < Border; i++)
            {
                Pixels.AsSpan(At(-Border,Fold(-1-i,Height)),Stride).CopyTo(Pixels.AsSpan(At(-Border,-1-i)));
                Pixels.AsSpan(At(-Border,Fold(Height+i,Height)),Stride).CopyTo(Pixels.AsSpan(At(-Border,Height+i)));
            }
        }

        /// Halve both dimensions after smoothing with a five-tap Gaussian filter.
        internal Plane Half()
        {
            var target = new Plane((Width+1)/2,(Height+1)/2);
            int Line(int i) => Pixels[i-2]+4*Pixels[i-1]+6*Pixels[i]+4*Pixels[i+1]+Pixels[i+2];
            for (int y = 0; y < target.Height; y++)
                for (int x = 0; x < target.Width; x++)
                {
                    int i = At(2*x,2*y);
                    int total = Line(i-2*Stride)+4*Line(i-Stride)+6*Line(i)+4*Line(i+Stride)+Line(i+2*Stride);
                    target.Pixels[target.At(x,y)] = (byte)((total+128)>>8);
                }
            target.Reflect();
            return target;
        }
    }

    private readonly record struct Shift(float X, float Y)
    {
        internal float Speed => MathF.Sqrt(X*X+Y*Y);
        internal float Dot(Shift other) => X*other.X+Y*other.Y;
    }

    /// Accumulate the first eight signed products in four float lanes, then the tail in a single lane.
    private static float Product(ReadOnlySpan<short> a, ReadOnlySpan<short> b)
    {
        Vector4 pairs = default;
        float tail = 0;
        for (int k = 0; k < Area; k += Side)
        {
            pairs += new Vector4(
                a[k]*b[k]+a[k+1]*b[k+1], a[k+2]*b[k+2]+a[k+3]*b[k+3],
                a[k+4]*b[k+4]+a[k+5]*b[k+5], a[k+6]*b[k+6]+a[k+7]*b[k+7]);
            for (int j = k+8; j < k+Side; j++) tail += a[j]*b[j];
        }
        return (tail + ((pairs.X+pairs.Y)+(pairs.Z+pairs.W))) * Unit;
    }

    /// Track a fixed grid point with the iterative Lucas-Kanade estimate, then reject a poor patch match.
    private static Shift Track(Plane from, Plane to, int x, int y, Shift start, bool final)
    {
        Span<short> sample = stackalloc short[Area], dx = stackalloc short[Area], dy = stackalloc short[Area];
        int step = from.Stride;
        byte[] src = from.Pixels, dst = to.Pixels;
        Span<short> diff = stackalloc short[Area];
        for (int j = y-Radius, k = 0; j <= y+Radius; j++)
            for (int i = x-Radius, at = from.At(i,j); i <= x+Radius; i++, at++, k++)
            {
                sample[k] = (short)(src[at]<<5);
                int a = 0, b = 0;
                if ((uint)i < from.Width && (uint)j < from.Height)
                {
                    int top = at-step, bottom = at+step;
                    a = 3*(src[top+1]-src[top-1]+src[bottom+1]-src[bottom-1])+10*(src[at+1]-src[at-1]);
                    b = 3*(src[bottom+1]-src[top+1]+src[bottom-1]-src[top-1])+10*(src[bottom]-src[top]);
                }
                dx[k] = (short)a;
                dy[k] = (short)b;
            }
        float aa = Product(dx,dx), ab = Product(dx,dy), bb = Product(dy,dy);
        float d = aa*bb-ab*ab;
        float eigen = (aa+bb-MathF.Sqrt((aa-bb)*(aa-bb)+4*ab*ab))/(2*Area);
        if (d < 1.1920929e-7f || eigen < .001f) return default;
        float inv = 1/d;
        float u = x+start.X-Radius, v = y+start.Y-Radius, lastU = 0, lastV = 0;
        bool check = false;
        for (int n = 0; ; n++)
        {
            if (check && !final) break;
            int col = (int)MathF.Floor(u), row = (int)MathF.Floor(v);
            if (col < -Side || col >= to.Width || row < -Side || row >= to.Height)
                return final ? default : new(u+Radius-x,v+Radius-y);
            float a = u-col, b = v-row;
            int t = (int)MathF.Round((1-a)*(1-b)*16384), r = (int)MathF.Round(a*(1-b)*16384);
            int l = (int)MathF.Round((1-a)*b*16384), s = 16384-t-r-l;
            int total = 0;
            for (int j = 0, k = 0; j < Side; j++)
                for (int i = 0, at = to.At(col,row+j); i < Side; i++, at++, k++)
                {
                    int value = dst[at]*t + dst[at+1]*r + dst[at+step]*l + dst[at+step+1]*s;
                    diff[k] = (short)(((value+256)>>9)-sample[k]);
                    if (check) total += Math.Abs(diff[k]);
                }
            if (check)
            {
                if (total > 20*32*Area) return default;
                break;
            }
            float h = Product(diff,dx), g = Product(diff,dy);
            float du = (ab*g-bb*h)*inv, dv = (ab*h-aa*g)*inv;
            u += du;
            v += dv;
            check = n == 29 || du*du+dv*dv <= .0001f;
            if (du*du+dv*dv > .0001f && n > 0 && Math.Abs(du+lastU) < .01f && Math.Abs(dv+lastV) < .01f)
            {
                u -= du*.5f;
                v -= dv*.5f;
                check = true;
            }
            (lastU,lastV) = (du,dv);
        }
        return new(u+Radius-x,v+Radius-y);
    }
}
