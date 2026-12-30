using System.Text.RegularExpressions;

namespace Gia;

internal sealed record Definition(string Name,string Signature,int Line,int Last,string Doc="",bool Visible=true,
    bool Nested=false,bool Type=false,int Attribute=0)
{
    public int First => Attribute > 0 ? Attribute : Line;
    public string Leaf => Name.Split('.').Last();
}

internal sealed record Invocation(int Line,int Column,string Name,string Parent);
internal sealed record Import(int Line,string Text,string Module="",string? Alias=null,string? Member=null);

/// Read source as data, keeping the physical line numbers used by a film editor.
internal sealed partial class Symbols
{
    public readonly string FileName;
    public readonly string[] Lines;
    public readonly string Language;
    public readonly List<Definition> Items = [];
    public readonly List<Import> Imports = [];
    public readonly List<Invocation> Calls = [];
    public readonly HashSet<string> Parameters = [];
    public string About = "";
    public string Module => ModuleName(FileName);

    public static string ModuleName(string path)
    {
        var pieces = Path.ChangeExtension(path,null).Split('/').ToList();
        if (pieces[0] is "app" or "engine" or "house") pieces.RemoveAt(0);
        if (pieces.Count > 1 && pieces[^1] == "__init__") pieces.RemoveAt(pieces.Count-1);
        return string.Join('.',pieces);
    }

    public static string One(string words) => Regex.Replace(words.Trim(),@"\s+"," ");

    public static string[] Rows(string source)
    {
        if (source.Length == 0) return [];
        string text=source.ReplaceLineEndings("\n");
        return (text.EndsWith('\n') ? text[..^1] : text).Split('\n');
    }

    public Symbols(string file,string source,string? lua=null,bool calls=false)
    {
        FileName=file;
        Language=Path.GetExtension(file);
        source=source.ReplaceLineEndings("\n");
        Lines=Rows(source);
        switch (Language)
        {
            case ".cs": CSharp(source,calls); break;
            case ".lua": Lua(lua ?? throw Failure.Usage("Missing Lua source"),calls); break;
            case ".py": Python(source,calls); break;
            case ".zig": Zig(calls); break;
            default: throw Failure.Usage($"No reader for {Language}");
        }
    }

    public static Symbols Read(string path,string file,bool calls=false,string? source=null)
    {
        try
        {
            return new(file,source ?? Contracts.Text(path),path.EndsWith(".lua",StringComparison.Ordinal)
                ? LuaSyntax.Parse(path).Clean : null,calls);
        }
        catch (InvalidDataException ex) { throw Failure.Usage($"{file} {ex.Message}"); }
    }

    string Documentation(int line,string prefix)
    {
        var docs=new Stack<string>();
        for (var i=line-2;i>=0 && Lines[i].TrimStart().StartsWith(prefix,StringComparison.Ordinal);i--)
            docs.Push(Lines[i].TrimStart()[prefix.Length..].Trim());
        return One(string.Join(' ',docs));
    }

    static readonly Regex CallPattern=new(@"(?<!\w)([a-zA-Z_]\w*(?:[.:]\w+)*)\s*\(",RegexOptions.Compiled);
    void TextCalls(string[] clean,Func<int,int,bool> declaration)
    {
        for (int i=0;i<clean.Length;i++)
        foreach (Match call in CallPattern.Matches(clean[i]))
        {
            string name=call.Groups[1].Value.Replace(':','.');
            if (declaration(i+1,call.Index) || name is "if" or "while" or "function" or "for") continue;
            if (call.Index>0 && clean[i][call.Index-1]=='.') name="?."+name;
            var parent=Items.LastOrDefault(item=>item.Line<=i+1 && item.Last>=i+1 &&
                (Language!=".py" || item.Type || item.Signature.StartsWith(item.Name+"(",StringComparison.Ordinal) ||
                 item.Signature.StartsWith("async ",StringComparison.Ordinal)));
            Calls.Add(new(i+1,call.Index,name,parent?.Name ?? "<module>"));
        }
    }

    void Zig(bool calls)
    {
        var declared=new HashSet<(int,int)>();
        var clean=new string[Lines.Length];
        int depth=0;
        for(int i=0;i<Lines.Length;i++)
        {
            string code=clean[i]=Regex.Replace(Lines[i],@"""(?:\\.|[^""\\])*""|//.*",m=>new string(' ',m.Length));
            var found=Regex.Match(code,@"^\s*(?:(?:pub|export|extern|inline|noinline)\s+)*fn\s+(\w+)\s*(\(.*\))");
            if(found.Success)
            {
                var key=found.Groups[1];
                declared.Add((i+1,key.Index));
                Items.Add(new(key.Value,key.Value+One(found.Groups[2].Value),i+1,i+1,Documentation(i+1,"///"),
                    code.Contains("pub ") || code.Contains("export ")));
            }
            if (code.Contains("@import(")) Imports.Add(new(i+1,Lines[i].Trim()));
            depth+=code.Count(c=>c=='{')-code.Count(c=>c=='}');
            if (Items.Count>0 && (depth>0 || code.Contains('}'))) Items[^1]=Items[^1] with {Last=i+1};
        }
        if(calls) TextCalls(clean,(line,col)=>declared.Contains((line,col)));
    }
}
