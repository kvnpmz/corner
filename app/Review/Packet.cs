using System.Text;
using System.Text.Json.Nodes;

namespace Gia;

/// Bind the measured page to one checked movie and keep the filmmaker's own notes under that movie's heading.
public static partial class Packet
{
    public const string Page = "review-packet.md", Record = "review-packet.json", Heading = "## Candidate ";
    static string Index(Context ctx) => ReviewFiles.Check(ctx,"evidence-index.json");
    static string Written(Context ctx) => Files.Inside(ctx.Film,"notes.md");
    static string Rel(Context ctx,string path) => Path.GetRelativePath(ctx.Root,path);
    static string Candidate(Context ctx) => Cut.At(ctx,"candidate").MoviePath;

    public static string Notes(Context ctx,string sha)
    {
        string file = Written(ctx);
        if (!Files.Regular(file)) return "";
        var groups = new List<string>();
        var words = new StringBuilder();
        bool matching = false;
        foreach (string line in File.ReadLines(file))
        {
            if (line.StartsWith(Heading,StringComparison.Ordinal))
            {
                if (matching) groups.Add(words.ToString().Trim());
                words.Clear();
                matching = line[Heading.Length..].Trim() == sha;
            }
            else if (matching) words.Append(line).Append('\n');
        }
        if (matching) groups.Add(words.ToString().Trim());
        return string.Join('\n',groups.Where(s => s.Length > 0));
    }

    static void Writable(Context ctx,int n)
    {
        Contracts.Guard(ctx,n);
        if (ReviewFiles.Released(ctx)) throw Failure.Refuse("The review belongs to a release already in progress.");
    }

    public static void OpenNotes(Context ctx,string sha)
    {
        if (sha.Length != 64 || !sha.All(char.IsAsciiHexDigit)) throw Failure.Refuse("Expected an exact movie SHA-256.");
        Writable(ctx,ctx.Episode!.Value);
        using var claim = Locks.Take(ctx,"notes-"+ctx.Episode,wait:-1);
        string path = Written(ctx);
        if (Path.Exists(path) && !Files.Singular(path)) throw Failure.Refuse("Notes must be a local file.");
        string text = File.Exists(path) ? File.ReadAllText(path) : "";
        if (text.ReplaceLineEndings("\n").Split('\n').Contains(Heading+sha)) return;
        string separator = text.Length == 0 ? "" : text.EndsWith('\n') ? "\n" : "\n\n";
        File.AppendAllText(path,separator+Heading+sha+"\n");
        Files.Own(path,ctx.Film);
    }

    static JsonObject Evidence(Context ctx)
    {
        string path = Ratchet.Local(Index(ctx));
        return Data.Object(new {path=Rel(ctx,path),sha256=Files.Sha(path)});
    }

    public static JsonObject? Saved(Context ctx,int n,string sha)
    {
        try
        {
            if (n != ctx.Episode) return null;
            var data = Ratchet.Read(ReviewFiles.Check(ctx,Record));
            string page = Ratchet.Local(ReviewFiles.Check(ctx,Page));
            if (data.I("episode") == n && data.O("candidate").S("sha256") == sha &&
                Evidence(ctx).All(p => JsonNode.DeepEquals(data.O("evidence")[p.Key],p.Value)) &&
                File.ReadAllBytes(page).AsSpan().SequenceEqual(Encoding.UTF8.GetBytes(Render(data))))
                return data;
        }
        catch (Exception e) when (ReviewFiles.Missing(e) || e is KeyNotFoundException or IndexOutOfRangeException) {}
        return null;
    }

    public static (string Key,string Message)[] Problems(Context ctx,int n,string sha)
    {
        var found = new List<(string,string)>();
        string[] wrong = Card.Problems(ctx,n);
        if (wrong.Length > 0) found.Add(("card-unfinished",$"films/{n}/card.md needs its story facts: "+string.Join(". ",wrong)));
        if (Notes(ctx,sha).Length == 0) found.Add(("notes-missing",$"films/{n}/notes.md has nothing under \"{Heading}{sha}\""));
        if (Saved(ctx,n,sha) == null) found.Add(("packet-stale",$"films/{n}/out/checks/{Page} does not describe this movie and its evidence"));
        return found.ToArray();
    }

    public static JsonObject Insist(Context ctx,int n,string sha)
    {
        var found = Problems(ctx,n,sha);
        if (found.Length > 0)
            throw Failure.Refuse("not ready for the owner: "+string.Join(". ",found.Select(p => p.Message)),$"gia evidence {n} --packet");
        return Saved(ctx,n,sha) ?? throw Failure.Refuse("Review changed during inspection.");
    }

    static void Store(Context ctx,JsonObject data)
    {
        Writable(ctx,data.I("episode"));
        if (Files.Sha(Candidate(ctx)) != data.O("candidate").S("sha256") ||
            !Evidence(ctx).All(p => JsonNode.DeepEquals(data.O("evidence")[p.Key],p.Value)))
            throw Failure.Refuse("The movie or its evidence changed during review. Try again.");
        Directed.Publish(ReviewFiles.Check(ctx,"."),new Dictionary<string,byte[]>()
        {
            [Page] = Encoding.UTF8.GetBytes(Render(data)),
            [Record] = Encoding.UTF8.GetBytes(data.ToJsonString(Files.Pretty)+"\n")
        });
        foreach (string file in new[] {Page,Record}) Files.Own(ReviewFiles.Check(ctx,file),ctx.Film);
    }

    static JsonObject ListeningRecord(Context ctx,string sha)
    {
        var lines = Ratchet.Read(ReviewFiles.Check(ctx,"audio-review.json"))["lines"].Arr().Select(r => r.Obj().S("id"));
        var (rows,never) = Hearing.About(ctx,sha,lines,Hearing.Sound(Candidate(ctx)));
        return Data.Object(new {never,answers=rows.Select(row => Hearing.Describe(row,sha))});
    }

    /// Update only the listener's account while the original evidence and the approved bytes stay untouched.
    public static void Refresh(Context ctx)
    {
        int n = ctx.Episode!.Value;
        using var claim = Locks.Take(ctx,"packet-"+n,wait:-1);
        if (!Files.Regular(Candidate(ctx)) || ReviewFiles.Released(ctx)) return;
        string sha = Files.Sha(Candidate(ctx));
        var data = Saved(ctx,n,sha);
        if (data == null) return;
        data["listening"] = ListeningRecord(ctx,sha);
        Store(ctx,data);
    }
}
