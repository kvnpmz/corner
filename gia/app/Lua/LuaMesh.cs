using System.Text.Json.Nodes;

namespace Gia;

public sealed partial class LuaSet
{
    private readonly Stack<Mesh.Placement> placements = [];
    private readonly Stack<(Mesh Mesh, string Name, int Depth)> parts = [];
    private readonly Dictionary<string, Dictionary<string, float[]>> cache = new(StringComparer.Ordinal);
    private Mesh? mesh;
    private long vertices, cached;

    private void Reserve(long count)
    {
        if (count < 0 || count > 3_000_000 - vertices) throw new Failure("Too many vertices in one drawing call");
        vertices += count;
    }

    private static UV Pair(JsonNode? node) => node is JsonArray { Count: 2 } a
        ? new(a[0].Num(), a[1].Num()) : throw new Failure("Choose a pair of texture coordinates");

    private static Paint Colour(JsonNode? value)
    {
        if (value.IsString()) return value.Str();
        if (value.IsNumber()) return value.Num();
        var list = value.Arr();
        if (list.Count == 3 && list[0].IsNumber()) return Vec.From(list);
        return list.Select(c => c.IsString() ? Model.Col(c.Str()) : Vec.From(c)).ToArray();
    }

    private void Insert(Mesh m, Dictionary<string, float[]> batches)
    {
        var rotation = m.Rot;
        var pos = m.Pos;
        foreach (var (texture, batch) in batches)
        {
            Reserve(batch.Length / Packed.Stride);
            var copy = (float[])batch.Clone();
            for (int i = 0; i < copy.Length; i += Packed.Stride)
            {
                Vec p = pos + rotation * new Vec(copy[i], copy[i+1], copy[i+2]);
                Vec n = rotation * new Vec(copy[i+3], copy[i+4], copy[i+5]);
                copy[i] = (float)p.X;
                copy[i+1] = (float)p.Y;
                copy[i+2] = (float)p.Z;
                copy[i+3] = (float)n.X;
                copy[i+4] = (float)n.Y;
                copy[i+5] = (float)n.Z;
            }
            m.Append(texture, copy);
        }
    }

    private bool Part(Mesh m, string name)
    {
        if (cache.TryGetValue(name, out var existing))
        {
            Insert(m, existing);
            return true;
        }
        if (name.Length is 0 or > 256 || parts.Count >= 64 || parts.Any(item => item.Name == name))
            throw new Failure("Choose a distinct name for this part");
        parts.Push((m, name, placements.Count));
        mesh = new Mesh();
        return false;
    }

    private void Store(Mesh m, string name, bool ok)
    {
        if (!parts.TryPeek(out var parent) || parent.Name != name || parent.Depth != placements.Count)
            throw new Failure("Finish the current part before returning to its parent");
        mesh = parts.Pop().Mesh;
        if (!ok) return;
        var batches = m.Pack();
        long count = batches.Values.Sum(b => (long)b.Length / Packed.Stride);
        if (cache.Count >= 512 || cached + count > 1_500_000) throw new Failure("Too many cached vertices in this set");
        cache.Add(name, batches);
        cached += count;
        Insert(mesh, batches);
    }

    private void DrawHands(Mesh m, string key, Pose p, string? side)
    {
        Reserve(12_000);
        var figure = Resolve?.Invoke(key) ?? throw new Failure($"Missing actor for hand insert: {key}");
        var old = p.Touch;
        if (side != null)
        {
            Bones.Sign(side);
            p.Touch = (s, q) =>
            {
                if (s != side) Array.Fill(q, new Vec(0, -4, 0));
                else old?.Invoke(s, q);
            };
        }
        try { figure.DrawHands(m, p); }
        finally { p.Touch = old; }
    }

    /// Shape a garment from elliptical sections in the local frames of its joints.
    private Vec[][] Hoops(JsonArray profiles, int sides)
    {
        Data.Require(profiles.Count >= 2 && sides >= 3,"hoops","use two or more sections and at least three sides");
        Reserve(6L*profiles.Count*sides);
        var rings = new Vec[profiles.Count][];
        for (int j = 0; j < profiles.Count; j++)
        {
            var row = profiles[j].Arr();
            Data.Require(row.Count == 4,"hoops","give the origin, rotation and two radii");
            Vec origin = Vec.From(row[0]);
            Mat rotation = Mat.From(row[1]);
            double w = row[2].Num(), h = row[3].Num();
            var points = rings[j] = new Vec[sides];
            for (int i = 0; i < sides; i++)
            {
                double a = i*Math.PI*2/sides;
                points[i] = origin + rotation.TransformRow(new(w*Math.Sin(a),0,h*Math.Cos(a)));
            }
        }
        return rings;
    }

    private JsonNode? Shape(JsonNode?[] a)
    {
        var m = mesh ?? throw new Failure("Draw shapes in a set, prop, details or moving callback");
        JsonNode? Arg(int i) => a.ElementAtOrDefault(i);
        double N(int i, double other = 0) => Arg(i)?.Num() ?? other;
        bool B(int i, bool other = false) => Arg(i)?.Bool() ?? other;
        string Texture(int i)
        {
            string name = Arg(i)?.Str() ?? "grain";
            if (name.Length is 0 or > 256) throw new Failure("Choose a short texture name");
            return name;
        }
        int Sides(int i, int count)
        {
            int sides = Arg(i)?.Int() ?? count;
            if (sides is < 1 or > 8192) throw new Failure("Choose a positive number of sides up to 8192");
            return sides;
        }
        UV? Tile(int index) => Arg(index) is {} uv ? Pair(uv) : null;
        Vec[] Points(JsonNode? node) => node.Arr().Select(Vec.From).ToArray();
        double[][] Rows(int i) => a[i].Arr().Select(Data.Doubles).ToArray();
        switch (a[0].Str())
        {
            case "push":
                if (placements.Count >= 256) throw new Failure("Too many nested placements");
                placements.Push(m.At(Point(a[1]), RotationOf(a[2])));
                break;
            case "pop":
                if (placements.Count <= (parts.TryPeek(out var part) ? part.Depth : 0))
                    throw new Failure("No placement to close");
                placements.Pop().Dispose();
                break;
            case "insert": return Part(m, a[1].Str());
            case "store": Store(m, a[1].Str(), a[2].Bool()); break;
            case "box":
                Reserve(36);
                m.Box(Vec.From(a[1]), Vec.From(a[2]), Colour(a[3]), Texture(4), N(5, 1), N(6), Tile(7) ?? default, RotationOf(Arg(8)));
                break;
            case "ball":
                int ball = Sides(5, 10);
                Reserve(6L * (ball / 2 + 1) * ball);
                m.Ball(Vec.From(a[1]), a[2].IsNumber() ? new Vec(a[2].Num()) : Vec.From(a[2]),
                    Colour(a[3]), Texture(4), ball, N(6, .75), N(7));
                break;
            case "quad":
                Reserve(6);
                m.Quad(Points(a[1]), Colour(a[2]), Texture(3), Tile(4), Tile(5) ?? default, N(6),
                    Arg(7)?.Arr().Select(Pair).ToArray() ?? []);
                break;
            case "tube":
                int tube = Sides(5, 8);
                Reserve(6L * tube * (a[1].Arr().Count + 1));
                m.Tube(Points(a[1]), a[2].IsNumber() ? [a[2].Num()] : a[2].Doubles(), Colour(a[3]), Texture(4),
                    tube, N(6, .45), N(7), Tile(8), Arg(9) == null ? null : Vec.From(a[9]), B(10, true));
                break;
            case "lathe":
                int sides = Sides(5, 12);
                Reserve(6L * sides * Math.Max(1, a[2].Arr().Count));
                m.Lathe(Vec.From(a[1]), Rows(2), Colour(a[3]), Texture(4), sides, N(6, .4), N(7), Tile(8),
                    Tile(9) ?? default, Arg(10)?.Doubles(), N(11), N(12, 1));
                break;
            case "rings":
                var rings = a[1].Arr();
                Reserve(6L * rings.Count * rings[0].Arr().Count);
                m.Rings(rings.Select(Points).ToArray(), Colour(a[2]), Texture(3), N(4, .4), N(5), Tile(6),
                    Tile(7) ?? default, Arg(8)?.Doubles());
                break;
            case "hoops":
                m.Rings(Hoops(a[1].Arr(), Sides(4,20)), Colour(a[2]), Texture(3), N(5,.4), N(6), Tile(7));
                break;
            case "hang":
                Reserve(6);
                Lettering.Hang(m, Texture(1), N(2), N(3), Point(Arg(4)), B(5), N(6));
                break;
            case "vehicle":
                Reserve(36_000);
                StreetLife.Vehicle(m, a[1].Str(), a[2].Int());
                break;
            case "walker":
                Reserve(16_000);
                double[]? samples = Arg(7)?.Doubles();
                bool still = B(5);
                if (samples != null && !(samples.Length == 5 || still && samples.Length == 1))
                    throw new Failure("Sample sideways at the current frame and each leg's two steps");
                int sample = 0;
                StreetLife.Walker(m, a[1].Int(), N(2), Vec.From(a[3]), N(4), still, N(6, 32),
                    samples == null ? null : _ => samples[sample++]);
                break;
            case "hands": DrawHands(m, a[1].Str(), Lookup(a[2]), Arg(3)?.Str()); break;
            case "earpiece":
                Reserve(2048);
                Tux.Earpiece(m, Lookup(a[1]));
                break;
            case "band":
                Reserve(2048);
                var actor = Resolve?.Invoke(a[1].Str()) ?? throw new Failure("Choose an actor for the neckband");
                actor.Band(m);
                break;
            case "belt":
                Reserve(1024);
                Fittings.Belt(m, Lookup(a[1]), a[2].Int(), Point(a[3]), RotationOf(a[4]));
                break;
            case "show":
                int frame = a[1].Int();
                var shots = a[2].Arr().Select(Data.Int).ToArray();
                Reserve(24_000L * (1 + shots.Count(shot => (uint)(frame - shot) < 5)));
                MarvPistol.Show(m, frame, shots, N(3, 1));
                break;
            case "pistol":
                Reserve(24_000);
                MarvPistol.Draw(m, Arg(1)?.Int() ?? 0, Arg(2)?.Str() switch
                {
                    null or "take" => MarvPistol.Take, "prop" => MarvPistol.Prop, "flash" => MarvPistol.Flash,
                    _ => throw new Failure("Choose the take, prop or flash pistol")
                });
                break;
            case "coupe":
                Reserve(500_000);
                PinkCoupe.Draw(m, ControlsOf(Arg(1)), B(2, true), B(3, true), B(4, true), Arg(5)?.Strings());
                break;
            case "ticket":
                Reserve(256);
                Fittings.Ticket(m, Vec.From(a[1]), Vec.From(a[2]), Vec.From(a[3]), N(4));
                break;
            case "wipers":
                Reserve(12_000);
                Fittings.Wipers(m, B(1, true), N(2));
                break;
            default: throw new Failure("Unknown mesh operation");
        }
        return null;
    }
}
