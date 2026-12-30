namespace Gia;

public static partial class Contracts
{
    private static int? Number(string? value) =>
        int.TryParse(value,out int n) && n > 0 && n.ToString() == value ? n : null;

    /// Local releases in ascending order.
    public static int[] Delivered(Context ctx, bool historical = false)
    {
        static IEnumerable<int> Numbers(string path) =>
            !Directory.Exists(path) ? [] : Directory.EnumerateFiles(path,"part*.mp4")
                .Where(Files.Regular).Select(p => Number(Path.GetFileNameWithoutExtension(p)[4..])).OfType<int>();
        var releases = Numbers(ctx.PathTo("masters"));
        var root = ctx.Settings.Text("paths.corner");
        if (historical && root.Length > 0)
            releases = releases.Concat(Numbers(Path.Combine(root,"films")).Where(n => n <= 56));
        return releases.Distinct().Order().ToArray();
    }

    /// Slots still open for planning, production or release.
    public static int[] Live(Context ctx)
    {
        string folder = ctx.PathTo("films");
        return !Directory.Exists(folder) ? [] :
            Directory.EnumerateDirectories(folder).Select(p => Number(Path.GetFileName(p))).OfType<int>()
                .Where(n => State(ctx,n).Word is "planned" or "production" or "interrupted" or "releasing").Order().ToArray();
    }

    /// Identify a number independently of any other film or original archive entry.
    public static (string Word,string Why,string Hint) State(Context ctx, int n)
    {
        string folder = Slot(ctx,n), look = $"gia status {n}";
        string release = $"gia release {n} --status";
        bool master = Path.Exists(ctx.PathTo("masters",$"part{n}.mp4"));
        bool finished = Path.Exists(PathFor(ctx,n,"out","release","finished.json"));
        if (finished) return ("released",$"Part {n} is already released",look);
        if (Path.Exists(PathFor(ctx,n,"out","checks","release","state.json")))
            return ("releasing",$"Part {n} has an unfinished release",release);
        if (master) return ("released",$"Part {n} is already released",look);
        foreach (var name in new[] { "md","checks.json" })
            if (Path.Exists(ctx.PathTo("masters",$"part{n}.{name}")))
                return ("taken",$"Part {n} is already taken by masters/part{n}.{name}",look);
        if (Path.Exists(ctx.PathTo("archive","corner",$"part{n}")))
            return ("taken",$"Part {n} is already taken by archive/corner/part{n}",look);
        var retired = ctx.PathTo("next","EPISODE.md");
        if (File.Exists(retired) && Files.Singular(retired) && Heading(retired) == n)
            return ("taken",$"Part {n} is already taken by next/EPISODE.md, the retired layout",look);
        if (Path.Exists(folder) && !Directory.Exists(folder))
            return ("taken",$"Part {n} cannot be installed at {folder}",look);
        string[] names = !Directory.Exists(folder) ? [] :
            Directory.EnumerateFileSystemEntries(folder).Select(p => Path.GetFileName(p)!).Order(StringComparer.Ordinal).ToArray();
        if (names.Length == 0) return ("free",$"Part {n} is free",$"gia prompt plan {n}");
        foreach (var name in names) _ = PathFor(ctx,n,name);
        if (Path.Exists(Pending(ctx,n)))
            return ("interrupted",$"Part {n} has an interrupted installation, the same command finishes it",$"gia fork {n}");
        if (names.Contains("script.md")) Insist(Files.Singular(PathFor(ctx,n,"script.md")),"Use a regular script file");
        if (names.Contains("brief.md")) Insist(Files.Singular(PathFor(ctx,n,"brief.md")),"Use a regular brief file");
        if (names is ["script.md"]) return ("free",$"Part {n} has a chosen script and no brief",$"gia prompt plan {n}");
        if (names is ["brief.md"] or ["brief.md","script.md"]) return ("planned",$"Part {n} has a saved brief and no production",$"gia prompt produce {n}");
        if (names.Contains("card.md") || Path.Exists(Contract(ctx,n)) || Path.Exists(Installation(ctx,n)))
            return ("production",$"Part {n} is already in production",look+" --resume");
        return ("taken",$"Part {n} is already taken, gia did not create {string.Join(", ",names.Take(4))} in {folder}",look);
    }
}
