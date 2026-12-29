using System.Globalization;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace Gia;

/// Read dotted groups, scalar fields and lists from a session registry or batch plan.
internal sealed class SessionRegistry(string source,string filename="sessions.toml")
{
    int index;
    char Current => index<source.Length ? source[index] : '\0';
    Failure Invalid(string reason) => new($"{filename} line {source.AsSpan(0,index).Count('\n')+1}: {reason}");

    void Space(bool lines=false)
    {
        while (index<source.Length)
        {
            if (Current is ' ' or '\t' or '\r' || lines && Current=='\n') index++;
            else if (Current=='#') { while (index<source.Length && Current!='\n') index++; }
            else return;
        }
    }

    bool Take(char c)
    {
        if (Current!=c) return false;
        index++;
        return true;
    }

    void Need(char c)
    {
        if (!Take(c)) throw Invalid($"expected '{c}'");
    }

    string String()
    {
        int start=index;
        char quote=source[index++];
        while (index<source.Length)
        {
            if (Current=='\n') break;
            if (Take(quote))
            {
                if (quote=='\'') return source[(start+1)..(index-1)];
                try { return JsonSerializer.Deserialize<string>(source[start..index])!; }
                catch (JsonException) { throw Invalid("invalid string escape"); }
            }
            if (quote=='"' && Take('\\') && index==source.Length) break;
            index++;
        }
        throw Invalid("unfinished string");
    }

    string[] Key()
    {
        List<string> parts=[];
        do
        {
            Space();
            if (Current is '"' or '\'') parts.Add(String());
            else
            {
                int start=index;
                while (char.IsAsciiLetterOrDigit(Current) || Current is '_' or '-') index++;
                if (start==index) throw Invalid("expected a key");
                parts.Add(source[start..index]);
            }
            Space();
        } while (Take('.'));
        return [..parts];
    }

    JsonObject Table(JsonObject root,ReadOnlySpan<string> path)
    {
        foreach (string key in path)
        {
            if (!root.ContainsKey(key)) root[key]=new JsonObject();
            root=root[key] as JsonObject ?? throw Invalid($"'{key}' is already a value");
        }
        return root;
    }

    void Pair(JsonObject root,int depth)
    {
        var keys=Key();
        Need('=');
        var table=Table(root,keys.AsSpan(0,keys.Length-1));
        if (!table.TryAdd(keys[^1],Value(depth))) throw Invalid($"duplicate key '{keys[^1]}'");
    }

    JsonNode Value(int depth)
    {
        if (depth>32) throw Invalid("too many levels");
        Space();
        if (Current is '"' or '\'') return JsonValue.Create(String());
        if (Take('['))
        {
            var array=new JsonArray();
            Space(true);
            while (!Take(']'))
            {
                array.Add(Value(depth+1));
                Space(true);
                if (Take(']')) break;
                Need(',');
                Space(true);
            }
            return array;
        }
        if (Take('{'))
        {
            var table=new JsonObject();
            Space();
            while (!Take('}'))
            {
                Pair(table,depth+1);
                Space();
                if (Take('}')) break;
                Need(',');
            }
            return table;
        }
        int start=index;
        while (Current!='\0' && !char.IsWhiteSpace(Current) && Current is not (',' or ']' or '}' or '#')) index++;
        string token=source[start..index].Replace("_","");
        if (token is "true" or "false") return JsonValue.Create(token=="true");
        if (long.TryParse(token,NumberStyles.Integer,CultureInfo.InvariantCulture,out long whole)) return JsonValue.Create(whole);
        if (double.TryParse(token,NumberStyles.Float,CultureInfo.InvariantCulture,out double number) && double.IsFinite(number))
            return JsonValue.Create(number);
        throw Invalid("quote text or supply a number, array or table");
    }

    public JsonObject Parse(bool includeEpisodes=true)
    {
        var result=new JsonObject();
        var defined=new HashSet<string>();
        var table=result;
        Space(true);
        while (index<source.Length)
        {
            if (Take('['))
            {
                var path=Key();
                Need(']');
                if (!defined.Add(string.Join('\0',path))) throw Invalid("duplicate table");
                table=Table(result,path);
            }
            else Pair(table,0);
            Space();
            if (index<source.Length) Need('\n');
            Space(true);
        }
        if (includeEpisodes) result["episodes"]??=new JsonObject();
        return result;
    }
}
