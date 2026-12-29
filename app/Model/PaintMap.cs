namespace Gia;

/// Interleaved pixels, top row first. A scalar field can shade all three channels of a painting.
public sealed record PaintMap(int Width, int Height, float[] Data, int Channels = 3)
{
    public float[] Data { get; } = Width >= 1 && Height >= 1 && Channels is >= 1 and <= 4 &&
        Data.LongLength == (long)Width * Height * Channels ? Data : throw new ArgumentException("Wrong image dimensions");

    /// Keep the original upload level only where storing a double as a float crosses a byte boundary.
    internal (int Index,float Value,byte Pixel)[] Rounding { get; init; } = [];

    public PaintMap Crop(int x, int y, int width, int height)
    {
        if (width < 1 || height < 1 || x < 0 || y < 0 || width > Width-x || height > Height-y)
            throw new ArgumentException("Crop outside image");
        float[] a = new float[width*height*Channels];
        for (int j = 0; j < height; j++)
            Data.AsSpan(((y+j)*Width+x)*Channels,width*Channels).CopyTo(a.AsSpan(j*width*Channels));
        var samples = new List<(int,float,byte)>();
        foreach (var (index,value,pixel) in Rounding)
        {
            int row = index/(Width*Channels)-y, column = index%(Width*Channels)-x*Channels;
            if ((uint)row < height && (uint)column < width*Channels)
                samples.Add((row*width*Channels+column,value,pixel));
        }
        return new(width,height,a,Channels) { Rounding = [..samples] };
    }

    public PaintMap Rgb()
    {
        if (Channels == 3) return this;
        var data = new float[Width*Height*3];
        for (int i = 0, k = 0; i < Data.Length; i+=Channels)
            for (int c = 0; c < 3; c++) data[k++] = Data[i+(Channels < 3 ? 0 : c)];
        return new(Width,Height,data);
    }

    public static PaintMap operator *(PaintMap a, PaintMap b)
    {
        if (a.Width != b.Width || a.Height != b.Height || a.Channels != b.Channels && Math.Min(a.Channels,b.Channels) != 1)
            throw new ArgumentException("Incompatible images");
        int n = Math.Max(a.Channels,b.Channels);
        var data = new float[a.Width*a.Height*n];
        if (a.Channels == b.Channels)
            for (int i = 0; i < data.Length; i++) data[i] = a.Data[i]*b.Data[i];
        else
        {
            var (image,field) = a.Channels == 1 ? (b.Data,a.Data) : (a.Data,b.Data);
            for (int i = 0; i < data.Length; i++) data[i] = image[i]*field[i/n];
        }
        return new(a.Width,a.Height,data,n);
    }

    public static PaintMap operator *(PaintMap a, Vec b)
    {
        var rgb = a.Rgb();
        var data = new float[rgb.Data.Length];
        for (int i = 0; i < data.Length; i++) data[i] = (float)(rgb.Data[i]*b[i%3]);
        return new(a.Width,a.Height,data);
    }

    public static PaintMap operator *(Vec a, PaintMap b) => b*a;
    public static PaintMap operator *(PaintMap a, double b) => new(a.Width,a.Height,Array.ConvertAll(a.Data,x => x*(float)b),a.Channels);
    public static PaintMap operator *(double a, PaintMap b) => b*a;
    public static PaintMap operator +(PaintMap a, double b) => new(a.Width,a.Height,Array.ConvertAll(a.Data,x => x+(float)b),a.Channels);
    public static PaintMap operator +(double a, PaintMap b) => b+a;
}

public sealed record RawMap(int Width, int Height, byte[] Data, int Channels = 3);
