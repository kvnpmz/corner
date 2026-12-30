namespace Gia;

public sealed partial class Page
{
    /// Place a colour print on the page, optionally trimming it to an oval.
    public void Paste(RawMap image,int x,int y,bool oval=false)
    {
        int w = image.Width, h = image.Height;
        Data.Require(w > 0 && h > 0 && image.Channels == 3 && (long)w*h*3 == image.Data.LongLength &&
            x >= 0 && y >= 0 && x <= Width-w && y <= Height-h, "portrait", "fit the photograph on the page");
        Page? mask = null;
        if (oval)
        {
            mask = new Page(w,h,"000000");
            mask.Ellipse([0,0,w-1,h-1],"ffffff");
        }
        for (int j = 0; j < h; j++)
        {
            int start = 3*j*w, end = start + 3*w;
            if (mask != null)
            {
                while (start < end && mask.pixels[start] == 0) start += 3;
                while (end > start && mask.pixels[end-3] == 0) end -= 3;
            }
            int target = 3*((j+y)*Width+x) + start - 3*j*w;
            image.Data.AsSpan(start,end-start).CopyTo(pixels.AsSpan(target));
        }
    }
}
