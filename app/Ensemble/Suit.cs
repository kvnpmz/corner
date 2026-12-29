using static Gia.Model;
using static System.Math;

namespace Gia;

public static partial class Suit
{
    /// Find the frontmost cloth depth along the chest Z axis, leaving misses at negative infinity.
    public static double[] CastOn(ReadOnlySpan<UV> points, ReadOnlySpan<Vec> surface, ReadOnlySpan<Face> faces)
    {
        var depths = new double[points.Length];
        Array.Fill(depths, double.NegativeInfinity);
        foreach (var f in faces)
        {
            Vec a = surface[f[0]], ab = surface[f[1]] - a, ac = surface[f[2]] - a;
            double det = ab.X * ac.Y - ab.Y * ac.X;
            if (Abs(det) <= 1e-12) continue;
            for (int i = 0; i < points.Length; i++)
            {
                double dx = points[i].U - a.X, dy = points[i].V - a.Y;
                double u = (dx * ac.Y - dy * ac.X) / det;
                if (u < -1e-9) continue;
                double v = (ab.X * dy - ab.Y * dx) / det;
                if (v >= -1e-9 && u + v <= 1 + 1e-9)
                    depths[i] = Max(depths[i], a.Z + u * ab.Z + v * ac.Z);
            }
        }
        return depths;
    }

    public static void Cuffs(Mesh m, Pose p, string colour = "d9ccb0", string tex = "cloth", int sides = 8)
    {
        ReadOnlySpan<(double U, double Radius, double Tone)> rings = [(.93,.043,.86), (1.075,.036,1), (1.076,.021,.53)];
        var c = Col(colour);
        var shade = new Vec[rings.Length * sides];
        for (int j = 0; j < rings.Length; j++) shade.AsSpan(j * sides, sides).Fill(c * rings[j].Tone);
        foreach (var (_, side) in Bones.Sides)
        {
            Vec e = p.P["lowerarm01." + side], w = p.P["wrist." + side];
            var axis = (w - e).Unit;
            var x = axis.Cross(Abs(axis.Dot(p.C.Col(2))) < .9 ? p.C.Col(2) : p.C.Col(1)).Unit;
            var z = x.Cross(axis);
            var world = new Vec[shade.Length];
            for (int j = 0; j < rings.Length; j++)
            {
                var (u, r, _) = rings[j];
                var center = Mix(e, w, u);
                for (int i = 0; i < sides; i++)
                {
                    double t = 2 * PI * i / sides;
                    world[j * sides + i] = center + (r * Sin(t)) * x + (.9 * r * Cos(t)) * z;
                }
            }
            p.Press?.Invoke(world);
            m.Rings(world, sides, shade, tex, .5, 8, tile: (1.2, .3));
        }
    }
}
