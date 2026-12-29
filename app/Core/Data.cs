using System.Diagnostics.CodeAnalysis;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace Gia;

public static class Data
{
    public static JsonNode? Node(object? value) => value is JsonNode json ? json.DeepClone() : JsonSerializer.SerializeToNode(value, Files.Json);
    public static JsonObject Object(object value) => Node(value).Obj();
    public static JsonArray Array(object value) => Node(value).Arr();
    public static JsonObject Obj(this JsonNode? value) => value as JsonObject ?? throw new Failure("Expected a table of named values");
    public static JsonArray Arr(this JsonNode? value) => value as JsonArray ?? throw new Failure("Expected an array");
    public static string Str(this JsonNode? value) => value is JsonValue v && v.TryGetValue<string>(out var s) ? s : throw new Failure("Expected text");
    public static bool Bool(this JsonNode? value) => value is JsonValue v && v.TryGetValue<bool>(out var flag) ? flag : throw new Failure("Expected true or false");
    public static bool IsString([NotNullWhen(true)] this JsonNode? value) => value?.GetValueKind() == JsonValueKind.String;
    public static bool IsInt([NotNullWhen(true)] this JsonNode? value) => value is JsonValue v && (v.TryGetValue<int>(out _) ||
        v.TryGetValue<long>(out var n) && n is >= int.MinValue and <= int.MaxValue);
    public static bool IsNumber([NotNullWhen(true)] this JsonNode? value) => value is JsonValue v &&
        v.GetValueKind() == JsonValueKind.Number && double.IsFinite(Number(v));
    public static double Num(this JsonNode? value) => value is JsonValue v && v.GetValueKind() == JsonValueKind.Number &&
        Number(v) is var x && double.IsFinite(x) ? x : throw new Failure("Expected a finite number");
    public static int Int(this JsonNode? value)
    {
        if (value is JsonValue v)
        {
            if (v.TryGetValue<int>(out var i)) return i;
            if (v.TryGetValue<long>(out var n) && n is >= int.MinValue and <= int.MaxValue) return (int)n;
        }
        throw new Failure("Expected a whole number");
    }

    static double Number(JsonValue v)
    {
        if (v.TryGetValue<double>(out var x)) return x;
        if (v.TryGetValue<int>(out var i)) return i;
        if (v.TryGetValue<long>(out var n)) return n;
        if (v.TryGetValue<float>(out var f)) return f;
        return double.TryParse(v.ToJsonString(), System.Globalization.CultureInfo.InvariantCulture, out x) ? x : double.NaN;
    }

    public static double[] Doubles(this JsonNode? value) => value.Arr().Select(Num).ToArray();
    public static string[] Strings(this JsonNode? value) => value.Arr().Select(Str).ToArray();
    public static string S(this JsonObject obj, string key, string fallback = "") => obj[key]?.Str() ?? fallback;
    public static double N(this JsonObject obj, string key, double fallback = 0) => obj.TryGetPropertyValue(key, out var v) ? v.Num() : fallback;
    public static int I(this JsonObject obj, string key, int fallback = 0) => obj.TryGetPropertyValue(key, out var v) ? v.Int() : fallback;
    public static bool B(this JsonObject obj, string key, bool fallback = false) => obj.TryGetPropertyValue(key, out var v) ? v.Bool() : fallback;
    public static JsonObject O(this JsonObject obj, string key) => obj.TryGetPropertyValue(key, out var v) ? v.Obj() : new();
    public static JsonArray A(this JsonObject obj, string key) => obj.TryGetPropertyValue(key, out var v) ? v.Arr() : [];
    public static IEnumerable<string> Keys(this JsonObject obj) => obj.Select(pair => pair.Key);
    public static JsonObject Merge(this JsonObject obj, JsonObject other)
    {
        var merged = obj.DeepClone().AsObject();
        foreach (var (name, value) in other) merged[name] = value?.DeepClone();
        return merged;
    }

    public static void Require([DoesNotReturnIf(false)] bool ok, string where, string fix)
    {
        if (!ok) throw new Failure($"{where}: {fix}");
    }

    public static void Fields(JsonObject row, string allowed, string where)
    {
        var extras = row.Keys().Except(allowed.Split(' ', StringSplitOptions.RemoveEmptyEntries)).Order().ToArray();
        Require(extras.Length == 0, where, "remove unknown fields " + string.Join(", ", extras));
    }

    public static double Ramp(double f, double a, double b) => b <= a ? (f >= b ? 1 : 0) : Motion.Ease(f, a, b);
    public static double Near(double angle, double about = 0)
    {
        double delta = (angle - about + 180) % 360;
        return about + (delta < 0 ? delta + 360 : delta) - 180;
    }
}
