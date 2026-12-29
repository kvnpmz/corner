using System.Runtime.InteropServices;

namespace Gia;

[StructLayout(LayoutKind.Sequential)]
public readonly record struct UV(double U, double V)
{
    public static readonly UV One = new(1, 1);
    public static UV operator +(UV a, UV b) => new(a.U + b.U, a.V + b.V);
    public static UV operator -(UV a, UV b) => new(a.U - b.U, a.V - b.V);
    public static UV operator *(UV a, UV b) => new(a.U * b.U, a.V * b.V);
    public static UV operator *(UV a, double b) => new(a.U * b, a.V * b);
    public static UV operator *(double a, UV b) => b * a;
    public static implicit operator UV((double U, double V) value) => new(value.U, value.V);
}

[StructLayout(LayoutKind.Sequential)]
public readonly record struct Face(long A, long B, long C)
{
    public int this[int i] => checked((int)(i switch
    {
        0 => A, 1 => B, 2 => C, _ => throw new ArgumentOutOfRangeException(nameof(i))
    }));
}

[StructLayout(LayoutKind.Sequential)]
public readonly record struct Quad(long A, long B, long C, long D)
{
    public int this[int i] => checked((int)(i switch
    {
        0 => A, 1 => B, 2 => C, 3 => D, _ => throw new ArgumentOutOfRangeException(nameof(i))
    }));
}

public static partial class Model
{
    public static readonly Vec X = Vec.UnitX, Y = Vec.UnitY, Z = Vec.UnitZ, O = Vec.Zero;
    public static double Rad(double degrees) => degrees * (Math.PI / 180);
    public static double Deg(double radians) => radians * (180 / Math.PI);
    public static double Length(Vec v) => v.Length;
    public static Vec Norm(Vec v) => v.Unit;
    public static Vec Cross3(Vec a, Vec b) => a.Cross(b);
    public static Vec Cross(Vec a, Vec b) => a.Cross(b);
    public static Vec[] Cross(ReadOnlySpan<Vec> a, ReadOnlySpan<Vec> b)
    {
        if (a.Length != b.Length && b.Length != 1) throw new ArgumentException("Incompatible rows for cross product.");
        var result = new Vec[a.Length];
        for (int i = 0; i < a.Length; i++) result[i] = a[i].Cross(b[b.Length == 1 ? 0 : i]);
        return result;
    }

    public static Mat Rx(double degrees)
    {
        var (s, c) = Math.SinCos(Rad(degrees));
        return new(1, 0, 0, 0, c, -s, 0, s, c);
    }

    public static Mat Ry(double degrees)
    {
        var (s, c) = Math.SinCos(Rad(degrees));
        return new(c, 0, s, 0, 1, 0, -s, 0, c);
    }

    public static Mat Rz(double degrees)
    {
        var (s, c) = Math.SinCos(Rad(degrees));
        return new(c, -s, 0, s, c, 0, 0, 0, 1);
    }

    /// Aim Y along a direction and keep Z near a reference pole.
    public static Mat Align(Vec y, Vec? reference = null)
    {
        y = y.Unit;
        Vec pole = reference ?? Z;
        if (Math.Abs(y.Dot(pole)) > .99) pole = X;
        var x = y.Cross(pole).Unit;
        return Mat.Columns(x, y, x.Cross(y));
    }

    public static double Sat(double x) => Math.Clamp(x, 0, 1);
    public static Vec Sat(Vec x) => new(Sat(x.X), Sat(x.Y), Sat(x.Z));
    public static double Ease(double x) => Motion.Ease(x);
    public static Vec Ease(Vec x) => new(Ease(x.X), Ease(x.Y), Ease(x.Z));
    public static Vec Mix(Vec a, Vec b, double x) => Motion.Mix(a, b, x);
    public static Vec Mix(Vec a, Vec b, Vec x) => a * (1 - x) + b * x;
    public static double Mix(double a, double b, double x) => Motion.Mix(a, b, x);

    public static Vec Col(Vec colour) => colour;
    public static Vec Col(double grey) => new(grey);
    public static Vec Col(string hex)
    {
        Span<byte> bytes = stackalloc byte[3];
        if (hex.Length != 6 || Convert.FromHexString(hex, bytes, out _, out int n) != System.Buffers.OperationStatus.Done || n != 3)
            throw new FormatException($"Expected six hexadecimal digits for an RGB colour, received {hex}.");
        return new Vec(bytes[0], bytes[1], bytes[2]) / 255;
    }

    public static Vec Lit(Vec colour, double v) => colour * v;
    public static Vec Lit(string hex, double v) => Col(hex) * v;
    public static Vec Lit(double grey, double v) => Col(grey) * v;

    /// Sum unit face normals in corner order, then normalise at each vertex.
    public static (Vec[] Vertex, Vec[] Face) Normals(ReadOnlySpan<Vec> points, ReadOnlySpan<Face> faces, ReadOnlySpan<Vec> raw = default)
    {
        if (!raw.IsEmpty && raw.Length != faces.Length)
            throw new ArgumentException("Supply one cross product per face.", nameof(raw));
        var face = new Vec[faces.Length];
        var vertex = new Vec[points.Length];
        for (int i = 0; i < faces.Length; i++)
        {
            var f = faces[i];
            if (raw.IsEmpty)
            {
                var a = points[Index(f[0], points.Length)];
                var b = points[Index(f[1], points.Length)];
                var c = points[Index(f[2], points.Length)];
                face[i] = (b - a).Cross(c - a).Unit;
            }
            else face[i] = raw[i].Unit;
        }
        for (int j = 0; j < 3; j++)
            for (int i = 0; i < faces.Length; i++)
                vertex[Index(faces[i][j], vertex.Length)] += face[i];
        for (int i = 0; i < vertex.Length; i++) vertex[i] = vertex[i].Unit;
        return (vertex, face);

        static int Index(int value, int length) => value < 0 ? value + length : value;
    }

    /// Place every first triangle before every second triangle, preserving draw order.
    public static Face[] Tri(ReadOnlySpan<Quad> quads)
    {
        var result = new Face[checked(2 * quads.Length)];
        for (int i = 0; i < quads.Length; i++)
        {
            var (a, b, c, d) = quads[i];
            result[i] = new(a, b, c);
            result[i + quads.Length] = new(a, c, d);
        }
        return result;
    }

    public static UV[] UVQuad(double u = 1, double v = 1) => [new(0, 0), new(u, 0), new(u, v), new(0, v)];

    static readonly RingCache<Quad> FacesBySize = new();
    static readonly RingCache<UV> MapsBySize = new();

    public static ReadOnlySpan<Quad> RingFaces(int bands, int sides)
    {
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(bands);
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(sides);
        return FacesBySize.Get(bands, sides, static (b, n) =>
        {
            var faces = new Quad[checked((b - 1) * n)];
            for (int i = 0; i < faces.Length; i++)
            {
                int k = i + 1;
                if (k % n == 0) k -= n;
                faces[i] = new(i, k, k + n, i + n);
            }
            return faces;
        });
    }

    /// Give each ring quad its own four UV pairs, including both sides of the seam.
    public static ReadOnlySpan<UV> RingUV(int bands, int sides, ReadOnlySpan<double> v = default)
    {
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(bands);
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(sides);
        if (v.IsEmpty)
            return MapsBySize.Get(bands, sides, static (b, n) =>
            {
                double[] rows = new double[b];
                if (b > 1)
                {
                    double step = 1.0 / (b - 1);
                    for (int j = 1; j < b - 1; j++) rows[j] = j * step;
                    rows[^1] = 1;
                }
                return Map(n, rows);
            });
        if (v.Length != bands) throw new ArgumentException("Supply one V coordinate per ring.", nameof(v));
        return Map(sides, v);

        static UV[] Map(int n, ReadOnlySpan<double> rows)
        {
            var chart = new UV[checked((rows.Length - 1) * n * 4)];
            int index = 0;
            for (int j = 0; j < rows.Length - 1; j++)
            {
                double start = rows[j], end = start + (rows[j + 1] - start);
                for (int i = 0; i < n; i++)
                {
                    double left = (double)i / n, right = left + 1.0 / n;
                    chart[index++] = new(left, start);
                    chart[index++] = new(right, start);
                    chart[index++] = new(right, end);
                    chart[index++] = new(left, end);
                }
            }
            return chart;
        }
    }

    sealed class RingCache<T>
    {
        readonly Lock sync = new();
        readonly LinkedList<(int, int)> order = new();
        readonly Dictionary<(int, int), (T[] Data, LinkedListNode<(int, int)> Node)> values = new();

        public T[] Get(int b, int n, Func<int, int, T[]> build)
        {
            lock (sync)
            {
                if (values.TryGetValue((b, n), out var found))
                {
                    order.Remove(found.Node);
                    order.AddLast(found.Node);
                    return found.Data;
                }
                T[] data = build(b, n);
                if (order.Count == 64)
                {
                    values.Remove(order.First!.Value);
                    order.RemoveFirst();
                }
                values.Add((b, n), (data, order.AddLast((b, n))));
                return data;
            }
        }
    }
}
