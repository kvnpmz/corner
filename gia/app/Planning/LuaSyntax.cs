using System.Text;
using KeraLua;

namespace Gia;

/// Compile as text without running a module and keep declarations separate from strings and comments.
public static class LuaSyntax
{
    public static (string Clean,string Tokens,string[] Imports) Parse(string path)
    {
        byte[] bytes = Contracts.Read(path);
        var memory = new LuaMemory();
        using (var lua = new Lua(memory.Allocator,0))
        {
            memory.Limited = true;
            if (lua.LoadBuffer(bytes,"@"+Path.GetFileName(path),"t") != LuaStatus.OK)
                throw new InvalidDataException(lua.ToString(-1) ?? "invalid Lua");
        }
        GC.KeepAlive(memory);
        string text = new UTF8Encoding(false,true).GetString(bytes).ReplaceLineEndings("\n");
        var masked = text.ToCharArray();
        var tokens = new StringBuilder();
        var imports = new List<string>();
        bool afterRequire = false;
        void Token(string token)
        {
            if (tokens.Length > 0) tokens.Append(' ');
            tokens.Append(token);
            afterRequire = token == "require" || afterRequire && token == "(";
        }
        for (int i=0; i<text.Length;)
        {
            int start=i;
            if (char.IsWhiteSpace(text[i])) { i++; continue; }
            bool comment = text[i] == '-' && i+1 < text.Length && text[i+1] == '-';
            if (comment) i+=2;
            string? value = null;
            if (!comment && text[i] is '\'' or '"')
            {
                char quote = text[i++];
                while (i < text.Length && text[i] != quote) i += text[i] == '\\' ? 2 : 1;
                value = text[(start+1)..i];
                i++;
            }
            else if (i < text.Length && text[i] == '[')
            {
                int open=i+1;
                while (open < text.Length && text[open] == '=') open++;
                if (open < text.Length && text[open] == '[')
                {
                    string close = "]"+new string('=',open-i-1)+"]";
                    int end = text.IndexOf(close,open+1,StringComparison.Ordinal);
                    if (end < 0) throw new InvalidDataException("Unclosed Lua string");
                    value = text[(open+1)..end];
                    i = end+close.Length;
                }
            }
            if (comment && value == null)
                while (i < text.Length && text[i] != '\n') i++;
            if (comment || value != null)
            {
                if (!comment)
                {
                    if (afterRequire) imports.Add(value!);
                    Token("\""+value+"\"");
                }
                for (int p=start; p<i; p++) if (masked[p]!='\n') masked[p]=' ';
                continue;
            }
            if (char.IsAsciiLetterOrDigit(text[i]) || text[i] == '_')
                while (i < text.Length && (char.IsAsciiLetterOrDigit(text[i]) || text[i] == '_')) i++;
            else i++;
            Token(text[start..i]);
        }
        return (new string(masked),tokens.ToString(),imports.ToArray());
    }
}
