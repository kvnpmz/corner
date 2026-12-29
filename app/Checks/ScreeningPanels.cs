using SkiaSharp;
using static Gia.Data;

namespace Gia;

public static partial class Screening
{
    const int Small = 5, Writers = 4;
    readonly record struct Patch(byte[] Rgb, int Width, int Height);

    static void WritePicture(string folder, string name, byte[] data)
    {
        Require(name == Path.GetFileName(name),name,"use one picture name");
        var path = Files.Inside(folder,name);
        string part = Files.Inside(folder,"."+Path.GetRandomFileName());
        try
        {
            File.WriteAllBytes(part,data);
            File.Move(part,path,true);
        }
        finally { File.Delete(part); }
    }

    static void Panel(IReadOnlyList<Patch> images, string folder, string name, int width, int height, int columns = 10)
    {
        if (images.Count == 0) return;
        int w = columns*width, h = height*((images.Count+columns-1)/columns);
        var grid = new byte[checked(w*h*3)];
        for (int i = 0; i < images.Count; i++)
        {
            var image = images[i];
            int x = i%columns*width, y = i/columns*height;
            Require(image.Width <= width && image.Height <= height,name,"image outside comparison panel");
            for (int row = 0; row < image.Height; row++)
                image.Rgb.AsSpan(row*image.Width*3,image.Width*3).CopyTo(grid.AsSpan(((row+y)*w+x)*3));
        }
        var format = name.EndsWith(".jpg",StringComparison.Ordinal) ? SKEncodedImageFormat.Jpeg : SKEncodedImageFormat.Png;
        WritePicture(folder,name,Sheets.Encode(grid,w,h,format,96));
    }

    static Patch Beside(byte[] image, int width) => new(Sheets.Resize(image,width,width*16/9,270,480,false,true),270,480);

    /// Downsample every five by five cell in one pass to avoid rounding an intermediate picture.
    static Patch Reduce(byte[] rgb)
    {
        const int width = 720/Small, height = 1280/Small;
        var result = GC.AllocateUninitializedArray<byte>(width*height*3);
        for (int row = 0, offset = 0; row < height; row++)
        {
            for (int column = 0; column < width; column++)
            {
                int r = 11, g = 11, b = 11;
                for (int dy = 0; dy < Small; dy++)
                {
                    int start = ((row*Small+dy)*720+column*Small)*3;
                    for (int p = start; p < start+Small*3; p += 3)
                    {
                        r += rgb[p];
                        g += rgb[p+1];
                        b += rgb[p+2];
                    }
                }
                result[offset++] = (byte)(r/25);
                result[offset++] = (byte)(g/25);
                result[offset++] = (byte)(b/25);
            }
        }
        return new(result,width,height);
    }

    static (Patch Crop, int Dark) Mouth(byte[] image, SubtitleBox box)
    {
        int width = box.Right-box.Left, height = box.Bottom-box.Top;
        byte[] rgb = new byte[width*height*3];
        int start = Math.Max(0,box.Left), end = Math.Min(720,box.Right);
        for (int y = Math.Max(0,box.Top); y < Math.Min(1280,box.Bottom); y++)
            image.AsSpan((y*720+start)*3,(end-start)*3).CopyTo(rgb.AsSpan(((y-box.Top)*width+start-box.Left)*3));
        int dark = 0;
        for (int p = 0; p < rgb.Length; p += 3)
        {
            int y = (rgb[p]*19595 + rgb[p+1]*38470 + rgb[p+2]*7471 + 32768)>>16;
            if (y < 39) dark++;
        }
        return (new(rgb,width,height),dark);
    }
}
