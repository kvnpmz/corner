using System.Globalization;
using System.Text.Json.Nodes;

namespace Gia;

public static partial class MeshChecks
{
    /// Return inclusive first and last frame numbers for every continuous run.
    public static int[][] Spans(IEnumerable<int> frames)
    {
        List<int[]> result = [];
        foreach (int f in frames.Distinct().Order())
        {
            if (result.Count > 0 && f == result[^1][1] + 1) result[^1][1] = f;
            else result.Add([f, f]);
        }
        return result.ToArray();
    }

    static JsonObject Hit(MeshHit hit) => new()
    {
        ["count"] = hit.Count, ["depth"] = hit.Depth, ["at"] = hit.At.ToJson(),
        ["inside"] = hit.Inside, ["measured"] = hit.Measured
    };

    static MeshHit Hit(JsonObject row) => new(row.I("count"), row.N("depth"), Vec.From(row["at"]),
        row["inside"]?.Int(), row.S("measured"));

    static string Describe(JsonObject problem, int first, int last)
    {
        string span = first == last ? $"frame {first}" : $"frames {first}-{last}";
        string at = first == last ? "" : $", worst at {problem.I("frame")}";
        string name = problem.S("first"), second = problem.S("second");
        double allow = problem.N("allow");
        string allowed = allow == 0 ? "" : $", over the {LengthText(allow)} allowed";
        return problem.S("kind") switch
        {
            "crossing" => $"{span}: {CrossingText(Hit(problem.O("hit")), name, second)}{allowed}{at}",
            "join" => $"{span} {name} costume join: head and collar or cuff and hem open {LengthText(problem.N("value"))}{at}",
            "sole" => $"{span} {name} shoes and floor: sole {LengthText(-problem.N("value"))} below the floor{at}",
            "duplicates" => $"{span} {name} costume: {(int)problem.N("value")} duplicate triangles{at}",
            "zero" => $"{span} {name} costume: {(int)problem.N("value")} zero-area triangles{at}",
            "empty" => $"{span} {name} and {second}: declared mesh {problem.S("value")} is empty",
            _ => $"{span} {name} costume: {problem.S("value")}"
        };
    }

    static (string Kind, string First, string Second) Key(JsonObject row) =>
        (row.S("kind"), row.S("first"), row.S("second"));

    static double Severity(JsonObject problem) =>
        problem.S("kind") is "empty" or "costume" ? 0 : Math.Abs(problem.N("value"));

    /// Gather flickering contact into one case with all its stretches and its worst frame.
    public static JsonArray Cases(JsonObject report)
    {
        var result = new JsonArray();
        var groups = report.A("problems").Select(Data.Obj).GroupBy(Key)
            .OrderBy(g => g.Min(p => p.I("frame"))).ThenBy(g => g.Key.Kind, StringComparer.Ordinal)
            .ThenBy(g => g.Key.First, StringComparer.Ordinal).ThenBy(g => g.Key.Second, StringComparer.Ordinal);
        foreach (var group in groups)
        {
            var worst = group.MaxBy(Severity)!;
            var on = Spans(group.Select(p => p.I("frame")));
            string text = Describe(worst, on[0][0], on[^1][1]);
            if (on.Length > 1) text += $", in {on.Length} stretches";
            result.Add(new JsonObject
            {
                ["kind"] = group.Key.Kind, ["first"] = group.Key.First, ["second"] = group.Key.Second,
                ["on"] = Data.Array(on), ["worst"] = worst.I("frame"), ["value"] = worst["value"]?.DeepClone(),
                ["allow"] = worst.N("allow"), ["text"] = text
            });
        }
        return result;
    }

    /// Merge consecutive problems for one actor or pair, leaving separate stretches on separate lines.
    public static string[] Findings(JsonObject report)
    {
        List<(int Start, int End, JsonObject Worst)> runs = [];
        var ordered = report.A("problems").Select(Data.Obj).OrderBy(p => p.S("kind"), StringComparer.Ordinal)
            .ThenBy(p => p.S("first"), StringComparer.Ordinal).ThenBy(p => p.S("second"), StringComparer.Ordinal)
            .ThenBy(p => p.I("frame"));
        foreach (var item in ordered)
        {
            int frame = item.I("frame");
            if (runs.Count == 0 || Key(runs[^1].Worst) != Key(item) || frame != runs[^1].End + 1)
                runs.Add((frame, frame, item));
            else
            {
                var (start, _, worst) = runs[^1];
                runs[^1] = (start, frame, Severity(item) > Severity(worst) ? item : worst);
            }
        }
        return runs.OrderBy(r => r.Start).ThenBy(r => r.Worst.S("kind"), StringComparer.Ordinal)
            .ThenBy(r => r.Worst.S("first"), StringComparer.Ordinal)
            .Select(r => Describe(r.Worst, r.Start, r.End)).ToArray();
    }

    /// Summarise the frames, measured surfaces and skipped cast members of one sweep.
    public static string Headline(JsonObject report)
    {
        int measured = 0;
        double join = 0, sole = double.PositiveInfinity;
        foreach (var (_, entry) in report.O("figures"))
        {
            measured += entry.Obj().I("frames");
            var worst = entry.Obj().O("worst");
            if (worst.ContainsKey("join")) join = Math.Max(join, worst.A("join")[0].Num());
            if (worst.ContainsKey("sole")) sole = Math.Min(sole, worst.A("sole")[0].Num());
        }
        string text = $"{measured} figure frames over {report.I("frames")} frames, {report.I("pairs")} declared pair checks";
        text += $", widest join {LengthText(join)}";
        if (double.IsFinite(sole)) text += $", lowest sole {LengthText(Math.Abs(sole))} {(sole < 0 ? "below" : "above")} the floor";
        var skipped = report.O("skipped");
        if (skipped.Count > 0) text += ", skipped " + string.Join(", ",
            skipped.OrderBy(item => item.Key, StringComparer.Ordinal).Select(item => $"{item.Key} ({item.Value.Str()})"));
        return text + ", " + report.N("seconds").ToString("F1", CultureInfo.InvariantCulture) + $" s on {report.I("workers")} workers";
    }

    static JsonNode? Plain(JsonNode? node)
    {
        if (node is JsonObject row)
        {
            var copy = new JsonObject();
            foreach (var (key, value) in row) copy.Add(key, Plain(value));
            return copy;
        }
        if (node is JsonArray items) return new JsonArray(items.Select(Plain).ToArray());
        if (node.IsNumber() && !node.IsInt()) return Rounded(node.Num(), 7);
        return node?.DeepClone();
    }

    /// Write at most limit problem rows while keeping every case, finding and coverage range.
    public static JsonObject Summary(JsonObject report, int limit = 200)
    {
        var copy = new JsonObject();
        foreach (var (key, value) in report)
            copy[key] = key == "problems" ? new JsonArray(value.Arr().Take(limit).Select(Plain).ToArray()) : Plain(value);
        copy["findings"] = Data.Array(Findings(report));
        copy["cases"] = Plain(Cases(report));
        copy["headline"] = Headline(report);
        copy["units"] = "m";
        return copy;
    }

    public static void Require(JsonObject report, int shown = 5)
    {
        string[] lines = Findings(report);
        if (lines.Length == 0) return;
        string more = lines.Length > shown ? $"\n... {lines.Length - shown} more" : "";
        string plural = lines.Length > 1 ? "s" : "";
        throw new Failure($"{lines.Length} clearance problem{plural}\n{string.Join("\n", lines.Take(shown))}{more}");
    }
}
