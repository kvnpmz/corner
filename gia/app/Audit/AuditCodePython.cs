using System.Text.RegularExpressions;

namespace Gia;

public sealed partial class AuditCode
{
    sealed record Statement(int First,int Last,int Indent,string Code);
    static readonly Regex Declares=new(@"^(def|class)\s+(\w+)");
    static readonly Regex Assigned=new(@"^(\w+)\s*=(?!=)");
    static readonly Regex Follows=new(@"^(?:elif|else|except|finally)\b");

    /// Keep quoted lines in place so a multiline expression still has its complete source range.
    static string[] Mask(string text)
    {
        text=text.ReplaceLineEndings("\n");
        var code=text.ToCharArray();
        for(int i=0;i<text.Length;)
        {
            if(text[i]=='#')
            {
                while(i<text.Length && text[i]!='\n') code[i++]=' ';
                continue;
            }
            if(text[i] is not ('"' or '\'')) { i++; continue; }
            char quote=text[i];
            int start=i;
            int width=i+2<text.Length && text[i+1]==quote && text[i+2]==quote ? 3 : 1;
            i+=width;
            while(i<text.Length)
            {
                if(text[i]=='\\') { i=Math.Min(i+2,text.Length); continue; }
                if(text[i]==quote && (width==1 || i+2<text.Length && text[i+1]==quote && text[i+2]==quote))
                { i+=width; break; }
                i++;
            }
            for(int k=start;k<i;k++) if(code[k]!='\n') code[k]=' ';
            if(i-start>=2)
            {
                code[start]='(';
                code[i-1]=')';
                if(start>0 && text[start-1] is 'f' or 'F')
                {
                    int level=0;
                    for(int k=start+width;k<i-width;k++)
                    {
                        if(text[k]=='{' && level++==0) continue;
                        if(text[k]=='}' && level>0) level--;
                        if(level>0) code[k]=text[k];
                    }
                }
            }
        }
        return Symbols.Rows(new string(code));
    }

    static IEnumerable<Statement> Statements(string[] lines)
    {
        for(int j=0;j<lines.Length;j++)
        {
            var code=lines[j].TrimStart();
            if(code.Length==0) continue;
            int indent=lines[j].Length-code.Length,start=j,depth=0;
            while(true)
            {
                foreach(char c in lines[j])
                    depth+=c switch { '(' or '[' or '{' => 1, ')' or ']' or '}' => -1, _ => 0 };
                if(j+1==lines.Length || depth<=0 && !lines[j].TrimEnd().EndsWith('\\')) break;
                j++;
            }
            yield return new(start+1,j+1,indent,string.Join(' ',lines[start..(j+1)]).Trim());
        }
    }

    static string[] Arguments(string signature,bool all=false)
    {
        var result=new List<string>();
        int pos=signature.IndexOf('(');
        if(pos<0) return [];
        int start=pos+1,depth=0;
        for(int i=start;i<signature.Length;i++)
        {
            char ch=signature[i];
            if(depth==0 && ch is ',' or ')')
            {
                string field=signature[start..i].Trim();
                if(!all && field.StartsWith('*')) break;
                if(field=="/") { if(!all) result.Clear(); }
                else if(field.Length>0) result.Add(field.Split('=',':')[0].Trim().TrimStart('*'));
                if(ch==')') break;
                start=i+1;
            }
            else depth+=ch switch { '(' or '[' or '{' => 1, ')' or ']' or '}' => -1, _ => 0 };
        }
        return result.ToArray();
    }

    /// Recover module statements, decorated blocks and nested definitions without executing historical Python.
    static void Python(string name,string text,string[] lines,List<Piece> pieces,List<Method> methods,string? category)
    {
        var masked=Mask(text);
        var stats=Statements(masked).ToArray();
        var levels=new Stack<(int Indent,int Depth)>();
        for(int j=0;j<stats.Length;j++)
        {
            var s=stats[j];
            while(levels.Count>0 && levels.Peek().Indent>s.Indent) levels.Pop();
            int prior=levels.Count>0 && levels.Peek().Indent==s.Indent ? levels.Pop().Depth : 0;
            int depth=levels.Count>0 ? levels.Peek().Depth+1 : 0;
            if(s.Code.StartsWith("elif ",StringComparison.Ordinal)) depth=prior+1;
            if(s.Code.StartsWith("else",StringComparison.Ordinal)) depth=prior;
            levels.Push((s.Indent,depth));
            if(s.Code.StartsWith('@') || Follows.IsMatch(s.Code)) continue;
            var def=Declares.Match(s.Code);
            bool function=def.Success && def.Groups[1].Value=="def";
            if(s.Indent>0 && !function) continue;
            int first=s.First,last=s.Last;
            if(def.Success)
            {
                for(int k=j-1;k>=0 && stats[k].Indent==s.Indent && stats[k].Code.StartsWith('@');k--)
                    first=stats[k].First;
            }
            for(int k=j+1;k<stats.Length;k++)
            {
                if(stats[k].Indent<s.Indent || stats[k].Indent==s.Indent && !Follows.IsMatch(stats[k].Code)) break;
                last=stats[k].Last;
            }
            if(!def.Success && last-first<5) continue;
            string clean=string.Join('\n',masked[(first-1)..last]);
            string key=def.Success ? def.Groups[2].Value : Assigned.Match(s.Code) is { Success: true } assign ? assign.Groups[1].Value : "data";
            if(s.Indent==0)
            {
                string? why=category ?? Purpose(def.Success ? key : "",function ? Arguments(s.Code) : [],
                    string.Join('\n',lines[(first-1)..last]),clean);
                if(name.StartsWith("characters/",StringComparison.Ordinal)) why ??= "costume and cast";
                pieces.Add(new(key,first,last,why));
            }
            if(function) methods.Add(new(key,s.First,last,depth,Wrapped(clean)));
        }
    }
}
