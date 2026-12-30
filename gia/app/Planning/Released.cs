using System.Text.Json;
using System.Text.Json.Nodes;

namespace Gia;

public static partial class Contracts
{
    public const string Bridge = "40ccc192822edff24d5926ed3a064a5f2addb1c5882992f848ece7a514c9f40d";

    /// Prefer this project's master, even when the same number was already released in the earlier series.
    public static string Master(Context ctx,int n)
    {
        if (n <= 0) throw Failure.Usage("Choose a positive film number");
        string local = ctx.PathTo("masters",$"part{n}.mp4");
        string history = ctx.Settings.Text("paths.corner");
        if (n <= 56 && history.Length > 0 && !Path.Exists(local) && !Path.Exists(ctx.PathTo("masters",$"part{n}.md")) &&
            !Path.Exists(ctx.PathTo("masters",$"part{n}.checks.json")))
            return Files.Inside(history,"films",$"part{n}.mp4");
        return local;
    }

    internal static string Original(Context ctx,int n)
    {
        var top=ctx.Settings.Text("paths.corner");
        if (n is <1 or >56 || top.Length==0) throw Failure.Refuse($"No earlier series for Part {n}");
        return Files.Inside(top,"films",$"part{n}.mp4");
    }

    /// Verify the release contract or the pinned measurements of an older film.
    public static string Released(Context ctx,int n) => ReleaseLayout(ctx,n,Master(ctx,n));

    internal static string ReleaseLayout(Context ctx,int n,string film)
    {
        try
        {
            bool original = film != ctx.PathTo("masters",$"part{n}.mp4");
            string folder = Path.GetDirectoryName(film)!;
            string checks = Files.Inside(folder,$"part{n}.checks.json");
            string card = Files.Inside(folder,$"part{n}.md");
            var options = new JsonDocumentOptions { AllowDuplicateProperties=false };
            JsonObject Load(string path) => JsonNode.Parse(Read(path),documentOptions:options).Obj();
            var record = File.Exists(checks) ? Load(checks) : new JsonObject();
            if (record.ContainsKey("contract") || record.ContainsKey("schema"))
            {
                Insist(record["schema"].IsInt() && record.I("schema") == 2 &&
                    JsonNode.DeepEquals(record["contract"],Identity(n,original)) &&
                    record.O("contract")["episode"].IsInt() && record.O("contract")["schema"].IsInt(),
                    "Unsupported release, use its source checkout");
                return original ? "directed-v1" : Current;
            }
            string root = original ? ctx.Settings.Text("paths.corner") : ctx.Root;
            var inventory = Load(Files.Inside(root,"history","index.json"));
            var matches = inventory.A("parts").Select(Data.Obj).Where(row => row.I("part") == n).ToArray();
            Insist(matches.Length == 1,"Unknown release, inspect its source checkout");
            var row = matches[0];
            foreach (var (key,path) in new[] { ("master",film),("card",card),("checks",checks) })
                if (row[key] != null)
                    Insist(Files.Regular(path) && Files.Sha(path) == row.O(key).S("sha256"),$"Historical {key} changed for Part {n}");
            if (row.S("layout") == "directed-unstamped")
                Insist(row.O("master").S("sha256") == Bridge && row["source"].Str() == record.O("approval")["commit"].Str() &&
                    record.O("verified").S("master_sha256") == Bridge && record.O("approval").S("approved_sha256") == Bridge,
                    "Unverified historical bridge");
            return row["layout"].Str();
        }
        catch (Exception error) when (error is IOException or JsonException or ArgumentException or InvalidOperationException or Failure { Code:not 3 })
        {
            throw Failure.Refuse($"Part {n} has an incomplete release record. {error.Message}");
        }
    }
}
