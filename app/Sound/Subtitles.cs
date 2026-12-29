using System.Text.Json.Nodes;

namespace Gia;

public static partial class Subtitles
{
    /// Locate the bottom of the two-line subtitle area on the full-size picture.
    public static int Place(JsonNode? value, string where)
    {
        int bottom = value.IsInt() ? value.Int() : value.IsString() ? value.Str() switch { "high" => 330, "low" => 1000, _ => -1 } : -1;
        Data.Require(bottom is >= 240 and <= 1040, where, "use low, high or the bottom edge of the text in pixels, 240 to 1040");
        return bottom;
    }
}
