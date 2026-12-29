using System.Text.RegularExpressions;

namespace Gia;

internal sealed partial class Symbols
{
    static readonly Regex LuaBlock=new(@"\b(function|if|do|repeat|end|until)\b",RegexOptions.Compiled);
    static readonly Regex LuaName=new(@"\Gfunction\s*([\w.:]*)\s*\(([^)]*)\)",RegexOptions.Compiled);
    static readonly Regex Assignment=new(@"([\w.:]+)\s*=\s*$",RegexOptions.Compiled);
    static readonly Regex Require=new("""\brequire\s*\(?\s*['"]([\w.]+)['"]""",RegexOptions.Compiled);

    /// Match named functions, table methods and module assignments after Lua validates their syntax.
    void Lua(string clean,bool calls)
    {
        var rows=Rows(clean);
        var lineStarts=new List<int>{0};
        for(int i=0;i<clean.Length;i++) if(clean[i]=='\n') lineStarts.Add(i+1);
        int Number(int pos)
        {
            int at=lineStarts.BinarySearch(pos);
            return at<0 ? ~at : at+1;
        }
        var declarations=new HashSet<(int,int)>();
        var blocks=new Stack<int>();
        var functions=new Stack<int>();
        foreach(Match match in LuaBlock.Matches(clean))
        {
            if (match.Value=="function")
            {
                var open=LuaName.Match(clean,match.Index);
                int line=Number(match.Index);
                string before=clean[lineStarts[line-1]..match.Index];
                var assignment=Assignment.Match(before);
                var group=open.Groups[1];
                string key=group.Value.Length>0 ? group.Value : assignment.Groups[1].Value;
                int index=-1;
                if(key.Length>0)
                {
                    bool local=Regex.IsMatch(before,@"\blocal\s+(?:[\w.]+\s*=\s*)?$");
                    key=key.Replace(':','.');
                    if (functions.TryPeek(out int owner) && owner>=0) key=Items[owner].Name+"."+key;
                    string parameters=One(open.Groups[2].Value);
                    if(calls) foreach (string parameter in parameters.Split(',',StringSplitOptions.TrimEntries)) Parameters.Add(parameter);
                    if(group.Length>0)
                    {
                        int at=Number(group.Index);
                        declarations.Add((at,group.Index-lineStarts[at-1]));
                    }
                    index=Items.Count;
                    Items.Add(new(key,$"{key}({parameters})",line,line,Documentation(line,"---"),!local,functions.Count>0));
                }
                blocks.Push(index);
                functions.Push(index);
            }
            else if(match.Value is "end" or "until")
            {
                if (!blocks.TryPop(out int index) || index==-2) continue;
                functions.Pop();
                if(index>=0) Items[index]=Items[index] with { Last=Number(match.Index) };
            }
            else blocks.Push(-2);
        }
        About=Lines.Length>0 && Lines[0].StartsWith("---",StringComparison.Ordinal) ? Lines[0][3..].Trim() : "";
        for (int i=0;i<Lines.Length;i++)
        foreach (Match find in Require.Matches(Lines[i]))
        {
            if (!rows[i].AsSpan(find.Index).StartsWith("require",StringComparison.Ordinal)) continue;
            string? name=Assignment.Match(rows[i][..find.Index]).Groups[1].Value;
            Imports.Add(new(i+1,Lines[i].Trim(),find.Groups[1].Value,name.Length==0 ? null : name));
        }
        if (calls) TextCalls(rows,(line,col)=>declarations.Contains((line,col)));
    }
}
