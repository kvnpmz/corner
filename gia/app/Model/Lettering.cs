using System.Runtime.InteropServices;
using System.Text;
using static Gia.Data;

namespace Gia;

public sealed unsafe partial class FilmFont
{
    /// Return pen bounds and baseline offsets for a left-to-right row at its requested anchor.
    public (int Left,int Top,int Right,int Bottom,int OffsetX,int Baseline) Bounds(string row, string anchor)
    {
        lock (sync)
        {
            int left = 0, top = 0, right = 0, bottom = 0, penX = 0, penY = 0;
            foreach (var g in Shape(row).Glyphs)
            {
                var mask = Raster(g.Index,0);
                int x = ((penX+g.OffsetX+32)>>6)+mask.Left;
                int y = -((penY+g.OffsetY+32)>>6)-mask.Top;
                penX += g.AdvanceX;
                penY += g.AdvanceY;
                left = Math.Min(left,x);
                top = Math.Min(top,y);
                right = Math.Max(right,Math.Max(x+mask.Width,(penX+32)>>6));
                bottom = Math.Max(bottom,y+mask.Height);
            }
            FaceInfo* info = (FaceInfo*)face;
            int ascent = (int)Math.Ceiling((double)info->Ascent*PixelSize/info->Units);
            int descent = (int)Math.Floor((double)info->Descent*PixelSize/info->Units);
            int move = anchor[0] switch { 'l' => 0, 'm' => -((penX/2+32)>>6), 'r' => -((penX+32)>>6),
                _ => throw new Failure("Choose a left, middle or right text anchor") };
            int dy = anchor[1] switch { 'a' => ascent, 't' => -top, 'm' => (ascent+descent+1)/2, 's' => 0,
                'b' => -bottom, 'd' => descent, _ => throw new Failure("Choose a vertical text anchor") };
            return (left+move,top+dy,right+move,bottom+dy,move,dy);
        }
    }
}

public static class Lettering
{
    const int Smallest = 8;
    static readonly Lock Sync = new();
    static readonly Dictionary<(int Size,bool Serif,bool Aileron),FilmFont> Faces = [];
    internal static void Refresh()
    {
        lock (Sync) Faces.Clear();
    }

    public static FilmFont Font(int size, bool serif = false, bool aileron = false)
    {
        Require(!aileron || !serif,"lettering","choose one face");
        Require(size is > 0 and <= 4096,"lettering","choose a size of 1 to 4096 pixels");
        lock (Sync)
        {
            if (Faces.TryGetValue((size,serif,aileron),out var face)) return face;
            if (Faces.Count >= 256) Faces.Remove(Faces.Keys.First());
            string path = serif ? Files.Inside(Program.Home,"library","cast","DejaVuSerif-Bold.ttf")
                : Files.Inside(Program.Home,"library","fonts",aileron ? "Aileron-Regular.ttf" : "Inter-Bold.ttf");
            return Faces[(size,serif,aileron)] = new FilmFont(path,size) { Basic = aileron };
        }
    }

    public static Page Sign(string words, int width, int height, string paper, string color, string? border = null,
                            bool serif = false)
    {
        var page = new Page(width,height,paper);
        int unit = Math.Min(width,height);
        var ground = Page.Ink(paper);
        var dark = ground.Select(b => (byte)(b*2/5)).ToArray();
        if (border != null)
        {
            var faded = Page.Ink(border).Select((b,i) => (byte)((b*3+dark[i])/4)).ToArray();
            foreach (var (edge,thick,shade) in new[]{(.03,.018,border),(.065,.006,Convert.ToHexString(faded))})
            {
                int e = Math.Max(1,(int)Math.Round(edge*unit));
                page.Rectangle([e,e,width-1-e,height-1-e],outline:shade,width:Math.Max(1,(int)Math.Round(thick*unit)));
            }
        }
        double[] box = [.26*unit,.17*unit,width-.26*unit,height-.17*unit];
        int drop = Math.Max(1,(int)Math.Round(.018*unit));
        if (Page.Ink(color).Sum(b => (int)b) > ground.Sum(b => (int)b))
            page.Fit(words,box.Select((x,i) => x + drop*(i%2 == 0 ? 1 : 1.6)).ToArray(),Convert.ToHexString(dark),serif);
        page.Fit(words,box,color,serif);
        return page;
    }

    public static void Hang(Mesh mesh, string name, double width, double height, Vec at = default, bool back = false, double spec = 0)
    {
        double w = width*.5*(back ? -1 : 1), h = height*.5;
        mesh.Quad([at+new Vec(-w,-h,0),at+new Vec(w,-h,0),at+new Vec(w,h,0),at+new Vec(-w,h,0)],"ffffff",name,spec:spec);
    }

    internal static int Minimum => Smallest;
}

public sealed partial class Page
{
    sealed record LineLayout(string Words,double Left,double Baseline);
    sealed record Layout(double Left,double Top,double Right,double Bottom,FilmFont Font,List<LineLayout> Lines);

    static Layout Measure(string words, int size, bool serif, string anchor, bool aileron = false)
    {
        Require(anchor.Length == 2,words,"choose a two-letter anchor");
        var font = Lettering.Font(size,serif,aileron);
        if (!words.Contains('\n'))
        {
            var box = font.Bounds(words,anchor);
            return new(box.Left,box.Top,box.Right,box.Bottom,font,[new(words,box.OffsetX,box.Baseline)]);
        }
        var rows = words.Split('\n');
        double max = rows.Max(font.Width), step = font.Bounds("A","la").Bottom+4;
        int factor = anchor[0] switch { 'l' => 0,'m' => 1,'r' => 2,_ => throw new Failure("Choose a horizontal anchor") };
        var lines = new List<LineLayout>();
        double l = double.PositiveInfinity, t = l, r = -l, b = -l;
        for (int j = 0; j < rows.Length; j++)
        {
            string row = rows[j];
            var box = font.Bounds(row,"la");
            double dx = (max-font.Width(row))*factor*.5, dy = j*step;
            l = Math.Min(l,box.Left+dx);
            t = Math.Min(t,box.Top+dy);
            r = Math.Max(r,box.Right+dx);
            b = Math.Max(b,box.Bottom+dy);
            lines.Add(new(row,dx,dy+box.Baseline));
        }
        double x = l+(r-l)*factor*.5, y = anchor[1] switch { 'm' => (t+b)*.5, 'b' => b, _ => t };
        return new(l-x,t-y,r-x,b-y,font,lines.Select(row => new LineLayout(row.Words,row.Left-x,row.Baseline-y)).ToList());
    }

    static byte[] Mask(Layout layout, int w, int h, double x, double y)
    {
        Require((long)w*h <= 64_000_000 && w > 0 && h > 0,"lettering","use a smaller area");
        var mask = new byte[w*h];
        foreach (var line in layout.Lines)
        {
            double a = x+line.Left, b = y+line.Baseline;
            layout.Font.Draw(mask,w,(int)a,(int)b,line.Words,0,(int)Math.Round((a-(int)a)*64),(int)Math.Round((b-(int)b)*64));
        }
        return mask;
    }

    static (double Left,double Top,double Right,double Bottom) Inked(string words, int size, bool serif)
    {
        var box = Measure(words,size,serif,"lt");
        int w = (int)(box.Right-box.Left)+8, h = (int)(box.Bottom-box.Top)+8;
        var ink = Mask(box,w,h,4-box.Left,4-box.Top);
        int left = w, top = h, right = 0, bottom = 0;
        for (int i = 0; i < ink.Length; i++)
        {
            if (ink[i] == 0) continue;
            int x = i%w, y = i/w;
            left = Math.Min(left,x);
            top = Math.Min(top,y);
            right = Math.Max(right,x+1);
            bottom = Math.Max(bottom,y+1);
        }
        Require(left < right && top < bottom,words,"supply visible text");
        return (left-4+box.Left,top-4+box.Top,right-4+box.Left,bottom-4+box.Top);
    }

    static void CheckGlyphs(string words,bool serif,bool aileron)
    {
        var font = Lettering.Font(48,serif,aileron);
        if (aileron) return;
        foreach (var glyph in words.EnumerateRunes())
            Require(font.Drawable(glyph),words,$"the font has no '{glyph}', draw it or choose another word");
    }

    internal static double[] Extent(string words,int size,string anchor,bool serif,bool aileron)
    {
        CheckGlyphs(words,serif,aileron);
        var layout = Measure(words,size,serif,anchor,aileron);
        return [layout.Left,layout.Top,layout.Right,layout.Bottom,words.Split('\n').Max(layout.Font.Width)];
    }

    /// Reject missing glyphs and clipping before touching any pixels.
    public double[] Text(string words, double x, double y, string color, int size, double? width = null,
                         string anchor = "mm", bool serif = false, bool aileron = false)
    {
        CheckGlyphs(words,serif,aileron);
        Layout layout;
        for (;;)
        {
            layout = Measure(words,size,serif,anchor,aileron);
            double extent = layout.Right-layout.Left;
            if (!width.HasValue || extent <= width) break;
            Require(size > Lettering.Minimum,words,$"does not fit into {width} pixels at any size, shorten it");
            size = Math.Max(Lettering.Minimum,Math.Min(size-1,(int)(size*width.Value/extent)));
        }
        double l = layout.Left+x, t = layout.Top+y, r = layout.Right+x, b = layout.Bottom+y;
        double over = Math.Max(Math.Max(-l,-t),Math.Max(r-Width,b-Height));
        Require(over <= 0,words,$"runs {over:F0} pixels off the page, move it, make it smaller or give a width");
        byte[] ink = Ink(color), mask = Mask(layout,Width,Height,x,y);
        for (int i = 0; i < mask.Length; i++)
        {
            int a = mask[i];
            if (a == 0) continue;
            for (int c = 0; c < 3; c++) pixels[3*i+c] = (byte)((a*ink[c]+(255-a)*pixels[3*i+c]+127)/255);
        }
        return [l,t,r,b];
    }

    /// Choose the largest size that keeps the ink inside the box and centre it.
    public int Fit(string words, double[] box, string color, bool serif = false)
    {
        Require(box.Length == 4,words,"give left, top, right and bottom");
        double w = box[2]-box[0], h = box[3]-box[1];
        int low = Lettering.Minimum, high = Math.Max(low+1,2*(int)h);
        while (high-low > 1)
        {
            int size = (low+high)/2;
            var probe = Inked(words,size,serif);
            if (probe.Right-probe.Left <= w && probe.Bottom-probe.Top <= h) low = size;
            else high = size;
        }
        var bounds = Inked(words,low,serif);
        Require(bounds.Right-bounds.Left <= w && bounds.Bottom-bounds.Top <= h,words,"does not fit into its box at any size, shorten it");
        Text(words,(box[0]+box[2]-bounds.Left-bounds.Right)*.5,(box[1]+box[3]-bounds.Top-bounds.Bottom)*.5,
            color,low,anchor:"lt",serif:serif);
        return low;
    }
}
