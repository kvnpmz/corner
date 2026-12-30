using System.Runtime.InteropServices;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.Json.Serialization;

namespace Gia;

/// A double-precision position, direction or colour, stored as three adjacent numbers.
[StructLayout(LayoutKind.Sequential)]
[JsonConverter(typeof(VecConverter))]
public readonly record struct Vec(double X, double Y, double Z)
{
    public static readonly Vec Zero = default;
    public static readonly Vec One = new(1, 1, 1);
    public static readonly Vec UnitX = new(1, 0, 0);
    public static readonly Vec UnitY = new(0, 1, 0);
    public static readonly Vec UnitZ = new(0, 0, 1);

    public Vec(double all) : this(all, all, all) { }
    public Vec(ReadOnlySpan<double> data) : this(data.Length == 3 ? data[0] : throw new ArgumentException("An XYZ vector needs three numbers."), data[1], data[2]) { }

    public double this[int index] => index switch
    {
        0 => X,
        1 => Y,
        2 => Z,
        _ => throw new ArgumentOutOfRangeException(nameof(index))
    };

    public double LengthSquared => (X * X + Y * Y) + Z * Z;
    public double Length => Math.Sqrt(LengthSquared);
    public Vec Unit => this / (Length + 1e-12);
    public bool IsFinite => double.IsFinite(X) && double.IsFinite(Y) && double.IsFinite(Z);

    public double Dot(Vec b) => (X * b.X + Y * b.Y) + Z * b.Z;
    internal double MatrixDot(Vec b) => Math.FusedMultiplyAdd(Z, b.Z, Math.FusedMultiplyAdd(Y, b.Y, X * b.X));
    internal double ColumnDot(Vec b) => Math.FusedMultiplyAdd(Z, b.Z, Math.FusedMultiplyAdd(X, b.X, Y * b.Y));
    public Vec Cross(Vec b) => new(Y * b.Z - Z * b.Y, Z * b.X - X * b.Z, X * b.Y - Y * b.X);
    public static double Dot(Vec a, Vec b) => a.Dot(b);
    public static Vec Cross(Vec a, Vec b) => a.Cross(b);

    public static Vec operator -(Vec a) => new(-a.X, -a.Y, -a.Z);
    public static Vec operator +(Vec a, Vec b) => new(a.X + b.X, a.Y + b.Y, a.Z + b.Z);
    public static Vec operator -(Vec a, Vec b) => new(a.X - b.X, a.Y - b.Y, a.Z - b.Z);
    public static Vec operator *(Vec a, Vec b) => new(a.X * b.X, a.Y * b.Y, a.Z * b.Z);
    public static Vec operator /(Vec a, Vec b) => new(a.X / b.X, a.Y / b.Y, a.Z / b.Z);
    public static Vec operator +(Vec a, double b) => new(a.X + b, a.Y + b, a.Z + b);
    public static Vec operator -(Vec a, double b) => new(a.X - b, a.Y - b, a.Z - b);
    public static Vec operator *(Vec a, double b) => new(a.X * b, a.Y * b, a.Z * b);
    public static Vec operator /(Vec a, double b) => new(a.X / b, a.Y / b, a.Z / b);
    public static Vec operator +(double a, Vec b) => b + a;
    public static Vec operator -(double a, Vec b) => new(a - b.X, a - b.Y, a - b.Z);
    public static Vec operator *(double a, Vec b) => b * a;
    public static Vec operator /(double a, Vec b) => new(a / b.X, a / b.Y, a / b.Z);
    public static implicit operator Vec((double X, double Y, double Z) v) => new(v.X, v.Y, v.Z);

    public static Vec From(JsonNode? data)
    {
        if (data is not JsonArray { Count: 3 } row)
            throw new JsonException("An XYZ vector needs three numbers.");
        return new(Number(row[0]), Number(row[1]), Number(row[2]));

        static double Number(JsonNode? n) => n is JsonValue v && v.TryGetValue<double>(out var d)
            ? d : n?.Deserialize<double>() ?? throw new JsonException("Missing vector coordinate.");
    }

    public double[] ToArray() => [X, Y, Z];
    public JsonArray ToJson() => new(X, Y, Z);
    public override string ToString() => FormattableString.Invariant($"[{X}, {Y}, {Z}]");
}

sealed class VecConverter : JsonConverter<Vec>
{
    public override Vec Read(ref Utf8JsonReader reader, Type type, JsonSerializerOptions options) => Read(ref reader);

    internal static Vec Read(ref Utf8JsonReader reader)
    {
        if (reader.TokenType != JsonTokenType.StartArray) throw new JsonException("Expected an XYZ vector.");
        Span<double> xyz = stackalloc double[3];
        for (int i = 0; i < 3; i++)
        {
            if (!reader.Read() || reader.TokenType != JsonTokenType.Number) throw new JsonException("Expected an XYZ coordinate.");
            xyz[i] = reader.GetDouble();
        }
        if (!reader.Read() || reader.TokenType != JsonTokenType.EndArray) throw new JsonException("An XYZ vector needs three numbers.");
        return new Vec(xyz);
    }

    public override void Write(Utf8JsonWriter writer, Vec value, JsonSerializerOptions options) => Write(writer, value);

    internal static void Write(Utf8JsonWriter writer, Vec value)
    {
        writer.WriteStartArray();
        writer.WriteNumberValue(value.X);
        writer.WriteNumberValue(value.Y);
        writer.WriteNumberValue(value.Z);
        writer.WriteEndArray();
    }
}
