using System.Text.RegularExpressions;

namespace Gia;

internal sealed partial class Symbols
{
    static readonly Regex PythonDefinition=new(@"^(\s*)(?:(async )?def |(class ))(\w+)",RegexOptions.Compiled);
    static readonly Regex PythonImport=new(@"^\s*(?:from\s+([\w.]+)\s+)?import\s+(.+)$",RegexOptions.Compiled);

    static string PythonDoc(string text)
    {
        var found=Regex.Match(text,"^\\s*[ru]?(\"\"\"|'''|\"|')(.*?)\\1",RegexOptions.Singleline);
        return One(found.Groups[2].Value.Trim().Split("\n\n").First());
    }

    static string[] MaskPython(string source)
    {
        var clean=source.ToCharArray();
        for(int i=0;i<source.Length;)
        {
            if(source[i]=='#')
            {
                while (i<source.Length && source[i]!='\n') clean[i++]=' ';
                continue;
            }
            if (source[i] is not ('"' or '\'')) { i++; continue; }
            int begin=i;
            char quote=source[i];
            int mark=i+2<source.Length && source[i+1]==quote && source[i+2]==quote ? 3 : 1;
            i+=mark;
            while (i<source.Length)
            {
                if(source[i]=='\\') { i=Math.Min(i+2,source.Length); continue; }
                if(source[i]==quote && (mark==1 || i+2<source.Length && source[i+1]==quote && source[i+2]==quote))
                { i+=mark; break; }
                i++;
            }
            for(int at=begin;at<i;at++) if(clean[at]!='\n') clean[at]=' ';
        }
        return Rows(new string(clean));
    }

    /// Describe a historic Python source without an interpreter or any module imports.
    void Python(string source,bool calls)
    {
        var clean=MaskPython(source);
        var declared=new HashSet<(int,int)>();
        var stack=new Stack<(int Indent,int Index)>();
        About=PythonDoc(source);
        void Close(int last)
        {
            int index=stack.Pop().Index;
            while (last>Items[index].Line && string.IsNullOrWhiteSpace(Lines[last-1])) last--;
            Items[index]=Items[index] with { Last=last };
        }
        for(int i=0;i<clean.Length;i++)
        {
            string code=clean[i];
            if (string.IsNullOrWhiteSpace(code)) continue;
            int indent=code.Length-code.TrimStart().Length;
            while(stack.Count>0 && indent<=stack.Peek().Indent) Close(i);
            var match=PythonDefinition.Match(code);
            if(match.Success)
            {
                string leaf=match.Groups[4].Value;
                declared.Add((i+1,match.Groups[4].Index));
                string name=stack.Count>0 ? Items[stack.Peek().Index].Name+"."+leaf : leaf;
                bool type=match.Groups[3].Success;
                int first=i;
                while(first>0 && clean[first-1].TrimStart().StartsWith('@')) first--;
                int through=i;
                int balance=code.Count(c=>c=='(')-code.Count(c=>c==')');
                while(balance>0 && through+1<clean.Length)
                {
                    through++;
                    balance+=clean[through].Count(c=>c=='(')-clean[through].Count(c=>c==')');
                }
                string line=One(string.Join(' ',Lines[i..(through+1)]));
                int begin=line.IndexOf('('),finish=line.LastIndexOf(')');
                string args=begin>=0 && finish>begin ? line[(begin+1)..finish].Trim() : "";
                if(calls) foreach (string part in args.Split(',',StringSplitOptions.TrimEntries))
                    Parameters.Add(part.Split(':','=')[0].Trim());
                string signature=type ? "class "+name : match.Groups[2].Value+name+"("+args+")";
                string doc=through+1<Lines.Length ? PythonDoc(string.Join("\n",Lines[(through+1)..Math.Min(through+20,Lines.Length)])) : "";
                bool nested=stack.Any(s=>!Items[s.Index].Type);
                stack.Push((indent,Items.Count));
                Items.Add(new(name,signature,i+1,through+1,doc,!leaf.StartsWith('_'),nested,type,first+1));
                i=through;
                continue;
            }
            if (indent==0 && Regex.Match(code,@"^([A-Z][A-Z0-9_]+)\s*(?::[^=]*)?=") is { Success:true } constant)
            {
                string key=constant.Groups[1].Value;
                string[] labels=Regex.Matches(Lines[i],"""['"](\w+)['"]\s*:""").Select(m=>m.Groups[1].Value).ToArray();
                string printed=labels.Length>0 ? key+": "+string.Join(' ',labels) : Lines[i].Length<80 ? One(Lines[i]) : key;
                Items.Add(new(key,printed,i+1,i+1));
            }
            var import=PythonImport.Match(code);
            if(import.Success)
            {
                string from=import.Groups[1].Value;
                foreach (string item in import.Groups[2].Value.Trim(' ','(',')').Split(',',StringSplitOptions.TrimEntries|StringSplitOptions.RemoveEmptyEntries))
                {
                    string[] words=Regex.Split(item,@"\s+as\s+");
                    Imports.Add(new(i+1,One(code),from.Length>0 ? from : words[0],words.Length>1 ? words[1] : null,
                        from.Length>0 ? words[0] : null));
                }
            }
            if(!calls) continue;
            foreach(Match getter in Regex.Matches(Lines[i],"""getattr\(([\w.]+),\s*["'](\w+)["']\)\s*\("""))
                if(code.AsSpan(getter.Index).StartsWith("getattr",StringComparison.Ordinal))
                    Calls.Add(new(i+1,getter.Index,getter.Groups[1].Value+"."+getter.Groups[2].Value,
                        stack.Count==0 ? "<module>" : Items[stack.Peek().Index].Name));
        }
        while(stack.Count>0) Close(Lines.Length);
        if(calls) TextCalls(clean,(line,col)=>declared.Contains((line,col)));
    }
}
