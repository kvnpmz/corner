using System.Runtime.InteropServices;
using System.Text.Json.Nodes;
using static Gia.ReleaseFiles;
using static Gia.Repository;

namespace Gia;

/// Keep the release evidence verifiable after temporary work has moved aside.
public static class Durable
{
    static readonly HashSet<string> Separate = ["out/checks/delivery.json","card.md","out/checks/release/state.json"];

    static JsonObject Entry(string path,string storage,string name)
    {
        Insist(Files.Regular(path),"invalid durable file "+path);
        return Data.Object(new { path = name,storage,size = new FileInfo(path).Length,sha256 = Files.Sha(path) });
    }

    static bool Disposable(string path,string name,string master) =>
        name.StartsWith("out/work/",StringComparison.Ordinal) ||
        name.StartsWith("out/cache/",StringComparison.Ordinal) ||
        name.StartsWith("out/checks/poses/",StringComparison.Ordinal) && name.EndsWith(".glb",StringComparison.Ordinal) ||
        name.Split('/').Contains("__pycache__") ||
        name.StartsWith("out/versions/",StringComparison.Ordinal) && Files.Sha(path) == master;

    static IEnumerable<(string File,string Name,string Storage)> Contents(Context ctx,int n,string master)
    {
        var inputs = Ratchet.Read(Work(ctx,n,"direction.json")).O("inputs");
        string root = Part(ctx,n);
        Contracts.Unlinked(root);
        string movie = Path.GetRelativePath(root,Candidate(ctx,n));
        var files = Directory.EnumerateFiles(root,"*",SearchOption.AllDirectories).Order(StringComparer.Ordinal);
        foreach (string path in files)
        {
            string name = Path.GetRelativePath(root,path);
            if (name == movie || Separate.Contains(name) || name.StartsWith("out/checks/cli/",StringComparison.Ordinal) ||
                name.StartsWith("out/checks/release/logs/",StringComparison.Ordinal) ||
                name.StartsWith("out/release/",StringComparison.Ordinal) ||
                name.StartsWith("out/discard/",StringComparison.Ordinal)) continue;
            Insist(Files.Regular(path),"invalid durable file "+path);
            bool used = inputs.ContainsKey(name) || inputs.ContainsKey(Relative(ctx,path));
            string storage = !used && Disposable(path,name,master) ? "discarded" :
                name.StartsWith("out/checks/direction-inputs/",StringComparison.Ordinal) ? "input-store" : "archive";
            yield return (path,name,storage);
        }
    }

    /// Find unexpectedly large check folders before release.
    public static (string Name,long Size)[] Bulky(Context ctx,int n,string master) =>
        [..Contents(ctx,n,master).Where(row => row.Storage != "discarded" &&
            row.Name.StartsWith("out/checks/",StringComparison.Ordinal) && row.Name.Count(c => c == '/') > 2)
            .GroupBy(row => string.Join('/',row.Name.Split('/').Take(3)))
            .Select(group => (Name:group.Key,Size:group.Sum(row => new FileInfo(row.File).Length)))
            .Where(pair => pair.Size > 50L<<20).OrderByDescending(pair => pair.Size)];

    /// Check all destinations before publishing the first file.
    public static string? Homes(Context ctx,int n)
    {
        try
        {
            foreach (var place in new[] { ctx.PathTo("masters"),Work(ctx,n,"release"),Work(ctx,n,"discard") })
            {
                string near = place;
                while (!Path.Exists(near)) near = Path.GetDirectoryName(near)!;
                if (!Directory.Exists(near) || !Files.SameDevice(near,Part(ctx,n)))
                    return place+" has to be a plain folder on the same disk as the film";
            }
        }
        catch (Failure error) { return error.Message; }
        return null;
    }

    static JsonObject EnvironmentInfo(Context ctx)
    {
        var packages = new[] { typeof(KeraLua.Lua),typeof(SkiaSharp.SKImage),typeof(Silk.NET.OpenGL.GL),typeof(CsCheck.PCG) }
            .Select(type => type.Assembly.GetName()).ToDictionary(a => a.Name!,a => a.Version!.ToString());
        return Data.Object(new { dotnet = RuntimeInformation.FrameworkDescription,platform = RuntimeInformation.OSDescription,
            packages,ffmpeg = ProcessTool.Run("ffmpeg",["-version"],ctx.Root).Require("ffmpeg").Split('\n')[0] });
    }

    /// Bind immutable delivery evidence to the checks, master, approved sources and every kept file.
    public static JsonObject Prepare(Context ctx,int n,JsonObject record)
    {
        var proof = Ratchet.Read(Work(ctx,n,"checks/evidence-index.json"));
        var source = Ratchet.Read(Work(ctx,n,"direction.json"));
        string master = record.O("verified").S("master_sha256");
        var kept = new List<JsonObject>();
        var discarded = new List<JsonObject>();
        foreach (var (path,name,storage) in Contents(ctx,n,master))
            (storage == "discarded" ? discarded : kept).Add(Entry(path,storage,name));
        var sources = Inputs.Sources(ctx);
        foreach (var (name,meta) in source.O("recovery"))
        {
            if (meta.Obj().S("storage") != "git") continue;
            var path = sources.GetValueOrDefault(name) ?? throw Failure.Refuse("missing source "+name);
            var entry = Entry(path,"git",Relative(ctx,path));
            Insist(entry.S("sha256") == meta.Obj().S("sha256"),"source changed "+name);
            kept.Add(entry);
        }
        kept.Add(Entry(Candidate(ctx,n),"film",record.O("checks").S("file")));
        var contract = Contracts.Identity(n);
        var data = Data.Object(new
        {
            schema = 2,episode = n,contract,style = contract.S("style"),source = record.O("approval").S("commit"),master,
            captions = Files.Sha(Ratchet.Local(Work(ctx,n,"candidate.srt"))),approval = record["approval"],verified = record["verified"],
            checks = proof.A("passed").Strings().ToDictionary(k => k,_ => "pass"),
            environment = EnvironmentInfo(ctx),gpu = Ratchet.Read(Work(ctx,n,"checks/render.json"))["gpu"],
            files = kept,discarded,discard = Relative(ctx,Work(ctx,n,"discard")),working_index = "pre-cleanup only"
        });
        string text = Text(data), pathOut = Manifest(ctx,n);
        if (Path.Exists(pathOut))
            Insist(Files.Sha(Ratchet.Local(pathOut)) == Files.Digest(text),"delivery manifest changed");
        else Write(ctx,pathOut,text,readOnly:true);
        record["schema"] = 2;
        record["contract"] = contract;
        record["manifest_sha256"] = Files.Digest(text);
        return Verify(ctx,n,record,true);
    }

    /// Verify persisted files against their original paths and their actual blobs in the mapped source commit.
    public static JsonObject Verify(Context ctx,int n,JsonObject record,bool pre=false)
    {
        Insist(record.I("schema") == 2,"historical delivery has no durable manifest, see guides/history/README.md");
        string path = Ratchet.Local(Manifest(ctx,n));
        Insist(Files.Sha(path) == record.S("manifest_sha256"),"delivery manifest mismatch");
        var data = Ratchet.Read(path);
        Insist(record.I("episode") == n && data.I("episode") == n && data.I("schema") == 2 &&
            data.S("master") == record.O("verified").S("master_sha256") &&
            JsonNode.DeepEquals(data["approval"],record["approval"]) && JsonNode.DeepEquals(data["verified"],record["verified"]) &&
            data.S("source") == record.O("approval").S("commit") && JsonNode.DeepEquals(data["contract"],record["contract"]) &&
            JsonNode.DeepEquals(data["contract"],Contracts.Identity(n)) && data.O("checks").Count > 0 &&
            data.S("captions") == Files.Sha(Ratchet.Local(Work(ctx,n,"candidate.srt"))),"inconsistent archive");
        string commit = Source(ctx,data.S("source"));
        var seen = new HashSet<(string,string)>();
        bool film = false;
        foreach (var item in data.A("files").Select(Data.Obj))
        {
            string name = item.S("path"), storage = item.S("storage");
            Insist(seen.Add((storage,name)),"duplicate durable file "+name);
            if (storage == "git")
            {
                Local(ctx.Root,name);
                var (size,hash) = Blob(ctx,commit,name);
                Insist(size == item.N("size") && hash == item.S("sha256"),"source mismatch "+name);
                continue;
            }
            Insist(storage is "archive" or "input-store" or "film","unknown storage class");
            string file = Local(Part(ctx,n),name);
            if (storage == "film")
            {
                Insist(!film && name == record.O("checks").S("file") && name == Relative(ctx,Master(ctx,n)) &&
                    item.S("sha256") == data.S("master"),"inconsistent master");
                film = true;
                file = pre ? Candidate(ctx,n) : Master(ctx,n);
            }
            Insist(JsonNode.DeepEquals(item,Entry(file,storage,name)),"durable file mismatch "+name);
        }
        Insist(film,"missing master from delivery manifest");
        data["source"] = commit;
        return data;
    }

    /// Confirm the completed release and the delivered bytes independently of a full recovery audit.
    public static void Complete(Context ctx,int n)
    {
        if (Contracts.Released(ctx,n) != Contracts.Current) return;
        var record = Ratchet.Read(Master(ctx,n,".checks.json"));
        var last = Last(ctx,n);
        if (last != null || Directory.Exists(Part(ctx,n)))
        {
            Insist(last?.S("step") == "verified" && last.S("sha") == record.O("verified").S("master_sha256") &&
                last.S("manifest") == record.S("manifest_sha256") && Files.Regular(Finished(ctx,n)),
                "release archive is incomplete");
        }
        Ratchet.Baseline(ctx,n);
    }
}
