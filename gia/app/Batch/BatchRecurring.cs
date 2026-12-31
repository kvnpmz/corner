using System.Text.Json.Nodes;
using static Gia.BatchMath;

namespace Gia;

/// Check Rule 13 in episode order, then match the filmmaker's observations to the actual cut.
internal static class BatchRecurring
{
    const string Prefix="Rule 13 • ";
    static readonly Dictionary<string,Func<BatchFilm,bool>> Evidence=new()
    {
        ["coupe"]=_=>true,
        ["music"]=film=>film.Songs().Length>0,
        ["gunshot"]=film=>film.Shot
    };

    internal static bool Valid(string[] chosen) => chosen.Length>0 &&
        chosen.All(Evidence.ContainsKey) && chosen.Distinct().Count()==chosen.Length;

    internal static IEnumerable<string> Problems(int[] parts,JsonObject plan,Dictionary<int,JsonObject> saved,
        Context context,JsonObject[] others)
    {
        var shots=new Dictionary<int,bool>();
        foreach (int n in parts)
        {
            var field=(plan["part"+n] as JsonObject)?["recurring"];
            var chosen=field.IsString() ? Words(field.Str()) : [];
            if (!Valid(chosen))
                yield return $"Part {n}: Rule 13 needs recurring with one or more space-separated choices from coupe, music, gunshot.";
            shots[n]=chosen.Contains("gunshot");
        }
        bool Missing(int n)
        {
            if (shots.TryGetValue(n,out bool fired)) return !fired;
            var part=n.ToString();
            var other=others.LastOrDefault(b=>b.O("episodes").ContainsKey(part));
            if (other?.O("episodes").O(part)["finished"] is JsonObject cut && cut.S("sha256")!="")
            {
                var film=new BatchFilm(context,n);
                if (film.Movie!=null && Files.Sha(film.Movie)==cut.S("sha256"))
                    return cut["recurring"] is JsonArray seen ? !seen.Strings().Contains("gunshot") : !film.Shot;
            }
            return saved.TryGetValue(n,out var row) && row.O("film").S("sha256")!="" && !row.O("measured").B("gunshot");
        }
        foreach (int start in parts.SelectMany(n=>new[]{n-1,n}).Where(s=>s>0).Distinct().Order())
            if (Missing(start) && Missing(start+1))
                yield return $"Rule 13: Parts {start}–{start+1} need a visible, audible comic gunshot in at least one episode.";
    }

    internal static string Direction(string chosen) => chosen=="" ? "" :
        $"Rule 13 choices for this film: {chosen}. Aim for all three. Keep any assigned gunshot visible, audible, absurd, non-graphic, away from people and part of the joke. Record what made the cut as described in guides/FILMMAKING.md.";

    internal static string[] Review(Context context,int part,string sha,string chosen)
    {
        if (chosen=="") return [];
        var ctx=new Context(context.Home,["--project",context.Root,"batch"]) {Episode=part};
        Failure Issue(string why) => new($"Part {part}: Rule 13. {why}");
        var packet=BatchStore.Read(ctx.PathTo("films",part.ToString(),"out","checks",Packet.Record)).Obj().O("candidate");
        if (packet.S("sha256")!=sha) throw Issue("Review the current cut.");
        var film=new BatchFilm(ctx,part);
        var seen=new HashSet<string>();
        foreach (string line in Packet.Notes(ctx,sha).Split('\n').Where(l=>l.StartsWith(Prefix,StringComparison.Ordinal)))
        {
            var item=line[Prefix.Length..].Split('•',3,StringSplitOptions.TrimEntries);
            if (item.Length!=3 || !Evidence.TryGetValue(item[0],out var confirm) ||
                !int.TryParse(item[1],out int frame) || frame<0 || frame>=packet.I("frames") || Words(item[2]).Length<6)
                throw Issue("Give the element, a frame in this cut and a specific observation in notes.md. See FILMMAKING.md.");
            if (item[0]!="coupe" && (!Files.Regular(Path.Combine(ctx.Out,"audio","sources.json")) || !confirm(film)))
                throw Issue($"The current mix does not list the sound for {item[0]}.");
            seen.Add(item[0]);
        }
        if (Words(chosen).Contains("gunshot") && !seen.Contains("gunshot"))
            throw Issue("Check the assigned comic gunshot in picture and sound. A pistol alone does not count.");
        if (seen.Count==0) throw Issue("Record at least one element in notes.md under this movie's SHA-256. See FILMMAKING.md.");
        return seen.Order().ToArray();
    }
}
