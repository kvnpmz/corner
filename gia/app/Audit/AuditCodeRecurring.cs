using System.Text.RegularExpressions;
using static Gia.AuditReport;

namespace Gia;

public sealed partial class AuditCode
{
    /// Compare short helpers by the calls they wrap and longer ones by name across released films.
    public string Recurring(int[] parts,int[] films,int since=26)
    {
        var hooked=Hooks.SelectMany(p=>p.Names.Split(' ')).ToHashSet(StringComparer.Ordinal);
        var groups=new Dictionary<string,Dictionary<int,List<Function>>>();
        var engine=new Dictionary<string,HashSet<string>>();
        void AddHelper(string module,string name)
        {
            if(!engine.TryGetValue(name,out var names)) engine[name]=names=[];
            names.Add($"`{module}.{name}`");
        }
        foreach(string path in Modules())
            foreach(Match match in Regex.Matches(File.ReadAllText(path),@"(?m)^(?:def|class) (\w+)"))
                AddHelper(Path.GetFileNameWithoutExtension(path),match.Groups[1].Value);
        var folders=Folders(ctx.Settings.Text("paths.archive"),"part").ToDictionary(p=>p.Number,p=>p.Path);
        bool current=false;
        foreach(var (n,path) in Folders(ctx.PathTo("films"),""))
        {
            if(n<since || n>parts[^1] || folders.ContainsKey(n) && !Files.Regular(ctx.PathTo("masters",$"part{n}.mp4"))) continue;
            folders[n]=path;
            current=true;
        }
        if(current)
            foreach(string path in Sources(ctx.House,"*.lua"))
                foreach(var item in Symbols.Read(path,Path.GetFileName(path)).Items.Where(x=>x.Visible && !x.Nested))
                    AddHelper(Path.GetFileNameWithoutExtension(path),item.Leaf);
        foreach(var (n,folder) in folders.OrderBy(p=>p.Key))
        {
            if(n<since || n>parts[^1]) continue;
            foreach(var x in Functions(folder,n))
            {
                if(hooked.Contains(x.Name) || x.Name.StartsWith('_') || x.Why=="scenery and props") continue;
                string key=x.Wraps.Length>0 && x.Size<=8 ? x.Wraps : x.Name;
                if(!groups.TryGetValue(key,out var hit)) groups[key]=hit=[];
                if(!hit.TryGetValue(n,out var items)) hit[n]=items=[];
                items.Add(x);
            }
        }
        var rows=new List<string[]>();
        foreach(var (key,hit) in groups)
        {
            if(hit.Count<=1 || !films.Any(hit.ContainsKey)) continue;
            var names=hit.Values.SelectMany(a=>a).Select(s=>s.Name).Distinct().Order(StringComparer.Ordinal).ToArray();
            var same=names.Where(engine.ContainsKey).SelectMany(n=>engine[n]).Distinct().Order(StringComparer.Ordinal);
            rows.Add([Listed(names.Select(s=>$"`{s}`")),Listed(hit.Keys.Order()),
                hit.Values.Sum(a=>a.Sum(x=>x.Size)).ToString(),names.Contains(key) ? "same name" : $"`{key}`",Listed(same),"WRITE"]);
        }
        var ordered=rows.OrderByDescending(row=>row[1].Count(c=>c==',')).ThenBy(row=>row[0],StringComparer.Ordinal).Take(16);
        return rows.Count==0 ? "Nothing in this batch." :
            Table(["Helper","Films","Lines in all","What makes them the same","Engine function of that name","Verdict"],ordered);
    }
}
