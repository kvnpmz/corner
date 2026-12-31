using System.Reflection;
using System.Text.Json.Nodes;

namespace Gia;

public static partial class Inputs
{
    /// Reports, optional fresh observations and the settings of a batch never change a performance or certify its checks.
    public static bool Telling(string name) => name.StartsWith("app/Review/Viewing",StringComparison.Ordinal) ||
        name.StartsWith("app/Workshop/",StringComparison.Ordinal) || name=="app/Commands/Workshop.cs" ||
        name.StartsWith("app/Index/",StringComparison.Ordinal) || name=="app/Commands/IndexCommand.cs" ||
        name.StartsWith("app/Batch/",StringComparison.Ordinal) || name=="app/Commands/BatchCommand.cs" ||
        name is "house/batch-settings.lua" or "house/batch-questions.lua" or "house/batch-vocabulary.lua" ||
        name.StartsWith("app/Numbers/",StringComparison.Ordinal) || name=="app/Commands/NumbersCommand.cs" ||
        name is "scripts/publish-numbers.sh" or "scripts/calendar.js" or "scripts/instagram.js" or "scripts/panels.js" or "scripts/tiktok.js" ||
        name.StartsWith("app/Audit/",StringComparison.Ordinal) || name.StartsWith("app/Inspection/",StringComparison.Ordinal) ||
        name.StartsWith("app/Catalog/",StringComparison.Ordinal) && !name.EndsWith("RepairAdvice.cs") && !name.EndsWith("Repairs.cs") ||
        name is "app/Commands/LibraryCommand.cs" or "app/Commands/StorageCommand.cs" or "app/Commands/Cleanup.cs" or "app/Commands/Changes.cs" ||
        name is "app/Commands/Metrics.cs" or "app/Commands/Inspect.cs" or "app/Commands/Status.cs" or "app/Commands/Stop.cs" or
            "app/Commands/Doctor.cs" or "app/Commands/Help.cs" or "app/Commands/LookCommand.cs" or "app/Jobs/Progress.cs" or
            "app/Planning/Catalog.cs" or "guides/viewer.md";

    public static bool Tool(string name) => !Telling(name) && (name.StartsWith("app/",StringComparison.Ordinal) ||
        name.StartsWith("compiled/",StringComparison.Ordinal) || name.StartsWith("scripts/",StringComparison.Ordinal));

    public static JsonObject Tooling(Context ctx)
    {
        var result=new JsonObject();
        foreach (var (name,path) in RenderCut.Engine(ctx))
            if (Tool(name)) result[name]=Files.Sha(path);
        return result;
    }

    internal static (string Name,string Path) EngineBuild()
    {
        var assembly=typeof(Inputs).Assembly;
        using var stamp=assembly.GetManifestResourceStream("Gia.Engine.inputs");
        if (stamp==null) return ("compiled/Gia.dll",assembly.Location);
        string file=Files.Inside(Path.GetDirectoryName(assembly.Location)!,"engine.inputs");
        if (!Files.Singular(file) || Files.Sha(file)!=Convert.ToHexStringLower(System.Security.Cryptography.SHA256.HashData(stamp)))
            throw Failure.Missing("The compiled engine manifest changed. Run gia bootstrap.");
        return ("compiled/engine.inputs",file);
    }

    /// Refuse a source tree that no longer describes the program loaded for production.
    public static void Built(Context ctx)
    {
        var (_,file)=EngineBuild();
        if (Path.GetFileName(file)!="engine.inputs") return;
        var live=new Dictionary<string,string>(StringComparer.Ordinal);
        foreach (var path in RenderCut.Tree(Files.Inside(ctx.Home,"app")))
        {
            string name=Path.GetRelativePath(ctx.Home,path);
            if (name.EndsWith(".cs",StringComparison.Ordinal) && !Telling(name)) live[name]=path;
        }
        foreach (string line in File.ReadLines(file))
        {
            int last=line.LastIndexOf(' ');
            if (last<=0) throw Failure.Missing("Invalid engine manifest. Run gia bootstrap.");
            string name="app/"+line[..last].Replace('\\','/');
            if (Telling(name)) continue;
            if (!live.Remove(name,out string? path) || !string.Equals(Files.Sha(path),line[(last+1)..],StringComparison.OrdinalIgnoreCase))
                throw Failure.Refuse($"The running engine differs from {name}. Run gia bootstrap.");
        }
        if (live.Count!=0) throw Failure.Refuse($"Rebuild with gia bootstrap to include {live.Keys.First()}");
    }
}
