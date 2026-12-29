using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

/// Inspect the authored Lua without executing any film code.
public static partial class Fitness
{
    public sealed record Finding(string Key,string Level,string Message);

    private static IEnumerable<string> Tree(string folder)
    {
        if (!Directory.Exists(folder)) yield break;
        foreach (string name in Directory.EnumerateFileSystemEntries(folder).Order(StringComparer.Ordinal))
        {
            if (new FileInfo(name).LinkTarget != null || !Directory.Exists(name)) yield return name;
            else foreach (var child in Tree(name)) yield return child;
        }
    }

    private static IEnumerable<string> Shared(Context ctx)
    {
        foreach (string folder in new[] { "house","library" })
        {
            var local = ctx.PathTo(folder);
            var root = Directory.Exists(local) ? local : Files.Inside(ctx.Home,folder);
            if (folder == "library" && !Directory.Exists(local) && ctx.Root != ctx.Home) continue;
            foreach (string path in Tree(root))
                if (Path.GetExtension(path) == ".lua" && Files.Singular(path)) yield return path;
        }
    }

    public static (Finding[] Findings,JsonObject Lines) Static(Context ctx,int n,bool warnings=true)
    {
        var findings = new List<Finding>();
        var excluded = new JsonArray();
        var folder = Contracts.Slot(ctx,n);
        var modules = new Dictionary<string,string>();
        int raw = 0, authored = 0;
        foreach (var path in Tree(folder))
        {
            string rel = Path.GetRelativePath(folder,path);
            if (new FileInfo(path).LinkTarget != null)
            {
                findings.Add(new("F1","failure","linked "+rel));
                continue;
            }
            if (rel.StartsWith("out/",StringComparison.Ordinal) &&
                !Regex.IsMatch(rel,@"^out/work/early/night(?:-previous-\d+)?/inputs/")) continue;
            string ext = Path.GetExtension(path);
            if (rel.StartsWith("media/",StringComparison.Ordinal) && (ext is ".lua" or ".luac" or ".py" or ".pyc" or ".so" or ".sh" or ".glsl" ||
                !OperatingSystem.IsWindows() && ((int)File.GetUnixFileMode(path)&73) != 0))
                findings.Add(new("F1","failure","executable media "+rel));
            if (ext != ".lua") continue;
            if (!Files.Singular(path))
            {
                findings.Add(new("F1","failure","alias "+rel));
                continue;
            }
            int count = File.ReadLines(path).Count(line => !string.IsNullOrWhiteSpace(line));
            raw += count;
            if (rel.StartsWith("out/",StringComparison.Ordinal))
            {
                excluded.Add(Data.Node(new { path=rel,lines=count,reason="workprint snapshot" }));
                continue;
            }
            authored += count;
            try
            {
                var (_,tokens,imports) = LuaSyntax.Parse(path);
                foreach (string module in imports)
                    if (Regex.IsMatch(module,@"(?:^|[./\\])(?:archive|discard|films|episodes|part\d+|media)(?:[./\\]|$)|\.\.|[/\\]"))
                        findings.Add(new("F1","failure",$"{rel} imports {module}"));
                modules[rel] = tokens;
            }
            catch (Exception error) when (error is InvalidDataException or IOException or Failure or ArgumentException)
            {
                findings.Add(new("F1","failure",rel+" "+error.Message));
            }
        }
        if (modules.Count > 0)
        {
            foreach (string shared in Shared(ctx))
            {
                string other = LuaSyntax.Parse(shared).Tokens;
                string name = Path.GetRelativePath(shared.StartsWith(ctx.Root+"/",StringComparison.Ordinal) ? ctx.Root : ctx.Home,shared);
                foreach (var (rel,source) in modules)
                {
                    if (source == other) findings.Add(new("F2","failure",$"{rel} resembles {name} (1.000)"));
                    else if (warnings && Similarity.Ratio(source,other) is >= .95 and var ratio)
                        findings.Add(new("F2","warning",$"{rel} resembles {name} ({ratio:F3})"));
                }
            }
        }
        if (authored > 1500) findings.Add(new("F3",authored > 3000 ? "failure" : "warning",$"{authored} authored lines"));
        return (findings.ToArray(),Data.Object(new { raw,authored,exclusions=excluded }));
    }

    public static void Structural(Context ctx,int n)
    {
        Contracts.Validate(ctx,n);
        foreach (var item in Static(ctx,n,false).Findings)
            if (item.Level == "failure" && item.Key != "F3") throw Failure.Refuse($"{item.Key} {item.Message}",$"gia lint {n}");
    }
}
