namespace Gia;

/// A constant colour, a palette at the points or rings, or one colour per listed corner.
public readonly struct Paint
{
    internal Vec Solid { get; }
    internal Vec[]? Values { get; }
    internal bool PerCorner { get; }

    private Paint(Vec colour) => Solid = colour;
    private Paint(Vec[] values, bool corners) => (Values, PerCorner) = (values, corners);
    public static Paint Corners(Vec[] values) => new(values, true);
    public static implicit operator Paint(string hex) => new(Model.Col(hex));
    public static implicit operator Paint(double grey) => new(new Vec(grey));
    public static implicit operator Paint((double R, double G, double B) rgb) => new(new Vec(rgb.R, rgb.G, rgb.B));
    public static implicit operator Paint(Vec rgb) => new(rgb);
    public static implicit operator Paint(Vec[] values) => new(values, false);
}

/// The shader's material selector, constant or varying from point to point.
public readonly struct Tags
{
    internal double Value { get; }
    internal double[]? Values { get; }

    private Tags(double tag) => Value = tag;
    private Tags(double[] values) => Values = values;
    public static implicit operator Tags(double tag) => new(tag);
    public static implicit operator Tags(double[] values) => new(values);
}

/// A lathe ring with height, radii along X and Z and an optional horizontal shift.
public readonly record struct Profile(double Height, double Rx, double Rz, double X = 0, double Z = 0)
{
    public Profile(double height, double radius) : this(height, radius, radius) { }
    public static implicit operator Profile((double Y, double R) row) => new(row.Y, row.R);
    public static implicit operator Profile((double Y, double Rx, double Rz) row) => new(row.Y, row.Rx, row.Rz);
    public static implicit operator Profile((double Y, double Rx, double Rz, double X, double Z) row) =>
        new(row.Y, row.Rx, row.Rz, row.X, row.Z);

    public static implicit operator Profile(double[] row) => row switch
    {
        [var y, var r] => new(y, r),
        [var y, var rx, var rz] => new(y, rx, rz),
        [var y, var rx, var rz, var x, var z] => new(y, rx, rz, x, z),
        _ => throw new ArgumentException("A lathe row needs two, three or five numbers.", nameof(row))
    };
}
