using static Gia.Data;

namespace Gia;

/// An RGB picture for signs, labels and phone screens, measured from the top left.
public sealed partial class Page
{
    readonly byte[] pixels;
    public int Width { get; }
    public int Height { get; }
    public ReadOnlySpan<byte> Bytes => pixels;
    public PaintMap Image => new(Width,Height,System.Array.ConvertAll(pixels,v => v/255f));

    public Page(int width, int height, string paper = "fff8ea")
    {
        Require(width > 0 && height > 0 && (long)width*height <= 16_777_216,"lettering","choose a smaller positive page");
        (Width,Height) = (width,height);
        pixels = new byte[width*height*3];
        byte[] ground = Ink(paper);
        for (int j = 0; j < pixels.Length; j+=3) ground.CopyTo(pixels,j);
    }

    public static byte[] Ink(string color)
    {
        string value = color.TrimStart('#');
        if (value.Length == 6 && value.All(Uri.IsHexDigit)) return Convert.FromHexString(value);
        var named = System.Drawing.Color.FromName(color);
        if (named.IsKnownColor) return [named.R,named.G,named.B];
        throw new Failure($"Unknown colour {color}");
    }

    void Dot(int x, int y, byte[] ink)
    {
        if ((uint)x >= Width || (uint)y >= Height) return;
        int i = (y*Width+x)*3;
        pixels[i] = ink[0]; pixels[i+1] = ink[1]; pixels[i+2] = ink[2];
    }

    static (int A,int B,int C,int D) Bounds(double[] box)
    {
        Require(box.Length == 4 && box.All(n => double.IsFinite(n) && Math.Abs(n) < 1_000_000)
            && box[2] >= box[0] && box[3] >= box[1],"lettering","choose a valid rectangle");
        return ((int)box[0],(int)box[1],(int)box[2],(int)box[3]);
    }

    public void Rectangle(double[] box, string? fill = null, string? outline = null, int width = 1) =>
        RoundedRectangle(box,0,fill,outline,width);
/// Follow a quarter ellipse on a doubled pixel grid and retain the inner or outer end of each row.
    static int[] Edges(int w,int h,bool inner)
    {
        int[] result = new int[h/2+1];
        if (w <= 0 || h <= 0) return result;
        double w2 = (double)w*w, h2 = (double)h*h, area = w2*h2;
        double Error(int x,int y) => Math.Abs((double)x*x*h2+(double)y*y*w2-area);
        int x = w, y = h%2;
        for (;;)
        {
            int i = y/2;
            if (inner || result[i] == 0) result[i] = x;
            if (x <= 1 && y >= h) break;
            double up = y+2 <= h ? Error(x,y+2) : double.PositiveInfinity;
            double diagonal = y+2 <= h && x >= 2 ? Error(x-2,y+2) : double.PositiveInfinity;
            double across = x >= 2 ? Error(x-2,y) : double.PositiveInfinity;
            if (up <= diagonal && up <= across) y += 2;
            else
            {
                x -= 2;
                if (diagonal <= across) y += 2;
            }
        }
        return result;
    }

    public void RoundedRectangle(double[] box, double radius, string? fill = null, string? outline = null, int width = 1)
    {
        var (l,t,r,b) = Bounds(box);
        var paint = fill == null ? null : Ink(fill);
        var border = outline == null ? null : Ink(outline);
        int diameter = Math.Clamp((int)Math.Round(2*radius),0,Math.Min(r-l,b-t));
        int[] outer = Edges(diameter,diameter,false);
        int innerSize = width > 0 && width <= diameter/2+1 ? diameter-2*(width-1) : 0;
        int[] inner = Edges(innerSize,innerSize,true);
        for (int y = Math.Max(0,t); y <= Math.Min(b,Height-1); y++)
        {
            int row = Math.Min(y-t,b-y);
            int gap = row*2 >= diameter ? 0 : (diameter-outer[(diameter-2*row)/2])/2;
            int edge = width <= 0 ? 0 : row*2 >= diameter ? width : row < width ? r-l+1 :
                (diameter-inner[(diameter-2*row)/2])/2+1;
            for (int x = Math.Max(0,l+gap); x <= Math.Min(r-gap,Width-1); x++)
            {
                bool rim = row < width || Math.Min(x-l,r-x) < edge;
                if ((rim && border != null ? border : paint) is { } shade) Dot(x,y,shade);
            }
        }
    }

    public void Ellipse(double[] box, string? fill = null, string? outline = null, int width = 1) =>
        Oval(box,fill,outline,width,0,360);

    public void Arc(double[] box, double start, double end, string fill, int width = 1) =>
        Oval(box,null,fill,width,start,end);

    void Oval(double[] box, string? fill, string? outline, int width, double start, double end)
    {
        var (l,t,r,b) = Bounds(box);
        var paint = fill == null ? null : Ink(fill);
        var border = outline == null ? null : Ink(outline);
        double span = end-start;
        if (span < 0) span = (span%360+360)%360;
        if (span == 0 || width <= 0) return;
        int w = r-l, h = b-t;
        var outer = Edges(w,h,false);
        int a = w-2*(width-1), d = h-2*(width-1);
        int[] inner = a <= 0 || d <= 0 ? [] : Edges(a,d,true);
        static (bool Right,int Cut) Boundary(int w,int h,int y,double angle,bool first)
        {
            var (s,c) = Math.SinCos(Model.Rad(angle));
            if (Math.Abs(s) < 1e-12 || w == 0) return (false,(first ? 1 : -1)*c*y >= 0 ? int.MaxValue : int.MinValue);
            double x = w*c+(y-h*s)*h*c/(w*s);
            return ((s < 0) == first,(int)Math.Clamp(Math.Round(x),int.MinValue+2,int.MaxValue-2));
        }
        for (int y = Math.Max(0,t); y <= Math.Min(b,Height-1); y++)
        {
            int yy = 2*y-t-b, row = Math.Abs(yy)/2;
            int gap = (w-outer[row])/2, stop = row < inner.Length ? inner[row] : 0;
            var (right1,cut1) = Boundary(w,h,yy,start,true);
            var (right2,cut2) = Boundary(w,h,yy,end,false);
            for (int x = Math.Max(0,l+gap); x <= Math.Min(r-gap,Width-1); x++)
            {
                int xx = 2*x-l-r;
                if (span < 360)
                {
                    bool first = right1 ? xx >= cut1-1 : xx <= cut1;
                    bool last = right2 ? xx >= cut2-1 : xx <= cut2;
                    if (span <= 180 ? !first || !last : !first && !last) continue;
                }
                if ((Math.Abs(xx) >= stop && border != null ? border : paint) is { } shade) Dot(x,y,shade);
            }
        }
    }

    public void Line(double[] points, string fill, int width = 1)
    {
        Require(points.Length >= 4 && points.Length%2 == 0 && width > 0 && width <= 8192,"lettering","choose endpoints and a positive line width");
        byte[] ink = Ink(fill);
        for (int i = 2; i < points.Length; i+=2)
        {
            int x0 = (int)points[i-2], y0 = (int)points[i-1], x1 = (int)points[i], y1 = (int)points[i+1];
            int ax = Math.Abs(x1-x0), ay = Math.Abs(y1-y0);
            int sx = Math.Sign(x1-x0), sy = Math.Sign(y1-y0), error = ax-ay;
            Require(ax < 1_000_000 && ay < 1_000_000,"lettering","shorten the line");
            if (ax == 0 && ay == 0)
            {
                Dot(x0,y0,ink);
                continue;
            }
            if (width == 1)
            {
                for (;;)
                {
                    Dot(x0,y0,ink);
                    if (x0 == x1 && y0 == y1) break;
                    int twice = error*2;
                    if (twice >= -ay) { error -= ay; x0 += sx; }
                    if (twice <= ax) { error += ax; y0 += sy; }
                }
                continue;
            }
            int dx = x1-x0, dy = y1-y0, lo = (width-1)/2, hi = width/2;
            double length = double.Hypot(dx,dy);
            double x = -Math.Round(dy*(double)lo/length), y = Math.Round(dx*(double)hi/length);
            double u = Math.Round(dy*(double)hi/length), v = -Math.Round(dx*(double)lo/length);
            Polygon([[x0+x,y0+y], [x1+x,y1+y], [x1+u,y1+v], [x0+u,y0+v]],fill);
        }
    }

    public void Polygon(double[][] points, string? fill = null, string? outline = null, int width = 1)
    {
        Require(points.Length >= 3 && points.All(p => p.Length == 2),"lettering","use three or more corners");
        var ink = fill == null ? null : Ink(fill);
        if (ink != null)
        {
            int t = Math.Max(0,(int)points.Min(p => p[1])), last = (int)points.Max(p => p[1]);
            int b = Math.Min(Height-1,last);
            points = System.Array.ConvertAll(points,p => new double[] { (int)p[0], (int)p[1] });
            var peaks = new List<(int Row,int X,int Last)>();
            for (int i = 0; i < points.Length; i++)
            {
                var p = points[i];
                var a = points[(i+points.Length-1)%points.Length];
                var c = points[(i+1)%points.Length];
                int x = (int)p[0], y = (int)p[1];
                Dot(x,y,ink);
                if (y != last && y > a[1] || (a[1]-y)*(c[1]-y) <= 0 || (a[0]-x)*(c[0]-x) <= 0) continue;
                int direction = Math.Sign(a[0]-x);
                double run = Math.Min(Math.Abs((a[0]-x)/(a[1]-y)),Math.Abs((c[0]-x)/(c[1]-y)));
                int next = (int)Math.Floor(x+direction*run+.5);
                if (Math.Abs(next-x) > 1) peaks.Add((y,x,next-direction));
            }
            var cuts = new List<double>();
            for (int y = t; y <= b; y++)
            {
                cuts.Clear();
                for (int i = 0; i < points.Length; i++)
                {
                    var a = points[i];
                    var c = points[(i+1)%points.Length];
                    if (a[1] == c[1])
                    {
                        if (a[1] == y)
                            for (int x = (int)Math.Max(0,Math.Min(a[0],c[0])); x <= Math.Min(Width-1,Math.Max(a[0],c[0])); x++) Dot(x,y,ink);
                    }
                    else if (y >= Math.Min(a[1],c[1]) && (y < Math.Max(a[1],c[1]) || y == last && y <= Math.Max(a[1],c[1])))
                    {
                        float slope = (float)((c[0]-a[0])/(c[1]-a[1]));
                        cuts.Add((float)a[0] + (float)(y-a[1])*slope);
                    }
                }
                foreach (var peak in peaks)
                {
                    if (peak.Row != y) continue;
                    int at = cuts.IndexOf(peak.X);
                    if (at >= 0) cuts[at] = peak.Last;
                }
                cuts.Sort();
                for (int j = 0; j+1 < cuts.Count; j+=2)
                {
                    int first = Math.Max(0,(int)Math.Floor(cuts[j]+.5));
                    int end = (int)Math.CopySign(Math.Ceiling(Math.Abs(cuts[j+1])-.5),cuts[j+1]);
                    for (int x = first; x <= Math.Min(Width-1,end); x++) Dot(x,y,ink);
                }
            }
        }
        if (outline != null) Line(points.Append(points[0]).SelectMany(x => x).ToArray(),outline,width);
    }

    public void Status(string color, string time = "", double? y = null)
    {
        double s = Width/680d, mid = y ?? 42*s;
        for (int i = 0; i < 4; i++) Rectangle([s*(510+12*i),mid+s*(7-6*i),s*(516+12*i),mid+s*13],color);
        RoundedRectangle([s*579,mid-s*14,s*635,mid+s*12],5*s,outline:color,width:Math.Max(1,(int)Math.Round(4*s)));
        foreach (var (l,t,r,b) in new[]{(585,8,620,6),(638,7,641,5)}) Rectangle([s*l,mid-s*t,s*r,mid+s*b],color);
        if (time.Length != 0) Text(time,40*s,mid,color,Math.Max(8,(int)Math.Round(32*s)),anchor:"lm");
    }

    static (int First,double[] Weights)[] Filter(int source, int target)
    {
        double scale = (double)source/target, blur = Math.Max(1,scale);
        var result = new (int,double[])[target];
        for (int i = 0; i < target; i++)
        {
            double pos = (i+.5)*scale;
            int start = Math.Max(0,(int)(pos-2*blur+.5)), end = Math.Min(source,(int)(pos+2*blur+.5));
            var weights = new double[end-start];
            double total = 0;
            for (int j = start; j < end; j++)
            {
                double x = Math.Abs((j-pos+.5)/blur);
                total += weights[j-start] = x < 1 ? (1.5*x-2.5)*x*x+1 : x < 2 ? (((x-5)*x+8)*x-4)*-.5 : 0;
            }
            for (int k = 0; k < weights.Length; k++) weights[k] /= total;
            result[i] = (start,weights);
        }
        return result;
    }

    /// Vary the brightness independently at each pixel using the same stream that drew the surface.
    public PaintMap Noise(Rng rng,double amount,bool clip=true)
    {
        Require(double.IsFinite(amount) && amount >= 0,"noise","use a finite nonnegative deviation");
        var data = new float[pixels.Length];
        var samples = new List<(int,float,byte)>();
        for (int i=0;i<pixels.Length;i+=3)
        {
            double tooth = rng.Normal(1,amount);
            if (!double.IsFinite(tooth) || !clip && !float.IsFinite((float)tooth)) throw new Failure("Use a smaller noise deviation for this map");
            for (int c=0;c<3;c++)
            {
                double value = pixels[i+c]/255d*tooth;
                if (clip) value = Math.Clamp(value,0,1);
                data[i+c] = (float)value;
                byte pixel = Art.Pixel(value);
                if (pixel != Art.Pixel(data[i+c])) samples.Add((i+c,data[i+c],pixel));
            }
        }
        return new(Width,Height,data) { Rounding = [..samples] };
    }

    /// Give the page fine grain and a faint bicubic wash.
    public PaintMap Grain(int seed, double amount = .035)
    {
        var rng = new Rng(seed);
        int fw = Width/3+1, fh = Height/3+1;
        double[] fine = rng.StandardNormal(fw*fh);
        int patch = Math.Max(60,Math.Max(Width,Height)/8), w = Width/patch+2, h = Height/patch+2;
        var wide = System.Array.ConvertAll(rng.StandardNormal(w*h),x => (float)x);
        var xs = Filter(w,Width);
        var ys = Filter(h,Height);
        var rows = new float[h*Width];
        for (int y = 0; y < h; y++)
            for (int x = 0; x < Width; x++)
            {
                var (start,taps) = xs[x];
                double s = 0;
                for (int j = 0; j < taps.Length; j++) s += taps[j]*wide[y*w+start+j];
                rows[y*Width+x] = (float)s;
            }
        var data = new float[pixels.Length];
        for (int y = 0; y < Height; y++)
        {
            var (start,taps) = ys[y];
            for (int x = 0; x < Width; x++)
            {
                double s = 0;
                for (int j = 0; j < taps.Length; j++) s += taps[j]*rows[(start+j)*Width+x];
                double tooth = 1+amount*fine[y/3*fw+x/3]+(float)(.7*amount)*(float)s;
                int i = (y*Width+x)*3;
                for (int c = 0; c < 3; c++) data[i+c] = (float)Math.Clamp(pixels[i+c]/255d*tooth,0,1);
            }
        }
        return new(Width,Height,data);
    }
}
