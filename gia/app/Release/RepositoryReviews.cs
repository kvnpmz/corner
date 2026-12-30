using System.Text.Json;
using System.Text.Json.Nodes;

namespace Gia;

public static partial class Repository
{
    /// Report the checks a released film added without running or installing its old commands.
    public static string[] ExtraReviews(Context ctx,int n)
    {
        string layout = Contracts.Released(ctx,n);
        if (layout == Contracts.Current)
        {
            string installation = Contracts.Installation(ctx,n);
            var record = Ratchet.Read(installation);
            Insist(JsonNode.DeepEquals(Ratchet.Read(Contracts.Contract(ctx,n)),Contracts.Identity(n)) &&
                record.I("episode") == n && record.S("contract") == layout,"archived stamp mismatch");
            var delivery = Ratchet.Read(ctx.PathTo("masters",$"part{n}.checks.json"));
            var proof = Durable.Verify(ctx,n,delivery);
            var archived = new Context(ctx.Home,["--project",ctx.Root]) { Episode = n };
            return [..proof.O("checks").Keys().Where(s => s.StartsWith("review-",StringComparison.Ordinal))
                .Select(s => s[7..]).Where(name => !Contracts.Reviews.Contains(name))
                .Union(Verification.Extra(archived).Select(review => review.Name))];
        }
        Insist(layout is "directed-v1" or "directed-unstamped","read-only layout, inspect the historical record");
        string folder = Files.Inside(ctx.Settings.Text("paths.archive"),$"part{n}");
        string Source(string key) => Ratchet.Local(Files.Inside(folder,key));
        if (layout == "directed-unstamped")
        {
            var inputs = Ratchet.Read(Source("direction.json")).O("inputs");
            foreach (string name in new[] { "release.toml","run","build.sh","storage.py","verify-inputs.toml" })
                Insist(Files.Sha(Source(name)) == inputs.S("next/"+name),name == "release.toml" ?
                    "archived wiring changed" : $"changed bridge {name}");
        }
        else
        {
            var stamp = new JsonObject();
            foreach (string line in File.ReadLines(Source("contract.toml")).Select(s => s.Trim()).Where(s => s.Length > 0))
            {
                string[] pair = line.Split('=',2,StringSplitOptions.TrimEntries);
                Insist(pair.Length == 2 && !stamp.ContainsKey(pair[0]),"archived stamp mismatch");
                stamp[pair[0]] = JsonNode.Parse(pair[1]);
            }
            Insist(JsonNode.DeepEquals(stamp,Contracts.Identity(n,true)),"archived stamp mismatch");
        }
        var extra = new List<string>();
        bool review = false;
        foreach (string line in File.ReadLines(Source("release.toml")).Select(s => s.Trim()))
        {
            if (line.StartsWith('[')) review = line == "[[verify.reviews]]";
            var fields = line.Split('=',2,StringSplitOptions.TrimEntries);
            if (!review || fields.Length != 2 || fields[0] != "name") continue;
            string name = JsonSerializer.Deserialize<string>(fields[1]) ?? throw Failure.Refuse("invalid review name");
            if (!Contracts.Reviews.Contains(name)) extra.Add(name);
        }
        return extra.ToArray();
    }
}
