using System.Text.Json.Nodes;
using System.Text.Json.Serialization;

namespace Gia;

public sealed partial record Pose
{
    [JsonIgnore] public Action<Vec[]>? Cushion { get; set; }
    [JsonIgnore] public (Surface Seat, double Minimum)? SeatKey { get; set; }
}

/// A horizontal table or seat, located by its centre in the XZ plane.
public readonly record struct Surface
{
    public double X { get; }
    public double Z { get; }
    public double Width { get; }
    public double Depth { get; }
    public double Height { get; }
    public double Turn { get; }
    private readonly double sin, cos;

    public Surface(double x, double z, double width, double depth, double height, double turn = 0)
    {
        if (width <= 0 || depth <= 0) throw new Failure("Surface dimensions must be positive");
        (X, Z, Width, Depth, Height, Turn) = (x, z, width, depth, height, turn);
        (sin, cos) = Math.SinCos(Model.Rad(turn));
    }

    public static Surface From(JsonArray row) =>
        new(row[0].Num(), row[1].Num(), row[2].Num(), row[3].Num(), row[4].Num(), row.Count > 5 ? row[5].Num() : 0);

    public Vec Local(Vec point)
    {
        if (Turn == 0) return point;
        double x = point.X - X, z = point.Z - Z;
        return new(X + x * cos - z * sin, point.Y, Z + x * sin + z * cos);
    }

    public (double X, double Z) Margins(Vec point)
    {
        Vec q = Local(point);
        return (Width / 2 - Math.Abs(q.X - X), Depth / 2 - Math.Abs(q.Z - Z));
    }
}

public static class Furniture
{
    /// Return the original vertices' heights and cuts along edges that cross the clipping plane.
    public static double[] ClippedY(ReadOnlySpan<Vec> triangles, double z, bool front = true)
    {
        if (triangles.Length % 3 != 0) throw new ArgumentException("Expected triangles in groups of three vertices.");
        List<double> kept = [], cuts = [];
        for (int i = 0; i < triangles.Length; i++)
        {
            var a = triangles[i];
            var b = triangles[i % 3 == 0 ? i + 2 : i - 1];
            if (front ? a.Z >= z : a.Z <= z) kept.Add(a.Y);
            if ((a.Z > z) != (b.Z > z)) cuts.Add(a.Y + (b.Y - a.Y) * (z - a.Z) / (b.Z - a.Z));
        }
        return [..kept, ..cuts];
    }

    private sealed class Constraints
    {
        private readonly Surface table, seat;
        private readonly double seatMin, wide, soft, deep, gentle;

        public Constraints(Surface table, Surface seat, double seatMin, double facing)
        {
            this.table = table;
            this.seat = seat;
            this.seatMin = seatMin;
            double ahead = Math.Cos(Model.Rad(facing - table.Turn));
            ahead *= ahead;
            static (double, double) Reach(double u) => (.024 * (1 - u) + .110 * u, .024 * (1 - u) + .035 * u);
            (wide, soft) = Reach(1 - ahead);
            (deep, gentle) = Reach(ahead);
        }

        public void Press(Vec[] world)
        {
            foreach (ref Vec p in world.AsSpan())
            {
                var (x, z) = table.Margins(p);
                double on = Model.Ease((z + deep) / gentle) * Model.Ease((x + wide) / soft);
                p = p with { Y = p.Y + on * Math.Max(0, table.Height + .002 - p.Y) };
            }
        }

        public void PressCoat(Vec[] world, Face[] faces)
        {
            Press(world);
            double floor = table.Height + .0007;
            Span<Vec> flat = world.Length <= 1024 ? stackalloc Vec[world.Length] : new Vec[world.Length];
            Span<bool> inside = world.Length <= 1024 ? stackalloc bool[world.Length] : new bool[world.Length];
            for (int i = 0; i < world.Length; i++)
            {
                var q = flat[i] = table.Local(world[i]);
                inside[i] = table.Width / 2 - Math.Abs(q.X - table.X) >= 0 &&
                            table.Depth / 2 - Math.Abs(q.Z - table.Z) >= -.0015;
                if (inside[i] && q.Y < floor) world[i] = world[i] with { Y = floor };
            }
            static double Crossing(double a, double b, double centre, double half)
            {
                double d = a - centre;
                return Math.Abs(d) > half ? (Math.Sign(d) * half - d) / (b - a) : 0;
            }
            for (int direction = 0; direction < 2; direction++)
            {
                foreach (var face in faces)
                {
                    for (int edge = 0; edge < 3; edge++)
                    {
                        int u = face[edge], v = face[(edge + 2) % 3];
                        if (direction == 1) (u, v) = (v, u);
                        if (world[u].Y >= floor || !inside[v]) continue;
                        double across = Crossing(flat[u].X, flat[v].X, table.X, table.Width / 2);
                        double along = Crossing(flat[u].Z, flat[v].Z, table.Z, table.Depth / 2 + .0015);
                        double enter = Math.Max(0, Math.Max(across, along));
                        double height = world[u].Y + (floor - world[u].Y) / enter;
                        if (height > world[v].Y) world[v] = world[v] with { Y = height };
                    }
                }
            }
        }

        public void Touch(string side, Vec[] points)
        {
            foreach (ref Vec p in points.AsSpan())
            {
                var (x, z) = table.Margins(p);
                if (x >= 0 && z >= -.004) p = p with { Y = Math.Max(p.Y, table.Height + .0005) };
            }
        }

        public void Cushion(Vec[] points)
        {
            foreach (ref Vec p in points.AsSpan())
            {
                var (x, z) = seat.Margins(p);
                if (x >= 0 && z >= 0 && p.Y > seatMin) p = p with { Y = Math.Max(p.Y, seat.Height) };
            }
        }
    }

    /// Install table and cushion constraints before the figure and clothing are built.
    public static Pose Hooks(Pose pose, Surface table, Surface seat, double? seatMin = null, double facing = 0)
    {
        double minimum = seatMin ?? seat.Height - .157;
        var constraints = new Constraints(table, seat, minimum, facing);
        pose.Press = constraints.Press;
        pose.PressCoat = constraints.PressCoat;
        pose.Touch = constraints.Touch;
        pose.Cushion = constraints.Cushion;
        pose.SeatKey = (seat, minimum);
        return pose;
    }

    /// Keep clothing and hands above nearby tables and the sitter's legs above the pad.
    public static Pose Around(Pose pose, IEnumerable<Surface> tables, Surface? seat = null)
    {
        Vec root = pose.P["root"];
        Mat turn = pose.R["root"];
        double facing = Model.Deg(Math.Atan2(turn[0, 2], turn[2, 2]));
        Surface pad = seat ?? new Surface(root.X, root.Z, .001, .001, -9);
        double minimum = pad.Height - .157;
        Action<Vec[]>? press = null;
        Action<Vec[], Face[]>? coat = null;
        Action<string, Vec[]>? touch = null;
        foreach (var table in tables)
        {
            var (x, z) = table.Margins(root);
            if (Math.Min(x, z) <= -.9) continue;
            var constraints = new Constraints(table, pad, minimum, facing);
            press += constraints.Press;
            coat += constraints.PressCoat;
            touch += constraints.Touch;
        }
        if (press != null)
        {
            pose.Press = press;
            pose.PressCoat = coat;
            pose.Touch = touch;
        }
        if (seat != null)
        {
            pose.Cushion = new Constraints(pad, pad, minimum, facing).Cushion;
            pose.SeatKey = (pad, minimum);
        }
        return pose;
    }
}
