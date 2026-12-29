using System.Text.RegularExpressions;

namespace Gia;

internal static class InspectCalls
{
    sealed class ProgramFiles(Context ctx,Symbols target)
    {
        readonly Dictionary<string,Symbols?> cache=new() { [target.FileName]=target };
        readonly string? own=Catalog.FilmSlot(target.FileName);
        readonly Dictionary<string,string[]> regions=new();

        public IEnumerable<string> Paths()
        {
            foreach(string shared in Catalog.Shared(ctx.Root,true)) yield return shared;
            foreach(string folder in own==null ? Catalog.Slots(ctx.Root) : [own])
            foreach(string local in Catalog.Under(ctx.Root,folder)) yield return local;
        }

        public Symbols? Read(string path)
        {
            if(cache.TryGetValue(path,out var file)) return file;
            try { return cache[path]=Symbols.Read(ctx.PathTo(path),path,true); }
            catch(Failure) { return cache[path]=null; }
        }

        public string? Resolve(Symbols source,string module)
        {
            if(module.Length==0) return null;
            string folder=Catalog.FilmSlot(source.FileName)??own??"";
            string ext=source.Language;
            if(!regions.TryGetValue(folder,out var bases)) regions[folder]=bases=["engine",folder,""];
            if(module.StartsWith('.'))
            {
                string from=Path.GetDirectoryName(source.FileName)??"";
                module=module[1..];
                while(module.StartsWith('.') && from!="") { from=Path.GetDirectoryName(from)??""; module=module[1..]; }
                if(module.StartsWith('.')) return null;
                bases=[from];
            }
            foreach(string root in bases)
            {
                string relative=Path.Combine(root,module.Replace('.','/'));
                foreach(string candidate in new[] { Path.Combine(relative,"__init__"+ext),relative+ext })
                    if(Catalog.Source(candidate) && Files.Singular(ctx.PathTo(candidate))) return candidate;
            }
            return null;
        }

        internal (Symbols File,Definition Item)? Origin(Symbols source,string key,HashSet<(string,string)>? seen=null)
        {
            seen??=[];
            if(!seen.Add((source.FileName,key))) return null;
            var item=source.Items.FirstOrDefault(i=>i.Name==key) ??
                source.Items.FirstOrDefault(i=>i.Visible && i.Name.EndsWith("."+key,StringComparison.Ordinal));
            if(item!=null) return (source,item);
            foreach(var import in source.Imports.Where(i=>i.Member!=null).OrderBy(i=>i.Member=="*"))
            {
                bool star=import.Member=="*";
                if((star && key.StartsWith('_')) || (!star && (import.Alias??import.Member)!=key)) continue;
                if(Resolve(source,import.Module) is not string path || Read(path) is not Symbols via) continue;
                if(star)
                {
                    string? exports=via.Lines.FirstOrDefault(line=>line.StartsWith("__all__",StringComparison.Ordinal));
                    if(exports!=null && !Regex.IsMatch(exports,"['\"]"+Regex.Escape(key)+"['\"]")) continue;
                }
                var found=Origin(via,star ? key : import.Member!,seen);
                if(found!=null) return found;
            }
            return null;
        }
    }

    static IEnumerable<(Invocation Call,bool Guess)> Matches(ProgramFiles files,Symbols source,Symbols target,Definition symbol)
    {
        var modules=new HashSet<string>();
        var direct=new HashSet<string>();
        string leaf=symbol.Leaf;
        string head=symbol.Name.Split('.')[0];
        bool same=source.FileName==target.FileName,related=same;
        bool method=target.Language!=".lua" && symbol.Name.Contains('.');
        string slot=Catalog.FilmSlot(target.FileName)==null ? "" : Path.GetFileNameWithoutExtension(target.FileName);
        if(same) direct.Add(head);
        if(target.Language==".cs")
        {
            modules.Add(head);
            if(source.Items.Any(item=>item.Name.StartsWith(head+".",StringComparison.Ordinal))) direct.Add(leaf);
            related|=source.Lines.Any(line=>line.Contains(head,StringComparison.Ordinal));
        }
        foreach(var link in source.Imports)
        {
            if(target.Language==".cs")
            {
                if(link.Module.Split('.').Last()==head)
                {
                    if(link.Alias!=null) modules.Add(link.Alias);
                    else if(link.Text.StartsWith("using static ",StringComparison.Ordinal)) direct.Add(leaf);
                }
                continue;
            }
            string? root=files.Resolve(source,link.Module);
            if(root==target.FileName)
            {
                related=true;
                if(link.Member==null) modules.Add(link.Alias??link.Module);
            }
            if(link.Member==null) continue;
            if(files.Resolve(source,link.Module+"."+link.Member)==target.FileName)
                modules.Add(link.Alias??link.Member);
            else if(link.Member==head || link.Member=="*")
            {
                string key=link.Alias??head;
                var found=files.Origin(source,key);
                if(found?.File==target && found.Value.Item.Name.Split('.')[0]==head) direct.Add(key);
            }
        }
        if (target.Language==".lua" && same && symbol.Name.Contains('.'))
            modules.Add(head);
        related|=modules.Count>0 && target.Language!=".cs";
        foreach(var call in source.Calls)
        {
            int split=call.Name.LastIndexOf('.');
            if(split<0)
            {
                if(direct.Contains(call.Name) && (!method || target.Language==".cs" && call.Name==leaf))
                    yield return (call,false);
                continue;
            }
            if(call.Name[(split+1)..]!=leaf) continue;
            string owner=call.Name[..split];
            if(method)
            {
                bool certain=target.Language==".cs" && modules.Contains(owner) || direct.Contains(owner) ||
                    modules.Any(m=>owner==m+"."+head) || same && call.Parent.StartsWith(head+".",StringComparison.Ordinal) &&
                    owner is "self" or "this" or "cls";
                if(certain || related && owner!=head) yield return (call,!certain);
            }
            else if(modules.Contains(owner)) yield return (call,false);
            else if(owner==slot && source.Parameters.Contains(slot)) yield return (call,true);
            else if(target.Language==".lua" && source.Parameters.Contains(owner) && related)
                yield return (call,true);
        }
    }

    static string Area(string file) => Catalog.FilmSlot(file)??(file.Contains('/') ? file.Split('/')[0] : "root");

    /// Resolve imported names in the selected film only and mark uncertain receivers.
    public static string[] Find(Context ctx,Symbols source,string name)
    {
        var files=new ProgramFiles(ctx,source);
        var found=files.Origin(source,name);
        var response=new List<string>();
        if(found==null)
        {
            response.Add($"{name} is not defined in {source.FileName}; call sites in this file only");
            foreach(var call in source.Calls.OrderBy(c=>c.Line))
                if(call.Name==name || call.Name.EndsWith("."+name,StringComparison.Ordinal))
                    response.Add($"{call.Line} {call.Parent}: {source.Lines[call.Line-1].Trim()}");
            if(response.Count==1) response.Add("No matches");
            return response.ToArray();
        }
        var (target,symbol)=found.Value;
        if(source!=target) response.Add($"{name} is imported here from {target.FileName}"+
            (name==symbol.Name ? "" : $", where it is named {symbol.Name}"));
        var sites=new Dictionary<(string File,int Line,int Col),string>();
        foreach(string path in files.Paths().Append(target.FileName).Distinct())
        {
            if(Path.GetExtension(path)!=target.Language) continue;
            if(path!=target.FileName && !File.ReadAllText(ctx.PathTo(path)).Contains(symbol.Leaf,StringComparison.Ordinal)) continue;
            if(files.Read(path) is not Symbols caller) continue;
            foreach(var (call,guess) in Matches(files,caller,target,symbol))
                sites[(path,call.Line,call.Column)]=$"{(guess ? "~" : "")}{path}:{call.Line} {call.Parent}: {caller.Lines[call.Line-1].Trim()}";
        }
        int count=sites.Keys.Select(k=>k.File).Distinct().Count();
        string totals=string.Join(", ",sites.Keys.GroupBy(k=>Area(k.File)).OrderBy(g=>g.Key,StringComparer.Ordinal).Select(g=>$"{g.Count()} {g.Key}"));
        response.Add(sites.Count==0 ? "No calls in the engine, films or tests" :
            $"{sites.Count} call{(sites.Count==1 ? "" : "s")} in {count} file{(count==1 ? "" : "s")}: {totals}");
        if(sites.Values.Any(s=>s.StartsWith('~'))) response.Add("~ marks a call matched by name alone, its receiver unresolved");
        foreach(var key in sites.Keys.OrderBy(k=>k.File!=target.FileName).ThenBy(k=>k.File,StringComparer.Ordinal)
            .ThenBy(k=>k.Line).ThenBy(k=>k.Col)) response.Add(sites[key]);
        return response.ToArray();
    }
}
