using static System.Math;

namespace Gia;

public static partial class Players
{
    static double Bell(double x) => Exp(-x * x);
    static double Smooth(double x)
    {
        x = Clamp(x, 0, 1);
        return x * x * (3 - 2 * x);
    }

    static Vec Blend(Vec value, Vec paint, double mask) => value * (1 - mask) + paint * mask;

    /// Paint brows, cheek light, lips and the old portrait seam in face coordinates.
    public static RawMap Repaint(RawMap source, string key, bool repair = true, bool deepen = true, bool oldCast = false)
    {
        if (source is not { Width: 1024, Height: 1024, Channels: 4 })
            throw new ArgumentException("The early portraits use 1024 by 1024 RGBA.", nameof(source));
        bool d = key == "D", g = key == "G";
        Vec tint = key switch
        {
            "M" => (1.065, .935, .836), "G" => (1.084, .925, .785), "D" => (1.01, .915, .83),
            _ => throw new ArgumentOutOfRangeException(nameof(key))
        };
        var data = source.Data;
        var output = (byte[])data.Clone();
        var rows = new Vec[23 * 1024];
        Vec Read(int i) => new(data[i], data[i+1], data[i+2]);
        for (int col = 1023; col >= 0; col--)
        {
            double r = Abs((col / 1024.0 - .272) * 1250 - 264);
            double u = (r - (d ? 18 : 12)) / (d ? 60 : 66);
            double mask = Clamp(Min(u, 1 - u) * 19, 0, 1);
            double slope = (d ? 163 : 155) + u * 10 - (d ? 8 : 5) * Sin(3.6 * u);
            int row = (1023 - col) * 1024;
            for (int line = 0; line < 1024; line++)
            {
                int pos = (row + line) * 4;
                var color = Read(pos);
                double y = (line / 1024.0 - .7) * 1367;
                if (y > -30 && r < 530)
                {
                    var brush = Read((row + Max(0, line - (d ? 17 : 26))) * 4);
                    color = d
                        ? Blend(color, brush * .96, Bell(Pow((y - 161) / 12, 3)) * Bell(Pow((r - 44) / 29, 4)) * .98)
                        : Blend(color, brush * .94, Bell(Pow((y - 157) / 17, 3)) * Bell(Pow((r - 41) / 34, 6)) * .992);
                    double v = (y - slope) / ((d ? 3.5 : 5.05) * Clamp(1.12 - u * .71, .15, 1.25));
                    color = Blend(color, g ? (67, 41, 26) : (41, 22, 17), Bell(v * v) * mask * .91);
                    color = Blend(color, (55, 24, 26), .32 * Bell((r - 47) / 32) * Bell((y - 181) / 9));
                    color = Blend(color, (164, 57, 34), (d ? .23 : .1) * Bell((r - 73) / 36) * Bell((y - 229) / 22));
                    color = Blend(color, d ? (138, 46, 40) : (146, 76, 59), (d ? .44 : .14) * Bell(Pow(r / 32, 2)) * Bell((y - 286) / 12));
                    if (!d) color = Blend(color, (50, 37, 36), Bell((y - 316) / 36) * Bell((r - 48) / 62) * (g ? .16 : .1));
                    color = Blend(color, (188, 131, 97), (d ? .29 : .17) * Bell((r - 44) / 32) * Bell((y - 179) / 15));
                    if (!d)
                    {
                        color = Blend(color, (168, 75, 54), .153 * Bell((r - 62) / 27) * Bell((y - 221 - .16 * r) / 19));
                        color = Blend(color, (240, 177, 122), (g ? .105 : .14) * Bell((r - 59) / 22) * Bell((y - 221 + .14 * r) / 7));
                        color = Blend(color, (76, 38, 35), .148 * Bell((r - 45) / 22) * Bell((y - 202 - .09 * r) / 3));
                        color = Blend(color, (244, 188, 131), .147 * Bell((r - 6) / 6) * Bell((y - 229) / 19));
                        rows[col % 23 * 1024 + line] = color;
                        if (repair && Abs(col - 521) < 40 && Abs(line - 932) < 50)
                        {
                            double feather = Bell(Pow((col - 521) / 12.3, 4)) * Bell(Pow((line - 932) / 13.5, 3));
                            color = Blend(color, rows[(col + 22) % 23 * 1024 + line] * .989, feather * .996);
                        }
                    }
                }
                if (d) color += new Vec(5, 1, 0);
                color *= tint;
                if (g && deepen) color *= new Vec(.886, .871, .88);
                if (g && oldCast) color *= new Vec(1.23, 1.06, .94) / tint;
                for (int channel = 0; channel < 3; channel++) output[pos+channel] = (byte)Clamp(color[channel], 0, 255);
            }
        }
        return new(1024, 1024, output, 4);
    }
}
