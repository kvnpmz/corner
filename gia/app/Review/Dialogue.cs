using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

/// Choose dialogue for review in spoken order and keep the same reasons in status, evidence and the packet.
public static partial class Dialogue
{
    [GeneratedRegex(@"^[A-Za-z_][A-Za-z_0-9-]*\z")]
    private static partial Regex LineId();

    [GeneratedRegex(@"[\w']+")]
    private static partial Regex Phrase();

    public static string Because(JsonObject row) => $"{row.S("id")} ({string.Join(", ",row.A("reasons").Strings())})";

    public static JsonObject[] Flagged(JsonObject report,int frames,IReadOnlyCollection<string>? keys=null)
    {
        if (report["lines"] is not JsonArray lines || report["inspect"] is not JsonArray inspect)
            throw Failure.Refuse("expected an audio review with line IDs");
        var flags = inspect.Strings().ToHashSet();
        List<JsonObject> selected = [];
        HashSet<string> ids = [];
        foreach (var node in lines)
        {
            if (node is not JsonObject row) throw Failure.Refuse("invalid speech row");
            if (!row["id"].IsString() || !LineId().IsMatch(row.S("id")) || !ids.Add(row.S("id")) ||
                !row["startSample"].IsInt() || !row["endSample"].IsInt() || row.I("startSample") < 0 ||
                row.I("startSample") >= row.I("endSample") || row.I("endSample") > frames*1600L || !row["text"].IsString())
                throw Failure.Refuse("need a current audio review with unique lines and valid sample bounds");
            string id = row.S("id");
            List<string> reasons = [];
            if (flags.Contains(id))
            {
                if (!row.B("wordsMatch")) reasons.Add("transcript differs");
                if (row.N("correlation",1) < .9) reasons.Add("low take correlation");
                if (reasons.Count == 0) reasons.Add("inspect");
            }
            if (row.N("internalQuietMs") >= 350) reasons.Add($"{row["internalQuietMs"]} ms internal pause");
            if (keys?.Count > 0 ? keys.Contains(id) : reasons.Count > 0)
                selected.Add(row.Merge(Data.Object(new {reasons})));
        }
        if (flags.Except(ids).Any()) throw Failure.Refuse("audio review names a missing line");
        if (keys != null && keys.Except(ids).Any())
        {
            string found = string.Join(", ",ids.Order(StringComparer.Ordinal));
            throw Failure.Usage("choose a line from "+found[..Math.Min(160,found.Length)]);
        }
        return selected.ToArray();
    }

    /// Return the smallest pair of phrases spanning the differing words, including a neighbour for an insertion.
    public static (string Caption,string Heard)? Differing(string caption,string heard)
    {
        static string[] Split(string s) => Phrase().Matches(s.Replace('’','\'')).Select(m => m.Value).ToArray();
        static string[] Fold(string[] words) => words.Select(w => w.ToLowerInvariant()).ToArray();
        var a = Split(caption);
        var b = Split(heard);
        int i = 0,k = 0,j = a.Length,m = b.Length;
        foreach (var (x,y,count) in Words.Matches(Fold(a),Fold(b)).OrderBy(p => p.Written))
            if (x == i && y == k) { i += count; k += count; }
            else if (x+count == a.Length && y+count == b.Length) { j=x; m=y; }
        if (i == j && k == m) return null;
        if (i == j || k == m)
        {
            if (Math.Min(i,k)>0) { i--; k--; }
            else { j=Math.Min(j+1,a.Length); m=Math.Min(m+1,b.Length); }
        }
        return i < j && k < m ? (string.Join(' ',a[i..j]),string.Join(' ',b[k..m])) : null;
    }
}
