using System.Text.RegularExpressions;

namespace Gia;

public static partial class Catalog
{
    static string[] Card(Symbols file)
    {
        string title=$"{file.Module} is {file.FileName}";
        if(file.FileName.StartsWith("house/",StringComparison.Ordinal) && file.Language==".lua" &&
           file.Items.Count==0 && file.About.Length>0 && file.Lines.Length<=45)
            return [title,file.About,..file.Lines.Skip(1)];
        return [title,file.About.Length==0 ? "It has no description." : file.About,
            ..file.Items.Where(t=>t.Visible && !t.Nested).Select(t=>Told(Written(file,t),t.Doc))];
    }

    static string[] Piece(Context ctx,Symbols file,Definition item,bool includeFilms)
    {
        string key=item.Name;
        string title=key.StartsWith(file.Module.Split('.').Last()+".",StringComparison.Ordinal) ?
            file.Module+key[key.IndexOf('.')..] : file.Module+"."+key;
        var lines=new List<string> { $"{title} is {file.FileName}:{item.First}-{item.Last}" };
        int count=item.Last-item.First+1;
        if(count<=45)
        {
            if(file.Language!=".py" && item.Doc!="") lines.Add(item.Doc);
            lines.AddRange(file.Lines[(item.First-1)..item.Last]);
        }
        else
        {
            if(item.Doc!="") lines.Add(item.Doc);
            lines.AddRange(file.Lines[(item.First-1)..item.Line]);
            lines.Add($"  … {count} lines, all of it with gia inspect {file.FileName} --symbol {item.Name}");
            if(item.Type)
                lines.AddRange(file.Items.Where(t=>t.Visible && t.Name.StartsWith(key+".",StringComparison.Ordinal))
                    .Select(t=>"  "+Told(Written(file,t),t.Doc)));
        }
        if(includeFilms) lines.AddRange(Callers(ctx,file.Module,item.Leaf));
        return lines.ToArray();
    }

    static bool Ends(string name,string key) => ("."+name).EndsWith("."+key,StringComparison.OrdinalIgnoreCase);

    static string[]? Named(Context ctx,string topic,bool includeFilms)
    {
        if(topic.Equals("holds",StringComparison.OrdinalIgnoreCase))
            return ["Adapt the actor, prop and times. Add the prop drawing to set.lua and the cues to scene.lua.",
                ..Holds(ctx).Select(h=>h.Line)];
        if(topic.Equals("helpers",StringComparison.OrdinalIgnoreCase)) return Helpers(ctx);
        var sections=Sections(ctx,includeFilms).ToArray();
        if(topic.ToLowerInvariant() is "directing" or "directing.md")
        {
            var headings=new[]{"DIRECTING.md"}.Concat(DirectingChapters)
                .SelectMany(name=>sections.Where(s=>s.Guide.Equals(name,StringComparison.OrdinalIgnoreCase)).Skip(1))
                .Select(s=>s.Title).ToArray();
            if(headings.Length>0)
                return ["gia help helpers for staging calls • gia help \"HEADING\" for one section of DIRECTING.md",
                        ..headings.Chunk(4).Select(group=>string.Join(" • ",group))];
        }
        foreach(var (guide,title,body) in sections)
            if(topic.Equals(title,StringComparison.OrdinalIgnoreCase) || topic.Equals(guide+"#"+title,StringComparison.OrdinalIgnoreCase) ||
                DirectingGuide(guide) && topic.Equals("DIRECTING.md#"+title,StringComparison.OrdinalIgnoreCase))
            {
                var twin=Modules(ctx).Select(m=>m.Rel).FirstOrDefault(file=>Path.GetFileNameWithoutExtension(file).Equals(title,StringComparison.OrdinalIgnoreCase));
                return [$"{guide} \"{title}\"",..Symbols.Rows(string.Join('\n',body).Trim()),
                    ..twin==null ? Array.Empty<string>() : ["See the shared module with gia help "+twin]];
            }
        string dotted=Regex.Replace(Regex.Replace(topic,@"^(app|engine|house)/",""),@"\.(lua|cs|py|zig)$","").Replace('/','.');
        if(!Regex.IsMatch(dotted,@"^\w+(\.\w+)*$")) return null;
        var parts=new List<(Symbols File,Definition Item)>();
        var modules=Modules(ctx).ToArray();
        var matched=modules.Where(m=>Ends(Symbols.ModuleName(m.Rel),dotted)).ToArray();
        if(matched.Length>0)
        {
            var first=matched.OrderBy(path=>path.Rel!=topic).ThenBy(path=>Path.GetExtension(path.Rel)!=".lua").First();
            return Card(Symbols.Read(first.Path,first.Rel));
        }
        if(!dotted.Contains('.')) return null;
        var names=dotted.Split('.');
        string tail=names[^1],parent=names[^2];
        var owner=new Regex(@"\b"+Regex.Escape(parent)+@"\b\s*(?:[(<{:#]|/[*/])",RegexOptions.IgnoreCase|RegexOptions.CultureInvariant);
        foreach(var (path,rel) in modules)
        {
            string text=Contracts.Text(path);
            if(!text.Contains(tail,StringComparison.OrdinalIgnoreCase)) continue;
            if(rel.EndsWith(".cs",StringComparison.Ordinal) && !Ends(Symbols.ModuleName(rel),parent) &&
                !text.Contains(@"\u",StringComparison.OrdinalIgnoreCase) && !owner.IsMatch(text)) continue;
            Symbols source;
            try { source=Symbols.Read(path,rel,source:text); }
            catch(Failure) { continue; }
            foreach(var item in source.Items)
                if(Ends(source.Module+"."+item.Name,dotted) || Ends(source.Module+"."+item.Leaf,dotted))
                    parts.Add((source,item));
        }
        if(parts.Count==0) return null;
        if(parts.Count==1) return Piece(ctx,parts[0].File,parts[0].Item,includeFilms);
        return parts.Select(entry=>$"{entry.File.Module}.{entry.Item.Name} in {entry.File.FileName}:{entry.Item.Line}").ToArray();
    }

    /// Read the live Lua entry points, actual engine signatures and current choices in one page.
    public static string[] Helpers(Context ctx)
    {
        var house=SceneSetup.ReadHouse(ctx.House);
        using var lua=new FilmLua(ctx.House,ctx.House);
        string Choices(string field) => field.ToUpperInvariant()+": "+string.Join(' ',house.O(field).Keys());
        string Calls(string file,string wanted)
        {
            var parsed=Symbols.Read(Files.Inside(ctx.Home,file),file);
            return string.Join(" • ",wanted.Split(' ').Select(name=>
            {
                var def=parsed.Items.FirstOrDefault(d=>d.Leaf==name && d.Visible) ??
                    throw Failure.Missing($"{file} has no {name}");
                string printed=Written(parsed,def);
                return printed[(printed.IndexOf(name+'(',StringComparison.Ordinal))..];
            }));
        }
        return [
            "Metres, Y up, +Z forward on a face. Rotations in degrees. Frames at 30 fps, ends exclusive.",
            "gia help MODULE for all calls • gia help MODULE.NAME for source and examples • gia help holds for complete hand cues.",
            "Directions • "+Calls("app/Scene/Directions.cs","When Resolve"),
            "maths • "+Calls("house/maths.lua","ease keys pulse mix rx ry rz align slerp rng"),
            "drawing • "+Calls("house/drawing.lua","body pose spec touching blend repose grip hand_axes shadow ride pistol"),
            "audio • "+Calls("house/audio.lua","add air effect fx radio engine saturate"),
            "acting • "+Choices("manners")+" • "+Choices("moods")+" • "+Choices("idles"),
            "business • "+Choices("grips")+" • "+Choices("poses")+" • "+Choices("body"),
            "Hands • "+Calls("app/Ensemble/Hands.cs","Spec Touching")+" • SHAPES: "+string.Join(' ',Hands.Shapes.Keys)+
                " • POINTS: "+string.Join(' ',Hands.Points.Keys),
            "Mesh • "+Calls("app/Model/Mesh.cs","At Pack")+" • "+Calls("app/Model/MeshShapes.cs","Box Ball Tube Quad"),
            "lights • "+string.Join(' ',lua.Read("lights").Obj().Keys()),
            "Use \"line.offer.end-4\" for a cue four frames before offer ends.",
            "Use grip(p, \"R\") for the right grip centre. Draw m:box({0,.5,0}, {.2,.1,.3}, \"885533\")."
        ];
    }
}
