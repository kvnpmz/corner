using System.Text;
using System.Text.RegularExpressions;

namespace Gia;

/// Read the search words on a card and resolve each pointer against this film's own declarations.
public static partial class Worth
{
    public const string Label = "Worth copying";
    public const string Example = "wanted poster, flyer (paper.lua wanted); shooting range, grass (grounds.lua outdoors)";
    static readonly HashSet<string> Wiring = "base design details draw fit levels main pose prepare process prop reflection solve stage textures upload".Split().ToHashSet();

    [GeneratedRegex(@"^(.+?)\s*\(\s*([\w./-]+\.\w+)\s+([\w-]+)\s*\)$")]
    private static partial Regex Entry();

    [GeneratedRegex(@"\b(?:void|bool|int|float|[iu]?vec[234]|mat[234])\s+(\w+)\s*\(|#define\s+(\w+)")]
    private static partial Regex Shader();

    [GeneratedRegex(@"\bfunction\s+(?:[a-zA-Z_]\w*\s*[.:]\s*)*([a-zA-Z_]\w*)\s*\(|\b([a-zA-Z_]\w*)\s*=(?!=)")]
    private static partial Regex Declared();

    [GeneratedRegex(@"^(?:local\s+)?(?:function\s+(?:[a-zA-Z_]\w*[.:])*([a-zA-Z_]\w*)\s*\(|(?:[a-zA-Z_]\w*\.)*([a-zA-Z_]\w*)\s*=(?!=)\s*(?:function\b|\{))")]
    private static partial Regex Definition();

    public static (string Words,string? File,string? Name)[] Things(string line) =>
        line.Split(';',StringSplitOptions.RemoveEmptyEntries|StringSplitOptions.TrimEntries).Select(text =>
        {
            var match = Entry().Match(text);
            return match.Success ? (match.Groups[1].Value,match.Groups[2].Value,match.Groups[3].Value) : (text,null,null);
        }).ToArray();

    public static string[] Unclear(string line)
    {
        var found = Things(line);
        List<string> wrong = [];
        if (found.Length is < 2 or > 5) wrong.Add($"{Label} has {found.Length}, list 2 to 5 things with semicolons between them");
        foreach (var (words,file,_) in found)
        {
            if (file == null)
            {
                wrong.Add($"{Label} needs a place in brackets after \"{words}\", its file and its name in the code");
                continue;
            }
            var groups = words.Split(',').Select(text => Catalog.Words(text).Where(w => !Catalog.Idle.Contains(w)).Select(Catalog.Stem).ToHashSet()).ToArray();
            if (groups[0].Count == 0 || !groups.Skip(1).Any(g => g.Except(groups[0]).Any()))
                wrong.Add($"{Label} needs a second word for \"{words}\", one that somebody might search for instead");
        }
        return wrong.ToArray();
    }

    static string Source(string path) => LuaSyntax.Parse(path).Clean;

    static string Name(Match match) => match.Groups[1].Success ? match.Groups[1].Value : match.Groups[2].Value;

    public static HashSet<string> Names(Context ctx,string file)
    {
        string path = Files.Inside(ctx.Film,file);
        if (file.EndsWith(".glsl",StringComparison.Ordinal))
            return Shader().Matches(File.ReadAllText(path)).Select(Name).ToHashSet();
        if (file != "scene.lua") return Declared().Matches(Source(path)).Select(Name).ToHashSet();
        using var film = new FilmLua(ctx.Film,ctx.House);
        var scene = film.Read("scene").Obj();
        var names = new[] {"cameras","marks","moments","props","surfaces"}.SelectMany(key => scene.O(key).Keys()).ToHashSet();
        names.UnionWith(scene.A("shots").Select(row => row.Obj().S("id")));
        names.UnionWith(scene.A("actions").Select(row => row.Arr()[0].Str()));
        return names;
    }

    static bool Own(string file) =>
        Path.GetFileName(file) == file && Path.GetExtension(file) is ".lua" or ".glsl";

    public static string[] Missing(Context ctx,int n,string line)
    {
        List<string> wrong = [];
        foreach (var (_,file,name) in Things(line))
        {
            if (file == null) continue;
            try
            {
                string path = Files.Inside(ctx.Film,file);
                if (!Own(file) || !File.Exists(path)) wrong.Add($"{Label} points at {file}, which is not one of the files this film wrote");
                else if (!Names(ctx,file).Contains(name!)) wrong.Add($"{Label} points at \"{name}\", and {file} has nothing by that name");
            }
            catch (Exception error) when (error is Failure or IOException or InvalidDataException or UnauthorizedAccessException or InvalidOperationException or ArgumentException)
            {
                wrong.Add($"{Label} points at {file}, which cannot be read, {error.Message}");
            }
        }
        return wrong.ToArray();
    }

    static IEnumerable<string> Modules(string folder) => Directory.EnumerateFiles(folder,"*.lua").Order(StringComparer.Ordinal)
        .Select(path => Files.Inside(folder,path));

    static string Window(string[] lines,int i) => string.Join('\n',lines,i,5);

    /// Suggest substantial named pieces after removing runs of five lines shared with an older film.
    public static string[] Biggest(Context ctx,int n,int most = 6)
    {
        try
        {
            HashSet<string> earlier = [];
            for (int k=19; k<n; k++)
            {
                string folder = ctx.PathTo("films",k.ToString());
                if (!Directory.Exists(folder)) continue;
                foreach (string file in Modules(folder))
                {
                    var rows = File.ReadLines(file).Select(l => l.Trim()).Where(l => l.Length > 0 && !l.StartsWith("--",StringComparison.Ordinal)).ToArray();
                    for (int i=0; i+5<=rows.Length; i++) earlier.Add(Window(rows,i));
                }
            }
            List<(string Place,int Fresh)> found = [];
            foreach (string path in Modules(ctx.Film))
            {
                string file = Path.GetFileName(path);
                if (file is "checks.lua" or "scene.lua" or "voices.lua") continue;
                var clean = Source(path).Split('\n');
                var lines = File.ReadAllLines(path);
                var kept = Enumerable.Range(0,lines.Length).Where(i => lines[i].Trim().Length > 0 && !lines[i].TrimStart().StartsWith("--",StringComparison.Ordinal)).ToArray();
                var rows = kept.Select(i => lines[i].Trim()).ToArray();
                HashSet<int> duplicate = [];
                for (int i=0; i+5<=rows.Length; i++) if (earlier.Contains(Window(rows,i))) duplicate.UnionWith(kept[i..(i+5)]);
                var blocks = clean.Select((s,i) => (At:i,Match:Definition().Match(s))).Where(p => p.Match.Success).ToArray();
                for (int i=0; i<blocks.Length; i++)
                {
                    string name = Name(blocks[i].Match);
                    if (Wiring.Contains(name) || name == name.ToUpperInvariant()) continue;
                    int end = i+1 < blocks.Length ? blocks[i+1].At : lines.Length;
                    int fresh = kept.Count(j => j>=blocks[i].At && j<end && !duplicate.Contains(j));
                    if (fresh>7) found.Add(($"{file} {name}",fresh));
                }
            }
            return found.OrderByDescending(p => p.Fresh).Take(most).Select(p => p.Place).ToArray();
        }
        catch (Exception e) when (e is IOException or InvalidDataException or Failure or UnauthorizedAccessException) { return []; }
    }

    public static string Advice(Context ctx,int n)
    {
        var made = Biggest(ctx,n);
        return $"Write it like this: {Example}"+(made.Length == 0 ? "" : ". The biggest new pieces here are "+string.Join(", ",made));
    }
}
