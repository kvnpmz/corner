using System.Text.RegularExpressions;

namespace Gia;

public static partial class Catalog
{
    static readonly HashSet<string> Omit=new(StringComparer.Ordinal)
    {
        "bin","obj","out","build","tmp","media","__pycache__","audio","versions","work","checks",
        "sessions","credentials","secrets","sign-ins","signins","accounts","profiles","analytics"
    };

    internal static bool Source(string file) => Path.GetExtension(file) is ".cs" or ".lua" or ".py" or ".zig" &&
        file.Split('/').All(part=>!part.StartsWith('.') && !Omit.Contains(part)) &&
        !Regex.IsMatch(Path.GetFileNameWithoutExtension(file),@"(?i)^(?:auth|sign[-_]?in|credentials?|secrets?|cookies?|tokens?)$");

    internal static IEnumerable<string> Under(string root,string path,bool deep=true)
    {
        string where=Files.Inside(root,path);
        if (!Directory.Exists(where)) yield break;
        foreach(var file in Directory.EnumerateFiles(where).Order(StringComparer.Ordinal))
        {
            string rel=Path.GetRelativePath(root,file);
            if (Source(rel) && Files.Singular(file)) yield return rel;
        }
        if (!deep) yield break;
        foreach(var folder in Directory.EnumerateDirectories(where).Order(StringComparer.Ordinal))
        {
            string name=Path.GetFileName(folder);
            if(name.StartsWith('.') || Omit.Contains(name) || new DirectoryInfo(folder).LinkTarget!=null) continue;
            foreach(string child in Under(root,folder)) yield return child;
        }
    }

    internal static IEnumerable<string> Shared(string root,bool tests=false)
    {
        foreach(var file in Under(root,"",false)) yield return file;
        foreach(var path in new[] { "app","house","native","engine" })
        foreach(var file in Under(root,path)) yield return file;
        if(tests)
            foreach(var file in Under(root,"tests")) yield return file;
    }

    internal static IEnumerable<(string Path,string Rel)> Modules(Context ctx)
    {
        var seen=new HashSet<string>(StringComparer.Ordinal);
        foreach(var root in new[] { ctx.Root,ctx.Home }.Distinct())
        foreach(var rel in Shared(root))
            if(seen.Add(rel)) yield return (Path.Combine(root,rel),rel);
    }

    internal static string? FilmSlot(string file)
    {
        var match=Regex.Match(file,@"^(films/[1-9]\d*|episodes/part[1-9]\d*)/");
        return match.Success ? match.Groups[1].Value : null;
    }

    internal static IEnumerable<string> Slots(string root)
    {
        foreach(var prefix in new[] { "films","episodes" })
        {
            string folder=Files.Inside(root,prefix);
            if(!Directory.Exists(folder)) continue;
            foreach(var path in Directory.EnumerateDirectories(folder).Order(StringComparer.Ordinal))
            {
                string rel=Path.GetRelativePath(root,path);
                if(FilmSlot(rel+"/")!=null && new DirectoryInfo(path).LinkTarget==null) yield return rel;
            }
        }
    }

    static IEnumerable<(string Where,string Text)> EarlierSources(Context ctx)
    {
        var local=Contracts.Delivered(ctx).ToHashSet();
        string archive=ctx.Settings.Text("paths.archive");
        foreach(int n in local.Concat(Enumerable.Range(15,42)).Distinct().OrderDescending())
        {
            if(local.Contains(n))
            {
                string folder=Contracts.Slot(ctx,n);
                foreach(string file in Under(ctx.Root,folder,false).Where(file=>file.EndsWith(".lua",StringComparison.Ordinal)))
                    yield return (file,Contracts.Text(ctx.PathTo(file)));
            }
            if(n>56 || archive=="" || !Directory.Exists(archive)) continue;
            foreach(var prefix in new[] { $"part{n}",$"part{n}/part{n}",$"part{n}/characters" })
            foreach(var file in Under(archive,prefix,false))
                if(file.EndsWith(".py",StringComparison.Ordinal))
                    yield return ("../archive/corner/"+file,File.ReadAllText(Path.Combine(archive,file)));
        }
    }

    static readonly Regex HistoricalPiece=new(
        """"^(?:def|class) (\w+)[^\n]*(?:\n +"""(.*?)""")?"""",RegexOptions.Multiline|RegexOptions.Singleline|RegexOptions.Compiled);

    /// Prefer the most recent use of a matching name over a mention in its description.
    static IEnumerable<string> Earlier(Context ctx,string[] wanted)
    {
        var found=new Dictionary<string,(int Count,int Points,int Order,string Line)>();
        foreach(var (where,text) in EarlierSources(ctx))
        {
            if(!wanted.Any(w=>text.Contains(Stem(w)[..^1],StringComparison.OrdinalIgnoreCase))) continue;
            bool py=where.EndsWith(".py",StringComparison.Ordinal);
            string about=py ? Regex.Match(text,"^\"\"\"(.*?)\"\"\"",RegexOptions.Singleline).Groups[1].Value :
                Regex.Match(text,@"^--- ([^\n]+)").Groups[1].Value;
            void Add(string title,string doc,int start)
            {
                if(found.ContainsKey(title)) return;
                doc=Symbols.One(doc.Trim().Split("\n\n").First());
                var name=Words(title);
                var body=Words(doc);
                var marks=wanted.Select(word=>Said(word,name) ? 2 : Said(word,body) ? 1 : 0).ToArray();
                if(marks.Sum()==0) return;
                string head=start<0 ? where : $"{where}:{text.AsSpan(0,start).Count('\n')+1} {title}";
                found[title]=(marks.Count(x=>x>0),marks.Sum(),found.Count,Told(head,doc));
            }
            Add(Path.GetFileNameWithoutExtension(where),about,-1);
            if(py)
                foreach(Match entry in HistoricalPiece.Matches(text))
                    Add(entry.Groups[1].Value,entry.Groups[2].Value,entry.Index);
            else
                foreach(Match entry in Regex.Matches(text,@"(?m)(?:^--- ([^\n]*)\n)?^(?:local )?function ([\w.:]+)"))
                    Add(entry.Groups[2].Value,entry.Groups[1].Value,entry.Groups[2].Index);
        }
        return found.Values.OrderByDescending(row=>row.Count).ThenByDescending(row=>row.Points)
            .ThenBy(row=>row.Order).Take(5).Select(row=>row.Line);
    }

    static IEnumerable<string> Callers(Context ctx,string module,string key)
    {
        var alias=Regex.Escape(module.Split('.').Last());
        var import=new Regex(@"(?m)^\s*(?:from|import|.*?require\b).*\b"+alias+@"\b",RegexOptions.IgnoreCase);
        var call=new Regex(@"(?<![\w.])(?:\w+\.)*"+Regex.Escape(key.Split('.').Last())+@"\(",RegexOptions.IgnoreCase);
        int seen=0;
        foreach(var (where,text) in EarlierSources(ctx))
        {
            if(!import.IsMatch(text)) continue;
            foreach(var (index,line) in Symbols.Rows(text).Index())
                if(call.IsMatch(line) && !line.TrimStart().StartsWith("def ",StringComparison.Ordinal))
                {
                    yield return Short($"Used in {where}:{index+1} {line.Trim()}");
                    if(++seen==3) yield break;
                    break;
                }
        }
    }
}
