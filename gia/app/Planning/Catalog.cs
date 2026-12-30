using System.Text.RegularExpressions;

namespace Gia;

public static partial class Catalog
{
    public static readonly IReadOnlySet<string> Idle = (
        "a an and any are as at be by can do does for from has have he her him his how i if in into is it its like make me my of on one or "+
        "she so some someone something that the their them there they this to up use using want was what when where which who why with you your")
        .Split(' ').ToHashSet(StringComparer.Ordinal);

    public static string[] Words(string text) => Regex.Matches(
        Regex.Replace(text,@"(?<=[a-z])(?=[A-Z])"," ").ToLowerInvariant(),@"[a-z]+|\d+").Select(m => m.Value).ToArray();

    public static string Singular(string word)
    {
        for (int i = 0; i < 2; i++)
        {
            if (!word.EndsWith('s') && !word.EndsWith("ied",StringComparison.Ordinal) && !word.EndsWith('\n')) break;
            word = Regex.Replace(Regex.Replace(word,@"(?<=\w{2})ie[sd]$","y"),@"(?<=[sxzh])es$|(?<!s)s$","");
        }
        return word;
    }

    /// Group inflections and related terms such as walks, walking and walker.
    public static string Stem(string word) => Regex.Replace(
        Regex.Replace(Singular(word),@"(?<=\w{3})(ion|ing|ed|er|e)$",""),@"([bdgkmnprt])\1$","$1");

    /// Give the director the original cue IDs and ready-to-adapt Lua for each named grip.
    public static (string Title,string Line)[] Holds(Context ctx)
    {
        using var state = new FilmLua(ctx.House,ctx.House);
        return state.Read("holds").Arr().Select(Data.Obj).Select(item =>
        {
            string title = item.S("title");
            string source = item.S("source");
            string code = FilmLua.Literal(Data.Node(new { props=item.O("props"),actions=item.A("actions") }));
            return (title,title+" • house/holds.lua • "+source+" • "+Regex.Replace(code,@"\s+"," "));
        }).ToArray();
    }
}
