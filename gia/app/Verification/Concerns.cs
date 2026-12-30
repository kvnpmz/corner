using System.Text.Json.Nodes;

namespace Gia;

public static partial class Verification
{
    /// Keep warnings from the exact checks we reused and add the new findings that need attention.
    public static JsonArray Concerns(JsonObject report,JsonObject? prior)
    {
        var steps=report.A("steps").Select(Data.Obj).ToArray();
        var reused=steps.Where(s=>s.B("reused")).Select(s=>s.S("name")).ToHashSet(StringComparer.Ordinal);
        var result=new JsonArray();
        foreach (var warning in prior?.A("warnings").Select(Data.Obj) ?? [])
            if (reused.Contains(warning.S("check"))) result.Add(warning.DeepClone());
        foreach (var step in steps.Where(s=>!reused.Contains(s.S("name"))))
            foreach (var finding in (step["findings"] as JsonArray ?? []).Select(Data.Obj))
                if (finding.S("level")=="warn")
                    result.Add(Data.Object(new { check=step.S("name"),message=finding.S("message") }));
        return result;
    }
}
