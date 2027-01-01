using System.Text.RegularExpressions;

namespace Gia;

public static partial class Catalog
{
    sealed record Entry(string Kind,string Line,string Name,string Text);

    static bool Said(string word,IEnumerable<string> terms)
    {
        string baseWord=Stem(word);
        return terms.Any(term=>word.Length>3 && term.StartsWith(word,StringComparison.Ordinal) || Stem(term)==baseWord);
    }

    static string Short(string text)
    {
        string compact=Symbols.One(text);
        if(compact.Length<=250) return compact;
        int last=compact.LastIndexOf(' ',248);
        return (last<0 ? "" : compact[..last])+" …";
    }

    static string Told(string title,string doc) => Short(string.IsNullOrEmpty(doc) ? title : title+" • "+doc);

    internal static readonly string[] DirectingChapters=[
        "Directing-Script.md","Directing-Movement.md","Directing-Set.md","Directing-Sound.md",
        "Directing-Review.md","Directing-Checks.md","Directing-Cast.md"];

    static bool DirectingGuide(string name) =>
        name.Equals("DIRECTING.md",StringComparison.OrdinalIgnoreCase) || DirectingChapters.Contains(name);

    static readonly HashSet<string> WorkingGuides=new(StringComparer.OrdinalIgnoreCase)
    {
        "MASTER.md","CONTRACT.md","FILMMAKING.md","Commands.md","Scenes.md","Brief.md","viewer.md",
        "WRITING.md","PLAN_NEXT.md","Story.md","PRODUCING.md","Batches.md","Desktop.md","AUDITING.md","MAINTENANCE.md"
    };

    public static IEnumerable<(string Guide,string Title,string[] Text)> Sections(Context ctx,bool includeFilms=true)
    {
        var listed=new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        foreach(string root in new[] { ctx.Root,ctx.Home }.Distinct())
        {
            var folder=Files.Inside(root,"guides");
            var files=Directory.Exists(folder) ? Directory.EnumerateFiles(folder,"*.md") : [];
            foreach(string guide in files.Concat([Files.Inside(root,"README.md"),Files.Inside(root,"DIRECTING.md")])
                .OrderBy(path=>!DirectingGuide(Path.GetFileName(path))).ThenBy(path=>path,StringComparer.Ordinal))
            {
                string name=Path.GetFileName(guide);
                if(!includeFilms && !DirectingGuide(name) && !WorkingGuides.Contains(name)) continue;
                if(name.StartsWith('.') || !Files.Singular(guide) || !listed.Add(name)) continue;
                var body=new List<string>();
                string? title=null;
                bool fence=false;
                foreach(string line in File.ReadLines(guide))
                {
                    if(line.StartsWith("```",StringComparison.Ordinal)) fence=!fence;
                    var found=Regex.Match(line,@"^#{1,4} (.+)");
                    if(!fence && found.Success)
                    {
                        if(title!=null) yield return (name,title,body.ToArray());
                        body.Clear();
                        title=found.Groups[1].Value.Trim();
                    }
                    else body.Add(line);
                }
                if(title!=null) yield return (name,title,body.ToArray());
            }
        }
    }

    static IEnumerable<(string Name,string Text)> Pieces(string[] lines)
    {
        var paragraph=new List<string>();
        bool fence=false;
        foreach(string raw in lines.Append(""))
        {
            string line=raw.Trim();
            bool marker=line.StartsWith("```",StringComparison.Ordinal);
            bool bullet=line.StartsWith("* ",StringComparison.Ordinal) || line.StartsWith("- ",StringComparison.Ordinal);
            if(marker || fence || line.Length==0 || line.StartsWith('|') || bullet)
            {
                foreach(string sentence in Regex.Split(string.Join(' ',paragraph),@"(?<=[.?!])\s+(?=[A-Z*`\[])"))
                    if(sentence.Length>0) yield return ("",sentence);
                paragraph.Clear();
            }
            if(marker) fence=!fence;
            else if(line.Length==0) continue;
            else if(fence) yield return ("",line);
            else if(line.StartsWith('|'))
            {
                if(Regex.IsMatch(line,@"^[|\s:-]+$")) continue;
                var cells=line.Trim('|').Split('|',StringSplitOptions.TrimEntries);
                yield return (cells[0],string.Join(" | ",cells.Where(c=>c!="")));
            }
            else paragraph.Add(bullet ? line[2..] : line);
        }
    }

    static string Written(Symbols source,Definition item)
    {
        string signature=item.Signature;
        if(source.Language==".py") signature=signature.Replace("(self, ","(").Replace("(self)","()");
        if(source.Language==".lua" && signature.Split('.')[0] is "d" or "api" or "audio")
            signature=signature[(signature.IndexOf('.')+1)..];
        if(source.Language==".cs")
        {
            string prefix=Path.GetFileNameWithoutExtension(source.FileName)+".";
            if(signature.StartsWith(prefix,StringComparison.Ordinal)) signature=signature[prefix.Length..];
        }
        return signature;
    }

    static IEnumerable<Entry> Entries(Context ctx,bool includeFilms)
    {
        if (File.Exists(Path.Combine(ctx.House,"holds.lua")))
            foreach(var (title,line) in Holds(ctx)) yield return new("hold",line,title,line);
        foreach(var (name,info) in Parts.Commands.OrderBy(p=>p.Key,StringComparer.Ordinal))
            if(name!="help")
                foreach(var example in info.Examples) yield return new("command",Told(example,info.Description),name+" "+info.Description,example);
        foreach(var section in Sections(ctx,includeFilms))
        {
            string title=$"{section.Guide} \"{section.Title}\"";
            var pieces=Pieces(section.Text).ToArray();
            yield return new("guide",Told(title,pieces.FirstOrDefault().Text??""),section.Title,"");
            foreach(var (name,text) in pieces) yield return new("guide",Told(title,text),name,text);
        }
        foreach(var (path,file) in Modules(ctx))
        {
            Symbols parsed;
            try { parsed=Symbols.Read(path,file); }
            catch(Failure) { continue; }
            yield return new("engine",Told(parsed.Module,parsed.About),parsed.Module,parsed.About);
            foreach(var item in parsed.Items.Where(i=>i.Visible && !i.Nested))
            {
                string signature=parsed.Module+"."+Written(parsed,item);
                yield return new("engine",Told(signature,item.Doc),item.Name,signature+" "+item.Doc);
            }
        }
    }

    /// Rank name matches above mentions, give rare terms more weight and bound each source.
    static IEnumerable<string> Search(Context ctx,string[] wanted,bool includeFilms)
    {
        var entries=Entries(ctx,includeFilms).ToArray();
        var cache=new Dictionary<string,string>(StringComparer.Ordinal);
        string Root(string word) => cache.TryGetValue(word,out var root) ? root : cache[word]=Stem(word);
        var names=entries.Select(e=>Words(e.Name)).ToArray();
        var text=entries.Select(e=>Words(e.Text)).ToArray();
        var points=new double[entries.Length];
        var counts=new int[entries.Length];
        foreach(string word in wanted)
        {
            string root=Root(word);
            bool Matches(string term) => Root(term)==root || word.Length>3 && term.StartsWith(word,StringComparison.Ordinal);
            var hits=new List<(int Index,int Weight)>();
            for(int i=0;i<entries.Length;i++)
            {
                int weight=names[i].Any(Matches) ? 3 : text[i].Any(Matches) ? 1 : 0;
                if(weight>0) hits.Add((i,weight));
            }
            foreach(var (index,weight) in hits)
            {
                counts[index]++;
                points[index]+=weight*Math.Log(1.0+entries.Length/(double)hits.Count);
            }
        }
        if(entries.Length==0 || points.Max()==0) yield break;
        double enough=points.Max()*.33;
        var shown=new Dictionary<string,int>();
        var rows=new HashSet<string>();
        foreach(int index in Enumerable.Range(0,entries.Length).OrderByDescending(i=>counts[i]).ThenByDescending(i=>points[i]))
        {
            var entry=entries[index];
            int count=shown.GetValueOrDefault(entry.Kind);
            if(points[index]<enough || count>=7 || !rows.Add(entry.Line)) continue;
            shown[entry.Kind]=count+1;
            yield return entry.Line;
            if(rows.Count>=12) yield break;
        }
    }

    public static string[] LookUp(Context ctx,string topic,bool includeFilms=true)
    {
        string[]? exact=Named(ctx,topic,includeFilms);
        if(exact!=null) return exact;
        var query=new Dictionary<string,string>();
        foreach(var word in Words(topic)) if(!Idle.Contains(word)) query[Stem(word)]=word;
        var wanted=query.Values.ToArray();
        if(wanted.Length==0) return [];
        var hits=Search(ctx,wanted,includeFilms);
        return includeFilms ? [..hits,..Earlier(ctx,wanted)] : hits.ToArray();
    }
}
