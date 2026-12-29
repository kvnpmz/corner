namespace Gia;

/// Seating and wheel measurements in car space.
public static partial class Cabin
{
    public const double SeatX = .37;
    public static readonly Vec Hip = new(SeatX, .378, -.239);
    public static readonly Vec Hub = new(SeatX, .879, .318);
    public const double Tilt = 23, Radius = .174, Floor = .203;
}
