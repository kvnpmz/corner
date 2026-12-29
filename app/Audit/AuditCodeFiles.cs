using System.Text.RegularExpressions;

namespace Gia;

public sealed partial class AuditCode
{
    sealed record Span(string Name,int First,int Last,string Why);
    sealed record Analysis(Span[] Spans,Function[] Functions);
    sealed class Script(string path,string name,string text)
    {
        public readonly string Name=name;
        public readonly string Stem=Path.GetFileNameWithoutExtension(name);
        public readonly string Ext=Path.GetExtension(name);
        public readonly string[] Rows=Symbols.Rows(text);
        public readonly Lazy<Analysis> Parts = new(() => Parse(path,name,text));
        public bool Scripted => Name is "voices.lua" or "scene.lua";
        public (int Line,string Text)[] Counted()
        {
            var lines=new List<(int,string)>();
            for(int j=0;j<Rows.Length;j++)
            {
                string s=Rows[j].Trim();
                if(s.Length==0 || (Ext==".lua" ? s.StartsWith("--",StringComparison.Ordinal) :
                    s.StartsWith('#') || s.StartsWith("//",StringComparison.Ordinal))) continue;
                if(Scripted && !Parts.Value.Spans.Any(b=>b.First<=j+1 && j+1<=b.Last)) continue;
                lines.Add((j+1,s));
            }
            return lines.ToArray();
        }
    }

    readonly Dictionary<(string Folder,int Part),Script[]> scripts=[];
    readonly Dictionary<(string Folder,int Part),HashSet<string>> runs=[];
    readonly Dictionary<string,string> templates=[];
    HashSet<string>? shared;

    static IEnumerable<string> Sources(string folder,string pattern) =>
        Directory.Exists(folder) ? Directory.EnumerateFiles(folder,pattern).Where(Files.Regular) : [];

    IEnumerable<string> Modules()
    {
        string corner=ctx.Settings.Text("paths.corner");
        if(corner.Length==0) yield break;
        foreach(string branch in new[]{"engine","kit"})
        foreach(string path in Sources(Files.Inside(corner,branch),"*.py")) yield return path;
    }

    bool Starter(string name,string text,int n)
    {
        if(Path.GetFileName(name)!=name || !name.EndsWith(".py",StringComparison.Ordinal)) return false;
        if(!templates.TryGetValue(name,out string? original))
        {
            string corner=ctx.Settings.Text("paths.corner");
            if(corner.Length==0 || Path.GetDirectoryName(Path.GetFullPath(corner)) is not {} parent) return false;
            string path=Files.Inside(parent,"tools","corner","templates","directed-v1",name);
            if(!Files.Regular(path)) return false;
            templates[name]=original=File.ReadAllText(path);
        }
        return text==original.Replace("@N@",n.ToString(),StringComparison.Ordinal);
    }

    Script[] Own(string folder,int n)
    {
        if(scripts.TryGetValue((folder,n),out var known)) return known;
        var result=new List<Script>();
        bool local=Sources(folder,"*.lua").Any();
        var paths=Sources(folder,local?"*.lua":"*.py").Concat(Sources(folder,"*.glsl"))
            .Concat(local ? [] : Sources(Files.Inside(folder,"characters"),"*.py"));
        foreach(string path in paths.Order(StringComparer.Ordinal))
        {
            string file=Path.GetRelativePath(folder,path);
            string text=File.ReadAllText(path);
            if(!local && Starter(file,text,n)) continue;
            var item=new Script(path,file,text);
            if(item.Scripted && item.Parts.Value.Spans.Length==0) continue;
            result.Add(item);
        }
        return scripts[(folder,n)]=result.ToArray();
    }

    static string Sequence((int Line,string Text)[] lines,int i) =>
        string.Concat(lines[i].Text,"\n",lines[i+1].Text,"\n",lines[i+2].Text,"\n",lines[i+3].Text,"\n",lines[i+4].Text);

    HashSet<string> Runs(string folder,int n)
    {
        if(runs.TryGetValue((folder,n),out var cached)) return cached;
        var all=new HashSet<string>(StringComparer.Ordinal);
        foreach(var item in Own(folder,n))
        {
            var lines=item.Counted();
            for(int i=0;i+4<lines.Length;i++) all.Add(Sequence(lines,i));
        }
        return runs[(folder,n)]=all;
    }

    static IEnumerable<(int Number,string Path)> Folders(string root,string prefix)
    {
        if(string.IsNullOrEmpty(root) || !Directory.Exists(root)) yield break;
        foreach(string path in Directory.EnumerateDirectories(root,prefix+"*"))
        {
            string suffix=Path.GetFileName(path)[prefix.Length..];
            if(int.TryParse(suffix,out int n) && n>0 && n.ToString()==suffix && new DirectoryInfo(path).LinkTarget==null)
                yield return (n,path);
        }
    }

    static string Kind(Script item) => item.Ext==".glsl" ? "shader" : item.Name.Contains('/') ? "characters" :
        item.Stem switch
        {
            "blocking" => "blocking", "staging" or "set" => "staging", "mix" or "sound" => "sound",
            "craft" or "checks" => "craft", _ => Tests.IsMatch(item.Stem) ? "checks" : "other"
        };

    /// Credit each repeated run of five counted lines to the latest earlier film that contains it.
    public Report Code(string folder,int n,string? archive=null)
    {
        bool local=Sources(folder,"*.lua").Any();
        string parent=Path.GetDirectoryName(folder)!;
        var earlier=Folders(archive ?? (local ? ctx.Settings.Text("paths.archive") : parent),"part");
        if(local) earlier=earlier.Concat(Folders(parent,""));
        var old=earlier.Where(p=>p.Number>=19 && p.Number<n).OrderByDescending(p=>p.Number)
            .Select(p => (Source:"part"+p.Number,Lines:Runs(p.Path,p.Number))).ToArray();
        shared ??= Modules().Select(p=>Path.GetFileNameWithoutExtension(p)).ToHashSet();
        var report=new Report();
        foreach(var item in Own(folder,n))
        {
            var lines=item.Counted();
            var taken=new Dictionary<int,string>();
            for(int i=0;i+4<lines.Length;i++)
            {
                string seq=Sequence(lines,i);
                if(old.FirstOrDefault(set=>set.Lines.Contains(seq)).Source is not {} name) continue;
                for(int j=i;j<i+5;j++) taken.TryAdd(lines[j].Line,name);
            }
            report.Files.Add(new(item.Name,lines.Length,taken.Count));
            report.Physical+=item.Scripted ? item.Parts.Value.Spans.Sum(b=>b.Last-b.First+1) : item.Rows.Length;
            switch(item.Ext)
            {
                case ".py":
                    report.Python+=lines.Length;
                    foreach(Match m in Regex.Matches(string.Join('\n',item.Rows),@"(?m)^\s*(?:from|import)\s+(\w+)"))
                        if(shared.Contains(m.Groups[1].Value)) report.Engine.Add(m.Groups[1].Value);
                    break;
                case ".lua":
                    report.Lua+=lines.Length;
                    foreach(string module in LuaSyntax.Parse(Files.Inside(folder,item.Name)).Imports)
                        if(module.StartsWith("house.",StringComparison.Ordinal)) report.Engine.Add(module[6..]);
                    break;
                default: report.Shader+=lines.Length; break;
            }
            report.Copied+=taken.Count;
            foreach(string source in taken.Values) Add(report.Sources,source);
            Add(report.Kinds,Kind(item),lines.Length);
            var counted=new int[item.Rows.Length+1];
            var fresh=new int[item.Rows.Length+1];
            foreach(var (line,_) in lines)
            {
                counted[line]=1;
                if(!taken.ContainsKey(line)) fresh[line]=1;
            }
            for(int i=1;i<counted.Length;i++)
            {
                counted[i]+=counted[i-1];
                fresh[i]+=fresh[i-1];
            }
            foreach(var span in item.Parts.Value.Spans)
            {
                int size=counted[span.Last]-counted[span.First-1];
                int added=fresh[span.Last]-fresh[span.First-1];
                Add(report.Purposes,span.Why,size);
                Add(report.Fresh,span.Why,added);
                if(span.Name.Length>0 && size>0)
                    report.Blocks.Add(new(item.Name,span.Name,span.First,size,span.Why,added));
            }
        }
        return report;
    }

    /// Include nested functions and list the module calls that each one wraps.
    public Function[] Functions(string folder,int n) => Own(folder,n).SelectMany(f=>f.Parts.Value.Functions).ToArray();
}
