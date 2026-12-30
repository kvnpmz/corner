using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

public static partial class RenderCut
{
    /// Check the identity and release status of the single film we are about to draw.
    public static void Writable(Context ctx)
    {
        if (File.Exists(Files.Inside(ctx.Out,"checks/release/state.json")))
            throw Failure.Refuse("Release already started");
        string card = Files.Inside(ctx.Film,"card.md");
        if (!File.Exists(card) || !Regex.IsMatch(File.ReadLines(card).FirstOrDefault() ?? "",$@"^# Part {ctx.Episode}\b"))
            throw Failure.Refuse($"Use the active film’s card at films/{ctx.Episode}/card.md");
        if (File.Exists(ctx.PathTo("masters",$"part{ctx.Episode}.mp4")) ||
            File.Exists(Files.Inside(ctx.Out,"release/finished.json")))
            throw Failure.Refuse("Film already released");
        foreach (string receipt in new[] { "checks/release/approval.json", "release/approval.json" })
            if (File.Exists(Files.Inside(ctx.Out,receipt))) throw Failure.Refuse("Film already approved");
    }

    internal static IEnumerable<string> Tree(string root)
    {
        if (!Directory.Exists(root)) yield break;
        foreach (string file in Directory.EnumerateFiles(root).Order(StringComparer.Ordinal))
            yield return Files.Inside(root,Path.GetFileName(file));
        foreach (string sub in Directory.EnumerateDirectories(root).Order(StringComparer.Ordinal))
        {
            string name = Path.GetFileName(sub);
            if (name.StartsWith('.') || name is "obj" or "bin" or "out" or "tmp") continue;
            foreach (string file in Tree(Files.Inside(root,name))) yield return file;
        }
    }

    internal static IEnumerable<(string Name,string Path)> Engine(Context ctx)
    {
        foreach (var name in new[] { "app","native","house","shaders","scripts" })
            foreach (string path in Tree(Files.Inside(ctx.Home,name)))
                if (Path.GetExtension(path) is ".cs" or ".csproj" or ".zig" or ".glsl" or ".lua" or ".py")
                {
                    string key=Path.GetRelativePath(ctx.Home,path);
                    if (!Inputs.Telling(key)) yield return (key,path);
                }
        foreach (string name in new[] { "cast","cast_sh2","props","vehicles","tex","fonts" })
            foreach (string path in Tree(Files.Inside(ctx.Home,"library",name)))
                yield return (Path.GetRelativePath(ctx.Home,path),path);
        yield return Inputs.EngineBuild();
        yield return ("compiled/libgia_native.so",Files.Inside(AppContext.BaseDirectory,"libgia_native.so"));
    }

    /// Identify the renderer, shader sources, native library and the actual cast and prop files.
    public static JsonObject Hashes(Context ctx)
    {
        var engine = new JsonObject();
        foreach (var (name,path) in Engine(ctx)) engine[name] = Files.Sha(path);
        return engine;
    }

    /// Keep the workprint's editable inputs and engine with its mix, apart from future revisions.
    public static void Capture(Context ctx,string folder,JsonObject engine)
    {
        folder = Files.Inside(ctx.Out,folder);
        if (Directory.Exists(folder)) throw Failure.Refuse("This workprint already has a snapshot");
        Directory.CreateDirectory(folder);
        void Copy(string source,string name)
        {
            string target = Files.Inside(folder,name);
            Directory.CreateDirectory(Path.GetDirectoryName(target)!);
            File.Copy(source,target);
        }
        foreach (var name in Directory.EnumerateFiles(ctx.Film).Select(Path.GetFileName).OfType<string>())
            if (Path.GetExtension(name) is ".lua" or ".md" or ".glsl") Copy(Files.Inside(ctx.Film,name),name);
        foreach (var name in Directory.EnumerateFiles(ctx.Out).Select(Path.GetFileName).OfType<string>())
            if (Path.GetExtension(name) is ".json" or ".srt") Copy(Files.Inside(ctx.Out,name),name);
        foreach (string original in new[] { Files.Inside(ctx.Film,"media"),Files.Inside(ctx.Out,"audio") })
            foreach (var file in Tree(original))
                Copy(file,Path.Combine(Path.GetFileName(original),Path.GetRelativePath(original,file)));
        string options = Files.Inside(ctx.Out,"checks/night/options.json");
        if (File.Exists(options)) Copy(options,"checks/night/options.json");
        foreach (string name in Files.Load(Files.Inside(ctx.Out,"direction.json")).Obj().O("inputs").Keys())
            if (name.StartsWith("library/music/",StringComparison.Ordinal))
                Copy(Files.Inside(ctx.Home,"library/music",Path.GetFileName(name)),Path.Combine("external",name));
        foreach (var (name,path) in Engine(ctx))
        {
            Copy(path,Path.Combine("engine",name));
            Data.Require(engine.S(name) == Files.Sha(Files.Inside(folder,"engine",name)),name,"changed while capturing the workprint");
        }
        Files.Save(Files.Inside(folder,"engine.json"),engine);
    }
}
