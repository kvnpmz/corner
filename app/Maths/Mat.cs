using System.Runtime.InteropServices;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.Json.Serialization;

namespace Gia;

/// A three-by-three matrix in row order, applied to column vectors on the right.
[StructLayout(LayoutKind.Sequential)]
[JsonConverter(typeof(MatConverter))]
public readonly record struct Mat(Vec R0, Vec R1, Vec R2)
{
    public static readonly Mat Identity = new(Vec.UnitX, Vec.UnitY, Vec.UnitZ);

    public Mat(double xx, double xy, double xz, double yx, double yy, double yz, double zx, double zy, double zz)
        : this(new(xx, xy, xz), new(yx, yy, yz), new(zx, zy, zz)) { }

    public Mat(ReadOnlySpan<double> data) : this(
        new Vec(data.Length == 9 ? data[..3] : throw new ArgumentException("A matrix needs nine numbers.")),
        new Vec(data[3..6]), new Vec(data[6..9])) { }

    public Vec this[int row] => Row(row);
    public double this[int row, int column] => Row(row)[column];
    public Vec Row(int i) => i switch
    {
        0 => R0,
        1 => R1,
        2 => R2,
        _ => throw new ArgumentOutOfRangeException(nameof(i))
    };
    public Vec Col(int i) => new(R0[i], R1[i], R2[i]);
    public static Mat Columns(Vec x, Vec y, Vec z) => new(x.X, y.X, z.X, x.Y, y.Y, z.Y, x.Z, y.Z, z.Z);
    public Mat T => Columns(R0, R1, R2);
    public Mat Transpose() => T;
    public double Trace => R0.X + R1.Y + R2.Z;
    public bool IsFinite => R0.IsFinite && R1.IsFinite && R2.IsFinite;

    public static Mat operator -(Mat a) => new(-a.R0, -a.R1, -a.R2);
    public static Mat operator +(Mat a, Mat b) => new(a.R0 + b.R0, a.R1 + b.R1, a.R2 + b.R2);
    public static Mat operator -(Mat a, Mat b) => new(a.R0 - b.R0, a.R1 - b.R1, a.R2 - b.R2);
    public static Mat operator *(Mat a, double b) => new(a.R0 * b, a.R1 * b, a.R2 * b);
    public static Mat operator *(double a, Mat b) => b * a;
    public static Mat operator /(Mat a, double b) => new(a.R0 / b, a.R1 / b, a.R2 / b);
    public static Vec operator *(Mat a, Vec b) => new(a.R0.ColumnDot(b), a.R1.ColumnDot(b), a.R2.ColumnDot(b));
    public static Vec operator *(Vec a, Mat b) => new(a.Dot(b.Col(0)), a.Dot(b.Col(1)), a.Dot(b.Col(2)));
    public Vec TransformRow(Vec p) => new(R0.MatrixDot(p), R1.MatrixDot(p), R2.MatrixDot(p));
    public static Mat operator *(Mat a, Mat b)
    {
        var t = b.T;
        return new(t.TransformRow(a.R0), t.TransformRow(a.R1), t.TransformRow(a.R2));
    }

    public static Mat From(JsonNode? data)
    {
        if (data is not JsonArray { Count: 3 } rows) throw new JsonException("A matrix needs three rows.");
        return new(Vec.From(rows[0]), Vec.From(rows[1]), Vec.From(rows[2]));
    }

    public double[][] ToArray() => [R0.ToArray(), R1.ToArray(), R2.ToArray()];
    public JsonArray ToJson() => new(R0.ToJson(), R1.ToJson(), R2.ToJson());
    public override string ToString() => $"[{R0}, {R1}, {R2}]";
}

sealed class MatConverter : JsonConverter<Mat>
{
    public override Mat Read(ref Utf8JsonReader reader, Type type, JsonSerializerOptions options)
    {
        if (reader.TokenType != JsonTokenType.StartArray) throw new JsonException("Expected a matrix.");
        Span<Vec> rows = stackalloc Vec[3];
        for (int i = 0; i < 3; i++)
        {
            if (!reader.Read()) throw new JsonException("Expected a matrix row.");
            rows[i] = VecConverter.Read(ref reader);
        }
        if (!reader.Read() || reader.TokenType != JsonTokenType.EndArray) throw new JsonException("A matrix needs three rows.");
        return new(rows[0], rows[1], rows[2]);
    }

    public override void Write(Utf8JsonWriter writer, Mat value, JsonSerializerOptions options)
    {
        writer.WriteStartArray();
        for (int i = 0; i < 3; i++) VecConverter.Write(writer, value.Row(i));
        writer.WriteEndArray();
    }
}
