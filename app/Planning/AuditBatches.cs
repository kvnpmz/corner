using System.Text.RegularExpressions;

namespace Gia;

public static class AuditBatches
{
    /// Parse either a single number or both inclusive ends of a short series.
    public static int[]? Parse(string? text,string name="--episodes")
    {
        if (string.IsNullOrEmpty(text)) return null;
        var match = Regex.Match(text.Trim(),@"^(\d+)(?:\s*-\s*(\d+))?$");
        if (!match.Success || !int.TryParse(match.Groups[1].Value,out int a) ||
            !int.TryParse(match.Groups[match.Groups[2].Success ? 2 : 1].Value,out int b))
            throw Failure.Usage($"{name} must look like 5-10 or 11");
        if (b < a) throw Failure.Usage($"{name} range is reversed");
        if (b-a > 50) throw Failure.Usage($"{name} range is too wide");
        return Enumerable.Range(a,b-a+1).ToArray();
    }

    public static string Named(IReadOnlyList<int> parts) =>
        parts.Count == 1 ? $"Part {parts[0]}" : $"Parts {parts[0]} to {parts[^1]}";

    public static string Span(IReadOnlyList<int> parts) =>
        parts[0] == parts[^1] ? $"{parts[0]}" : $"{parts[0]}-{parts[^1]}";

    /// Read the saved audits in newest batch order, including the historical reports on request.
    public static (int First,int Last,string Path)[] Reports(Context ctx,bool historical = false)
    {
        var folders = new List<string> { ctx.PathTo("benchmarks") };
        string corner = ctx.Settings.Text("paths.corner");
        if (historical && corner.Length > 0) folders.Add(Path.Combine(corner,"benchmarks"));
        var rows = new List<(int First,int Last,string Path)>();
        foreach (var folder in folders.Where(Directory.Exists))
            foreach (var path in Directory.EnumerateFiles(folder,"AUDIT-*.md").Where(Files.Regular))
            {
                var match = Regex.Match(Path.GetFileName(path),@"^AUDIT-(\d+)(?:-(\d+))?\.md$");
                if (!match.Success || !int.TryParse(match.Groups[1].Value,out int a) ||
                    !int.TryParse(match.Groups[match.Groups[2].Success ? 2 : 1].Value,out int b)) continue;
                if (folder != folders[0] && b > 56) continue;
                rows.Add((a,b,path));
            }
        return rows.DistinctBy(r => (r.First,r.Last)).OrderByDescending(r => r.First).ThenByDescending(r => r.Last).ToArray();
    }

    /// A finished historical report stays read-only unless this project has its own report or master.
    public static string Report(Context ctx,int[] parts)
    {
        string file=$"AUDIT-{Span(parts)}.md";
        string local=ctx.PathTo("benchmarks",file);
        string earlier=ctx.Settings.Text("paths.corner");
        if (Path.Exists(local) || earlier.Length==0 || parts.Any(n=>n<1 || n>56 ||
            Contracts.Master(ctx,n)==ctx.PathTo("masters",$"part{n}.mp4"))) return local;
        string historical=Files.Inside(earlier,"benchmarks",file);
        return Unwritten(historical)==0 ? historical : local;
    }

    public static int? Unwritten(string path) =>
        Files.Regular(path) ? Regex.Count(File.ReadAllText(path),@"\bWRITE\b") : null;
}
