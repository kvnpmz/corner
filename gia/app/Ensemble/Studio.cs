namespace Gia;

public readonly record struct ContactShadow(Vec At, double Strength, double Width, double Depth, double Sin, double Cos);

public sealed record ShadowUniforms(int Count, double[][] At, double[][] Shape);

public static partial class Studio
{
    public const int Limit = 32;

    /// Put a soft contact shadow beneath a world point with radii in metres and a heading in degrees.
    public static ContactShadow Shadow(Vec at, (double Width, double Depth) radii, double strength = .55, double turn = 0)
    {
        var (w, d) = radii;
        if (!(at.IsFinite && double.IsFinite(w) && double.IsFinite(d) && double.IsFinite(turn) && w > 0 && d > 0 && strength is >= 0 and <= 1))
            throw new Failure("give a shadow two positive radii and strength from 0 to 1");
        var (sin, cos) = Math.SinCos(Model.Rad(turn));
        return new(at, strength, w, d, sin, cos);
    }

    /// Follow the soles and the weight of a seated actor.
    public static IEnumerable<ContactShadow> Under(Pose pose)
    {
        foreach (var (_, side) in Bones.Sides)
        {
            string foot = "foot." + side;
            var turn = pose.R[foot];
            var at = pose.P[foot] + turn * new Vec(0, -.092, .065);
            yield return Shadow(at, (.096, .17), .64, Model.Deg(Math.Atan2(turn[0, 2], turn[2, 2])));
        }
        if (pose.Sit > 0) yield return Shadow(pose.P["root"] - new Vec(0, .118, 0), (.28, .24), .58 * pose.Sit);
    }

    public static ShadowUniforms Shades(IEnumerable<ContactShadow> spots)
    {
        var at = new double[Limit][];
        var shape = new double[Limit][];
        int count = 0;
        foreach (var spot in spots)
        {
            if (count == Limit) throw new Failure($"choose at most {Limit} contact shadows per picture");
            at[count] = [spot.At.X, spot.At.Y, spot.At.Z, spot.Strength];
            shape[count] = [spot.Width, spot.Depth, spot.Sin, spot.Cos];
            count++;
        }
        for (int i = count; i < Limit; i++) { at[i] = new double[4]; shape[i] = new double[4]; }
        return new(count, at, shape);
    }
}
