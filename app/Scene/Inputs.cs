using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

/// Bind a performance to its sources and keep independent copies of inputs that Git does not hold.
public static partial class Inputs
{
    static HashSet<string> Tracked(Context ctx)
    {
        var git = ctx.PathTo(".git");
        if (!Directory.Exists(git)) return [];
        var read = Repository.Run(ctx,["ls-tree","-r","--name-only","-z","HEAD"]);
        if (read.Code != 0)
        {
            Require(read.Stderr.Contains("Not a valid object name HEAD",StringComparison.OrdinalIgnoreCase) ||
                read.Stderr.Contains("bad revision 'HEAD'",StringComparison.Ordinal),"git","cannot read the local source tree");
            return [];
        }
        return read.Stdout.Split('\0',StringSplitOptions.RemoveEmptyEntries).ToHashSet(StringComparer.Ordinal);
    }

    public static SortedDictionary<string,string> Sources(Context ctx)
    {
        var paths = new SortedDictionary<string,string>(StringComparer.Ordinal);
        foreach (var (name,path) in RenderCut.Engine(ctx)) paths.Add(name,path);
        foreach (string path in Directory.EnumerateFiles(ctx.Film).Where(p => Path.GetExtension(p) is ".lua" or ".glsl"))
            paths.Add(Path.GetFileName(path),Files.Inside(ctx.Film,path));
        foreach (var name in new[] { "script.md","out/approved.json","out/take-decisions.json","out/saved-times.json",
                                      "out/checks/night/options.json","out/contract.json","out/installation.json" })
        {
            var path = Files.Inside(ctx.Film,name);
            if (File.Exists(path)) paths[name] = path;
        }
        foreach (string path in RenderCut.Tree(Files.Inside(ctx.Film,"media")))
            paths[Path.GetRelativePath(ctx.Film,path)] = path;
        foreach (string path in RenderCut.Tree(Files.Inside(ctx.Home,"library/music")))
            paths[Path.GetRelativePath(ctx.Home,path)] = path;
        if (paths.TryGetValue("out/approved.json",out var locked))
        {
            var selections = Files.Load(locked).Obj();
            foreach (var (line,selection) in selections)
            {
                var row = selection.Arr();
                Require(row.Count == 3 && row[1].IsString(),line,"restore the [take,path,sha256] lock");
                string name = row[1].Str();
                Require(Path.GetDirectoryName(name) == "library/vo/cache" && Path.GetExtension(name) == ".wav",
                    line,"use a recording from the take library");
                paths[name] = Voicebank.Locate(ctx,name);
            }
            foreach (string original in Voicebank.RepairSources(ctx,selections)) paths[original] = Voicebank.Locate(ctx,original);
        }
        foreach (string key in VideoCheck.Dependencies(ctx).Keys())
        {
            var path = Files.Inside(ctx.Film,ctx.PathTo(key));
            string local = Path.GetRelativePath(ctx.Film,path);
            Require(!local.Split('/').Any(p => p.StartsWith('.')) && (!local.StartsWith("out/",StringComparison.Ordinal) ||
                local.StartsWith("out/work/",StringComparison.Ordinal)),
                key,"declare an authored input or a file under out/work");
            paths[local] = path;
        }
        return paths;
    }

    public static JsonObject Fingerprint(Context ctx)
    {
        var data = new JsonObject();
        foreach (var (name,path) in Sources(ctx))
        {
            Require(Files.Regular(path),name,"restore this input as a regular file");
            data[name] = Files.Sha(path);
        }
        return data;
    }

    public static (string[] Saved,JsonObject Recovery) Manifest(Context ctx,JsonObject hashes)
    {
        var tracked = Tracked(ctx);
        var saved = new List<string>();
        var manifest = new JsonObject();
        var paths = Sources(ctx);
        Require(paths.Keys.ToHashSet().SetEquals(hashes.Keys()),"direction.json","the set of inputs changed");
        foreach (var (name,path) in paths)
        {
            bool copy = !tracked.Contains(Path.GetRelativePath(ctx.Root,path)) || Omitted(name,path);
            var sha256 = hashes.S(name);
            Require(sha256.Length == 64 && sha256.All(char.IsAsciiHexDigit),name,"invalid input hash");
            if (copy) saved.Add(name);
            manifest[name] = Object(new { size=new FileInfo(path).Length,sha256,storage=copy ? "input-store" : "git" });
        }
        return (saved.ToArray(),manifest);
    }

    static bool Omitted(string name,string path) => new FileInfo(path).Length > 25*1024*1024 ||
        name.StartsWith("media/",StringComparison.Ordinal) && Path.GetFileName(name)!="manifest.json";

    static void Store(string folder,string name,string source,string hash)
    {
        string target=Files.Inside(folder,hash);
        if (!File.Exists(target))
        {
            Directory.CreateDirectory(folder);
            string temp=Files.Inside(folder,Path.GetRandomFileName());
            try
            {
                File.Copy(source,temp);
                Require(Files.Sha(temp)==hash,name,"changed during capture, run gia build N prep");
                try { File.Move(temp,target); }
                catch (IOException) when (File.Exists(target)) { }
            }
            finally { File.Delete(temp); }
        }
        Require(Files.Regular(target) && Files.Sha(target)==hash,name,"damaged rebuild copy "+hash);
    }

    /// Preserve large sources and media at the first milestone, even before a mix exists.
    public static void CaptureLarge(Context ctx)
    {
        string folder=Files.Inside(ctx.Out,"checks","direction-inputs");
        foreach (var source in Directory.EnumerateFiles(ctx.Film).Concat(RenderCut.Tree(Files.Inside(ctx.Film,"media"))))
        {
            string path=Files.Inside(ctx.Film,source);
            string name=Path.GetRelativePath(ctx.Film,path);
            if (!Omitted(name,path)) continue;
            Require(Files.Regular(path),name,"restore this input as a regular file");
            Store(folder,name,path,Files.Sha(path));
        }
    }

    /// Verify the manifest against live paths and check the bytes of every recovery copy.
    public static void Verify(Context ctx,JsonObject receipt,bool capture=false)
    {
        string folder = Files.Inside(ctx.Out,"checks","direction-inputs");
        var hashes = receipt.O("inputs");
        var (saved,recovery) = Manifest(ctx,hashes);
        Require(receipt.I("version") == 2 && JsonNode.DeepEquals(recovery,receipt["recovery"]) &&
            saved.SequenceEqual(receipt.A("saved").Strings()),"direction.json","stale recovery manifest, run gia build N prep");
        var paths = capture ? Sources(ctx) : null;
        if (capture) Directory.CreateDirectory(folder);
        foreach (string name in saved)
        {
            string hash = hashes.S(name), target = Files.Inside(folder,hash);
            if (capture) Store(folder,name,paths![name],hash);
            else Require(Files.Regular(target) && Files.Sha(target) == hash,name,
                $"missing or damaged rebuild copy {hash}, restore it or run gia build {ctx.Episode} prep");
        }
    }
}
