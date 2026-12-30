using System.Text.Json.Nodes;

namespace Gia;

public static class ConvertFilm
{
    /// Translate the clock and cast, retaining the order in which the author wrote them.
    public static string Scene(JsonObject cues, bool blocking = false, bool translateHooks = true)
    {
        if (!translateHooks) return FilmLua.Encode(cues, true);
        var scene = cues.DeepClone().AsObject();
        foreach (var (key, camera) in scene.O("cameras").ToArray())
            if (camera.IsString() && camera.Str() == "python") scene.O("cameras")[key] = "lua";
        foreach (var (key, prop) in scene.O("props").ToArray())
        {
            if (prop.IsString() && prop.Str() == "python") scene.O("props")[key] = "lua";
            if (prop is JsonObject p && p["at"].IsString() && p.S("at") == "python") p["at"] = "lua";
        }
        if (!blocking) return FilmLua.Encode(scene, true);
        return "local blocking = require(\"blocking\")\nlocal scene = " + FilmLua.Literal(scene, true) +
            "\nscene.base = blocking.base\nscene.camera = blocking.camera\nscene.prop = blocking.prop\nreturn scene\n";
    }

    /// Import source files and approved take references without claiming a new number or copying an approval.
    public static Result Run(Context ctx)
    {
        var args = ctx.Parse("records");
        args.Require(1);
        int number = ctx.Select(args[0]);
        if (number is < 18 or > 56) throw Failure.Usage("Choose a released source from 18 to 56");
        var source = Path.Combine(ctx.Settings.Text("paths.archive"), "part" + number);
        if (!Directory.Exists(source)) throw Failure.Missing("Missing source folder " + source);
        using var held = Locks.Film(ctx,number);
        Contracts.Guard(ctx,number);
        var dest = ctx.Film;
        string Read(string path) => File.ReadAllText(Path.Combine(source, path));
        bool records=args.Has("records");
        if (records)
        {
            foreach (string name in new[]{"script.md","voices.lua","scene.lua","card.md"})
                if (!Files.Singular(Files.Inside(dest,name)))
                    throw Failure.Refuse($"Supply the existing translation first. Missing {name}");
            Contracts.CheckCard(ctx,number);
            Contracts.Unlinked(dest);
            Contracts.Missing(ctx,number);
        }
        var cues = Files.Load(Path.Combine(source, "cues.json")).Obj();
        var voices = Files.Load(Path.Combine(source, "voices.json")).Obj();
        bool blocking = File.Exists(Files.Inside(dest, "blocking.lua"));
        var inputs = new Dictionary<string, string>
        {
            ["brief.md"] = Read("PROMPT.md"),
            ["script.md"] = Read("SCRIPT.md"),
            ["scene.lua"] = Scene(cues, blocking),
            ["voices.lua"] = FilmLua.Encode(voices, true),
            ["card.md"] = File.ReadAllText(Path.Combine(ctx.Settings.Text("paths.corner"), "films", $"part{number}.md")),
            ["out/approved.json"] = Read("approved.json"),
            ["out/saved-times.json"] = Read("performance.json")
        };
        if (File.Exists(Path.Combine(source, "take-decisions.json"))) inputs["out/take-decisions.json"] = Read("take-decisions.json");
        if (File.Exists(Path.Combine(source, "checks/review-notes.txt")))
            inputs["notes.md"] = "# Notes on the original cut\n\n" + Read("checks/review-notes.txt");
        if (records)
            foreach (var name in inputs.Keys.Where(k=>!k.StartsWith("out/",StringComparison.Ordinal)).ToArray()) inputs.Remove(name);
        var paths = inputs.Keys.ToDictionary(name => name, name => Files.Inside(dest, name));
        foreach (var (name, path) in paths)
            if (File.Exists(path) && File.ReadAllText(path) != inputs[name])
                throw Failure.Refuse($"Existing file differs: {name}. Keep the author's changes.");
        foreach (var (name, path) in paths)
            if (!File.Exists(path)) Files.Write(path, inputs[name], false);
        Contracts.Provision(ctx,number);
        var result = new Result().Note(records ? $"Restored the saved voice choices and clock for film {number}" : $"Converted film {number} in {dest}");
        result.Artifacts["film"] = dest;
        result.Artifacts["files"] = inputs.Keys;
        if (records) return result.Suggest($"gia prepare {number}");
        if (!blocking && File.Exists(Path.Combine(source, "blocking.py")))
            result.Note("Port the film's own motion, lens and prop functions to Lua before compiling.");
        return result.Note("The set, sound and film checks need their own Lua modules.");
    }
}
