using System.Text.Json;
using System.Text.Json.Nodes;

namespace Gia;

public static partial class Fitness
{
    private static bool Damaged(Exception error) => error is Failure or IOException or ArgumentException or InvalidOperationException
        or UnauthorizedAccessException or JsonException or FormatException;

    private static void Registry(Context ctx)
    {
        var receipt = Files.Load(Files.Inside(ctx.Out,"direction.json")).Obj();
        string scene = Files.Inside(ctx.Film,"scene.lua");
        string cues = Files.Inside(ctx.Out,"cues.json");
        var actors = Files.Load(cues).Obj().O("actors").Keys().Order(StringComparer.Ordinal);
        var expected = Data.Object(new { paint=1,cast=2,pose=2,build=3,dress=3 });
        if (!actors.SequenceEqual(receipt.A("actors").Strings()) || !JsonNode.DeepEquals(receipt["operations"],expected) ||
            !Files.Singular(scene) || receipt.O("inputs").S("scene.lua") != Files.Sha(scene) ||
            !Files.Singular(cues) || receipt.O("outputs").S("cues.json") != Files.Sha(cues))
            throw Failure.Refuse("Registry receipt stale");
    }

    public static JsonObject Inspect(Context ctx,int? n)
    {
        var findings = new List<Finding>();
        var pending = new HashSet<string> { "F6" };
        var sizes = new JsonObject();
        var counts = Data.Object(new { raw=0,authored=0,exclusions=Array.Empty<int>() });
        bool live = n != null && Directory.Exists(Contracts.Slot(ctx,n.Value));
        void Guide(string path,int limit)
        {
            string name = Path.GetFileName(path);
            if (!Files.Singular(path)) { findings.Add(new("F4","failure","missing "+name)); return; }
            long bytes = new FileInfo(path).Length;
            sizes[name] = bytes;
            if (bytes > limit) findings.Add(new("F4","warning",$"{name} {bytes} > {limit} bytes"));
        }
        Guide(Briefs.GuidePath(ctx,"FILMMAKING.md"),28000);
        if (live) Guide(Briefs.PathFor(ctx,n!.Value),10240);
        Guide(Briefs.GuidePath(ctx,"PLAN_NEXT.md"),4096);
        foreach (string problem in Catalog.Validate(ctx)) findings.Add(new("F4","failure",problem));
        if (live)
        {
            ctx.Episode = n;
            var source = Static(ctx,n!.Value);
            findings.AddRange(source.Findings);
            counts = source.Lines;
            bool prepared = File.Exists(Files.Inside(ctx.Out,"prepared.json"));
            try
            {
                Contracts.Validate(ctx,n.Value);
                if (prepared) _ = Verification.Sources(ctx);
                if (File.Exists(Files.Inside(ctx.Out,"candidate.mp4"))) _ = Verification.Proof(ctx);
            }
            catch (Exception error) when (Damaged(error)) { findings.Add(new("F7","failure",error.Message)); }
            if (File.Exists(Files.Inside(ctx.Out,"direction.json")))
            {
                try { Registry(ctx); }
                catch (Exception error) when (Damaged(error)) { findings.Add(new("F5","failure",error.Message)); }
            }
            else if (prepared) findings.Add(new("F5","failure","missing registry result"));
            else pending.Add("F5");
        }
        else pending.UnionWith(["F1","F2","F3","F5","F7"]);
        var checks = new JsonObject();
        for (int i=1; i<=7; i++)
        {
            string key = "F"+i;
            var issues = findings.Where(f => f.Key == key).Select(f => new { level=f.Level,message=f.Message }).ToArray();
            string state = issues.Length == 0 ? pending.Contains(key) ? "pending" : "pass" :
                issues.Any(row => row.level == "failure") ? "failure" : "warning";
            checks[key] = Data.Node(new { state,reasons=issues });
        }
        return Data.Object(new { checks,lines=counts,bytes=sizes,loc=counts.I("authored"),warnings=findings.Count(r => r.Level == "warning") });
    }
}
