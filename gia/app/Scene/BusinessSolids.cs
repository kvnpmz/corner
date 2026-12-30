using System.Text.Json.Nodes;

namespace Gia;

public static partial class Business
{
    internal static Vec Vector(JsonObject row, string name, Vec fallback = default) =>
        row[name] is JsonNode value ? Vec.From(value) : fallback;

    internal static Vec Lerp(Vec a, Vec b, double w) => (1 - w) * a + w * b;

    internal static Mat Axes(Vec up, Vec on)
    {
        on -= on.Dot(up) * up;
        on /= on.Length;
        return Mat.Columns(-up.Cross(on), up, on);
    }

    /// Return the grip's local contact, outward normal and supporting thickness.
    public static (Vec At, Vec Up, double Thick) Nearest(JsonObject body, string where, Vec toward, bool pair = false)
    {
        Vec origin = Vector(body, "at");
        Vec flat = new(toward.X, 0, toward.Z);
        flat /= Math.Max(flat.Length, 1e-9);
        double height, radius;
        Vec edge;
        if (body["cylinder"] is JsonArray cylinder)
        {
            radius = cylinder[0].Num();
            height = cylinder[1].Num();
            edge = flat * radius;
        }
        else
        {
            Vec half = Vec.From(body["box"]) * new Vec(.5, 1, .5);
            height = half.Y;
            static double Limit(double x, double size) => Math.Abs(x) > 1e-9 ? size / Math.Abs(x) : double.PositiveInfinity;
            double scale = Math.Min(Limit(flat.X, half.X), Limit(flat.Z, half.Z));
            edge = flat * Math.Min(scale, 10);
            radius = Math.Min(half.X, half.Z);
        }
        Vec up = Vec.UnitY;
        if (where == "axis") return (origin + up * height / 2, up, radius);
        if (pair && where is "top" or "under") origin += 0.9 * edge;
        Vec at = where switch
        {
            "under" => origin,
            "rim" => origin + edge + up * height,
            "side" => origin + edge + up * height / 2,
            _ => origin + up * height
        };
        return (at, up, 0);
    }

    /// Distance from the prop's origin to the far edge of a box or cylinder.
    public static double Reaches(JsonObject body, Vec way)
    {
        double offset = Vector(body, "at").Dot(way);
        if (body["cylinder"] is JsonArray cylinder)
            return offset + cylinder[0].Num() * double.Hypot(way.X, way.Z) + Math.Max(0, cylinder[1].Num() * way.Y);
        var size = Vec.From(body["box"]);
        return offset + (size.X * Math.Abs(way.X) + size.Z * Math.Abs(way.Z)) / 2 + Math.Max(0, size.Y * way.Y);
    }

    /// Move points that have entered a prop toward the nearest face of its solid.
    public static void KeepOut(JsonObject body, Span<Vec> points, double sink = 0)
    {
        Vec origin = Vector(body, "at");
        if (body["cylinder"] is JsonArray cylinder)
        {
            double radius = cylinder[0].Num() - sink, top = cylinder[1].Num() - sink;
            foreach (ref Vec point in points)
            {
                Vec v = point - origin;
                double r = double.Hypot(v.X, v.Z);
                double side = radius - r, up = top - v.Y, down = v.Y - sink;
                if (side > 0 && up > 0 && down > 0)
                {
                    if (side <= up && side <= down)
                    {
                        double scale = radius / Math.Max(r, 1e-9);
                        v = new(v.X * scale, v.Y, v.Z * scale);
                    }
                    else v = v with { Y = up <= down ? top : sink };
                }
                point = v + origin;
            }
            return;
        }
        Vec half = Vec.From(body["box"]) * new Vec(.5, 1, .5);
        Vec low = new Vec(-half.X, 0, -half.Z) + sink, high = half - sink;
        foreach (ref Vec point in points)
        {
            Vec v = point - origin, a = v - low, b = high - v;
            if (a.X > 0 && a.Y > 0 && a.Z > 0 && b.X > 0 && b.Y > 0 && b.Z > 0)
            {
                int nearest = 0;
                double best = a.X;
                for (int i = 1; i < 6; i++)
                {
                    double distance = i < 3 ? a[i] : b[i - 3];
                    if (distance >= best) continue;
                    best = distance;
                    nearest = i;
                }
                v = nearest switch
                {
                    0 => v with { X = low.X },
                    1 => v with { Y = low.Y },
                    2 => v with { Z = low.Z },
                    3 => v with { X = high.X },
                    4 => v with { Y = high.Y },
                    _ => v with { Z = high.Z }
                };
            }
            point = v + origin;
        }
    }

    /// Build the hand frame with Z along the fingers and Y out of its back.
    public static Mat Palmed(Vec fwd, Vec palm)
    {
        fwd /= fwd.Length;
        Vec back = -palm;
        back -= back.Dot(fwd) * fwd;
        back /= back.Length;
        return Mat.Columns(back.Cross(fwd), back, fwd);
    }

    internal static (Vec Wrist, Vec Fwd, Vec Palm) Fixed(JsonObject row, string side)
    {
        var flip = side == "R" ? Vector(row, "flip", new(-1, 1, 1)) : Vec.One;
        return (Vector(row, "wrist") * flip, Vector(row, "fwd") * flip, Vector(row, "palm") * flip);
    }
}
