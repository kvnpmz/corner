using System.Text.RegularExpressions;

namespace Gia;

public sealed partial class AuditCode
{
    static readonly Regex Tests=new(@"test_|preflight|plan$|positions|fittings|angles|clearance|rush|proof|studies|rehearse|dailies|cases");
    static readonly Regex Drawn=new(@"(?:^|\.)(?:box|tube|lathe|ball|quad|rings|board|rectangle|rounded_rectangle|ellipse|line|text|multiline_text|polygon|panel|wall|padded|disc)$");
    static readonly Regex Handled=new(@"^(?:hands|business|grip|crew|furniture)\.|(?:^|\.)(?:arm|prop|support|palm|touch|underside)$");
    static readonly Regex Fitted=new(@"(?:^|\.)(?:cuffs|weave|wear|locks|earpiece|pop|dress|paint)$");
    static readonly Regex Faces=new("gaze|glance|look|eye|brow|smile|head|nod|face|expression|mouth|hawk|square",RegexOptions.IgnoreCase);
    static readonly Regex Call=new(@"(?<!\w)([a-zA-Z_]\w*(?:\.\w+)*)\s*\(");
    static readonly Regex Local=new(@"(?:^|[;\n]|\bfor\s+|\blocal\s+)\s*[\[(]*\s*((?:\w+\s*,\s*)*\w+)\s*[\])]*\s*(?:[-+*/%&|^]?=(?!=)|\bin\b)");
    static readonly Regex Parameters=new(@"\b(?:def\s+\w+\s*\(|function\s*[\w.:]*\s*\(|lambda\s+)");
    static readonly Regex ForTarget=new(@"\bfor\s+([\w,\s()]+?)\s+in\b");
    static readonly Regex AsTarget=new(@"\bwith\b[^\n]*\bas\s+(\w+)|\b(\w+)\s*:=");
    sealed record Piece(string Name,int First,int Last,string? Why);
    sealed record Method(string Name,int First,int Last,int Depth,string Wraps);

    static string[] Calls(string clean) =>
        Call.Matches(clean).Where(m=>!clean.AsSpan(0,m.Index).EndsWith("def ",StringComparison.Ordinal) &&
            !clean.AsSpan(0,m.Index).EndsWith("function ",StringComparison.Ordinal))
            .Select(m=>m.Index>0 && clean[m.Index-1]=='.' ? m.Groups[1].Value.Split('.').Last() : m.Groups[1].Value).ToArray();

    static string Wrapped(string clean)
    {
        var own=new HashSet<string>(StringComparer.Ordinal);
        foreach(Match m in Local.Matches(clean))
            foreach(string name in m.Groups[1].Value.Split(',',StringSplitOptions.TrimEntries)) own.Add(name);
        foreach(Match m in Parameters.Matches(clean))
        {
            string tail=clean[(m.Index+m.Length)..];
            if(m.Value.StartsWith("lambda",StringComparison.Ordinal))
                foreach(string field in tail.Split(':')[0].Split(',',StringSplitOptions.TrimEntries)) own.Add(field);
            else own.UnionWith(Arguments("("+tail,true));
        }
        foreach(Match m in ForTarget.Matches(clean))
            foreach(Match v in Regex.Matches(m.Groups[1].Value,@"\w+")) own.Add(v.Value);
        foreach(Match m in AsTarget.Matches(clean)) own.Add(m.Groups[1].Success ? m.Groups[1].Value : m.Groups[2].Value);
        return string.Join(", ",Calls(clean).Where(s=>s.Contains('.') && !own.Contains(s.Split('.')[0]))
            .Distinct().Order(StringComparer.Ordinal));
    }

    static string? Purpose(string name,string[] args,string text,string clean)
    {
        var calls=Calls(clean);
        int drawn=calls.Count(s=>Drawn.IsMatch(s)),handled=calls.Count(s=>Handled.IsMatch(s));
        bool timed=args.Any(s=>s is "f" or "t" or "frame");
        if(drawn<3 && Regex.IsMatch(text,@"\bvec[234]\b|gl_Frag|\bsmoothstep\(")) return "light and shaders";
        if(args.Contains("shot") || name is "camera" or "travel") return "camera";
        if(name is "stage" or "prepare" or "draw" or "inputs" or "setup" or "actor" ||
            args.Any(s=>s is "batch_type" or "layers" or "width")) return "stage setup";
        if(handled>0 && handled*2>=drawn) return "handling";
        if(drawn>=3 || drawn>0 && !timed) return "scenery and props";
        if(calls.Any(s=>Fitted.IsMatch(s)) || args.Any(s=>s is "man" or "pack")) return "costume and cast";
        if(timed || args.FirstOrDefault()=="actor") return Faces.IsMatch(name) ? "acting" : "movement";
        return null;
    }

    static Analysis Parse(string path,string name,string text)
    {
        string ext=Path.GetExtension(name),stem=Path.GetFileNameWithoutExtension(name);
        string[] lines=Symbols.Rows(text);
        if(ext==".glsl") return new([new(Path.GetFileName(name),1,lines.Length,"light and shaders")],[]);
        bool lua=ext==".lua",scripted=name is "scene.lua" or "voices.lua";
        string? category=stem switch
        {
            "mix" or "sound" => "sound",
            "craft" or "checks" => "checks",
            _ => Tests.IsMatch(stem) ? "checks" : null
        };
        var pieces=new List<Piece>();
        var methods=new List<Method>();
        if(lua) Lua(path,name,text,lines,pieces,methods,category);
        else Python(name,text,lines,pieces,methods,category);
        string fallback=category ?? (stem is "staging" or "set" ? "stage setup" :
            pieces.Where(p=>p.Why!=null).GroupBy(p=>p.Why).OrderByDescending(g=>g.Sum(p=>p.Last-p.First+1))
                .FirstOrDefault()?.Key ?? "stage setup");
        var spans=pieces.Select(p=>new Span(p.Name,p.First,p.Last,p.Why ?? fallback)).ToList();
        int[] size=new int[lines.Length+1];
        bool[] covered=new bool[size.Length];
        foreach(var span in spans) Array.Fill(covered,true,span.First,span.Last-span.First+1);
        for(int i=1;i<=lines.Length;i++)
        {
            string s=lines[i-1].Trim();
            bool skip=s.Length==0 || (lua ? s.StartsWith("--",StringComparison.Ordinal) :
                s.StartsWith('#') || s.StartsWith("//",StringComparison.Ordinal));
            size[i]=size[i-1]+(skip ? 0 : 1);
            if(!covered[i] && !scripted) spans.Add(new("",i,i,fallback));
        }
        var functions=methods.OrderBy(m=>m.Depth).Select(m=>new Function(m.Name,name,m.First,m.Wraps,
            size[m.Last]-size[m.First-1],spans.FirstOrDefault(p=>p.First<=m.First && m.First<=p.Last)?.Why ?? fallback));
        return new(spans.ToArray(),functions.ToArray());
    }

    static void Lua(string path,string name,string text,string[] lines,List<Piece> pieces,List<Method> methods,string? category)
    {
        string clean=LuaSyntax.Parse(path).Clean;
        var symbols=new Symbols(name,text,clean);
        var rows=Symbols.Rows(clean);
        foreach(var item in symbols.Items)
        {
            string source=string.Join('\n',lines[(item.Line-1)..item.Last]);
            string body=string.Join('\n',rows[(item.Line-1)..item.Last]).Replace(':','.');
            var args=item.Signature.Split('(',')')[1].Split(',',StringSplitOptions.TrimEntries|StringSplitOptions.RemoveEmptyEntries);
            if(!item.Nested)
                pieces.Add(new(item.Leaf,item.Line,item.Last,category ?? Purpose(item.Leaf,args,source,body)));
            methods.Add(new(item.Leaf,item.Line,item.Last,item.Nested ? 1 : 0,Wrapped(body)));
        }
    }
}
