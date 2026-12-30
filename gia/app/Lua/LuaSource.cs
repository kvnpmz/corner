using System.Globalization;
using System.Text;
using System.Text.Json.Nodes;

namespace Gia;

public sealed partial class FilmLua
{
    /// Translate a JSON document to an editable Lua module.
    public static string Encode(JsonNode? data, bool preserveOrder = false) =>
        "return " + Literal(data, preserveOrder) + "\n";

    /// Write a Lua expression that preserves JSON nulls, Unicode, arrays and object keys.
    public static string Literal(JsonNode? data, bool preserveOrder = false)
    {
        var text = new StringBuilder();
        WriteLiteral(text, data, preserveOrder, 0);
        return text.ToString();
    }

    private static void WriteLiteral(StringBuilder text, JsonNode? data, bool preserveOrder, int depth)
    {
        switch (data)
        {
            case null:
                text.Append("null");
                break;
            case JsonValue scalar when scalar.TryGetValue<string>(out var value):
                Quote(text, value);
                break;
            case JsonValue scalar:
                var token = scalar.ToJsonString();
                text.Append(token == "-9223372036854775808" ? "(-9223372036854775807-1)" : token);
                break;
            case JsonArray { Count: 0 }:
                text.Append("array{}");
                break;
            case JsonObject { Count: 0 }:
                text.Append("{}");
                break;
            case JsonArray rows when rows.Count <= 12 && rows.All(row => row is JsonValue or null):
                text.Append('{');
                for (int i = 0; i < rows.Count; ++i)
                {
                    if (i != 0) text.Append(", ");
                    WriteLiteral(text, rows[i], preserveOrder, depth + 1);
                }
                text.Append('}');
                break;
            case JsonArray rows:
                text.Append("{\n");
                foreach (var item in rows)
                {
                    text.Append(' ', 2 * (depth + 1));
                    WriteLiteral(text, item, preserveOrder, depth + 1);
                    text.Append(",\n");
                }
                text.Append(' ', 2 * depth).Append('}');
                break;
            case JsonObject fields:
                text.Append(preserveOrder ? "ordered{\n" : "{\n");
                foreach (var (key, item) in fields)
                {
                    text.Append(' ', 2 * (depth + 1));
                    if (!preserveOrder) text.Append('[');
                    Quote(text, key);
                    text.Append(preserveOrder ? ", " : "] = ");
                    WriteLiteral(text, item, preserveOrder, depth + 1);
                    text.Append(",\n");
                }
                text.Append(' ', 2 * depth).Append('}');
                break;
        }
    }

    private static void Quote(StringBuilder output, string text)
    {
        output.Append('"');
        foreach (var c in text)
        {
            if (c is '"' or '\\') output.Append('\\').Append(c);
            else if (c < ' ') output.Append('\\').Append(((int)c).ToString("D3", CultureInfo.InvariantCulture));
            else output.Append(c);
        }
        output.Append('"');
    }
}
