using System.Text.RegularExpressions;

namespace Gia;

/// Render a stable overview of the shared engine or that engine plus a single selected film.
public static class RepoMap
{
    public const int Budget=4000;
    static readonly Regex Tokens=new(@"[A-Za-z]+|\d+|\S",RegexOptions.Compiled);

    public static int Estimate(string text)
    {
        int count=text.Count(c=>c=='\n');
        foreach(var piece in Tokens.EnumerateMatches(text))
        {
            char c=text[piece.Index];
            int per=char.IsLetter(c) ? 6 : char.IsDigit(c) ? 3 : 1;
            count+=(piece.Length+per-1)/per;
        }
        return count;
    }

    static bool Engine(string file) => !file.StartsWith("app/",StringComparison.Ordinal) ||
        file.Split('/')[1] is "Lua" or "Checks" or "Ensemble" or "Maths" or "Model" or "Picture" or "Scene" or "Sound";

    static string[] Links(IEnumerable<Symbols> modules)
    {
        var hooks=new Dictionary<string,SortedSet<string>>(StringComparer.Ordinal);
        var messages=new SortedSet<string>(StringComparer.Ordinal);
        foreach(var file in modules)
        {
            if(file.Language==".lua")
            {
                var names=file.Imports.Select(link=>link.Module).Distinct().Order(StringComparer.Ordinal).ToArray();
                if(names.Length>0) messages.Add(file.FileName+" requires "+string.Join(", ",names)+".");
            }
            if(file.Language==".py")
                foreach(var imported in file.Imports.Where(link=>link.Member=="*"))
                    messages.Add("Star import from "+imported.Module+" into "+file.FileName+".");
            if(file.Language!=".cs") continue;
            foreach(string line in file.Lines)
            foreach(Match hook in Regex.Matches(line,"""\b(?:Has|Call|CallTuple|CallPose|Read|ReadIf|Optional)\("(scene|voices|set|sound|checks)",\s*"(\w+)"""))
            {
                string key=hook.Groups[1].Value;
                if(!hooks.TryGetValue(key,out var seen)) hooks[key]=seen=new(StringComparer.Ordinal);
                seen.Add(hook.Groups[2].Value);
            }
        }
        var text=hooks.OrderBy(p=>p.Key,StringComparer.Ordinal).Select(p=>p.Key+".lua "+string.Join(' ',p.Value));
        return [
            "The engine loads scene, voices, set, sound and checks in each film's Lua state.",
            "Optional film hooks include "+string.Join(" • ",text.DefaultIfEmpty("base, camera, pose and details"))+".",
            ..messages,"For a definition use gia inspect FILE --symbol NAME. For uses add --callers NAME instead."
        ];
    }

    static string Name(Symbols file,Definition item,bool brief)
    {
        string text=brief ? item.Name : item.Signature;
        string stem=Path.GetFileNameWithoutExtension(file.FileName);
        string prefix=stem+".";
        if(text.StartsWith(prefix,StringComparison.Ordinal)) text=text[prefix.Length..];
        if(file.Language==".lua" && text.Split('.')[0] is "d" or "api" or "audio") text=text[(text.IndexOf('.')+1)..];
        return text;
    }

    public static (string Text,int Tokens,string? Slot) Build(Context ctx,int? n=null,int budget=Budget)
    {
        string? slot=null;
        var listed=Catalog.Shared(ctx.Home).Where(Engine).Select(path=>Symbols.Read(Path.Combine(ctx.Home,path),path)).ToList();
        var links=Links(listed);
        if(n!=null)
        {
            string folder=Contracts.Slot(ctx,n.Value);
            if(!Directory.Exists(folder)) throw Failure.Usage($"No film in films/{n}");
            slot=$"films/{n}/";
            var own=Catalog.Under(ctx.Root,folder,false).ToArray();
            if(own.Length==0 && !Contracts.Installed(ctx,n.Value)) throw Failure.Usage($"No film sources or installation in {slot}");
            listed.AddRange(own.Select(path=>Symbols.Read(ctx.PathTo(path),path)));
        }
        var items=listed.Select(file=>(File:file,Items:file.Items.Where(item=>!item.Nested &&
            (item.Visible || file.FileName.StartsWith("films/",StringComparison.Ordinal)) &&
            !(item.Type && item.Name==Path.GetFileNameWithoutExtension(file.FileName))).ToArray())).ToArray();
        foreach(int mode in new[] { 0,1,2,3,4,5,6 })
        {
            var lines=new List<string>
            {
                slot==null ? "Shared GIA engine. Add one film with gia inspect --map N." :
                    $"Shared GIA engine and {slot} with source line numbers. See gia inspect --map {n}.",
                $"{listed.Count} files and {items.Sum(group=>group.Items.Length)} entries."
            };
            if(mode>=1) lines.Add("Use gia inspect FILE --outline for parameter lists.");
            if(mode==2 && slot!=null) lines.Add("Only file names are listed for "+slot);
            if(mode>=3 && mode<6) lines.Add("Folders group file stems. Use gia inspect for qualified names.");
            if(mode>=4 && mode<6) lines.Add("Only callable names are listed for the shared engine.");
            if(mode==5) lines.Add("Only documented C# files have their callable names listed.");
            if(mode==6) lines.Add("Only filenames fit the budget.");
            lines.Add("");
            string? folder=null;
            foreach(var (file,defs) in items)
            {
                bool film=slot!=null && file.FileName.StartsWith(slot,StringComparison.Ordinal);
                var entries=defs.Where(item=>mode<4 || film || !item.Type && item.Signature.Contains('('))
                    .Select(item=>(slot==null || !film && mode>3 ? "" : item.Line+" ")+(mode>=3 ? item.Leaf : Name(file,item,mode>=1)))
                    .Distinct().ToArray();
                string where=file.FileName;
                if(mode>=3 && mode<6 && !film)
                {
                    string? prefix=Path.GetDirectoryName(where);
                    if(folder!=prefix && prefix!="") lines.Add(prefix+"/");
                    folder=prefix;
                    where="  "+Path.GetFileNameWithoutExtension(where);
                }
                if(mode==6 || mode==5 && !film && entries.Length>0 && file.Language==".cs" && !defs.Any(item=>item.Doc.Length>0) || mode==2 && film || entries.Length==0) lines.Add(where);
                else lines.Add(where+(mode>=3 && !film ? " " : ": ")+string.Join(mode==0 ? "; " : " ",entries));
            }
            lines.Add("");
            lines.AddRange(links);
            string text=string.Join('\n',lines)+"\n";
            int tokens=Estimate(text);
            if(tokens<=budget) return (text,tokens,slot);
        }
        throw new Failure($"Repository map exceeds {budget} tokens, narrow its scope");
    }
}

public static partial class Catalog
{
    /// Lint the live shared map independently from any selected film's authored code.
    public static string[] Validate(Context ctx)
    {
        try
        {
            var map=RepoMap.Build(ctx);
            if(map.Text.Split('\n')[1].StartsWith("0 files ",StringComparison.Ordinal)) return ["No shared engine files to map"];
            return [];
        }
        catch(Exception ex) when(ex is Failure or IOException or UnauthorizedAccessException or InvalidDataException)
        { return [ex.Message]; }
    }
}
