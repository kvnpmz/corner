using System.Runtime.InteropServices;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text;
using static Gia.Data;

namespace Gia;

public sealed record Performance(ScenePlan Plan, Animation Animation, Dictionary<string, double[][]> Articulation,
                                 CameraRow[] Cameras, JsonObject Voices)
{
    public JsonArray Captions { get; init; } = [];
    public string Sidecar { get; init; } = "";

    /// Use the same final jaw, body and prop placements for the lens, rehearsal and picture.
    public static Crew Playback(ScenePlan plan, Animation animation, IFilmHooks? hooks = null)
    {
        var crew = new Crew(plan, animation.Actors, animation.Slots, hooks == null ? null : hooks.Prop, true,
            (actor, frame) => Perform.Pose(animation.Row(actor, frame), frame));
        if (hooks is FilmHooks film) film.Attach(crew.Spot, crew.Prop);
        return crew;
    }
}

public static partial class Directed
{
    static readonly string[] Output = ["cues.json", "voices.json", "performance.json", "shots.json", "cameras.json",
                                        "animation.json", "articulation.json", "candidate.srt"];
    [LibraryImport("libc", EntryPoint = "link", StringMarshalling = StringMarshalling.Utf8, SetLastError = true)]
    private static partial int Link(string source, string target);

    /// Stage a complete bundle on its destination volume and preserve each previous file until the last move succeeds.
    public static void Publish(string folder, IReadOnlyDictionary<string, byte[]> bundle)
    {
        Directory.CreateDirectory(folder);
        string temp = Directory.CreateDirectory(Path.Combine(folder, ".conform-" + Guid.NewGuid().ToString("N"))).FullName;
        var done = new Stack<string>();
        try
        {
            Directory.CreateDirectory(Path.Combine(temp, "previous"));
            foreach (var (name, data) in bundle)
            {
                Require(name == Path.GetFileName(name) && name is not ("" or "." or ".." or "previous"), name, "use one file name");
                string dest = Files.Inside(folder, name);
                File.WriteAllBytes(Path.Combine(temp, name), data);
                if (File.Exists(dest) && Link(dest, Path.Combine(temp, "previous", name)) != 0)
                    throw new Failure($"{name}: could not preserve the previous file ({Marshal.GetLastPInvokeError()})");
            }
            foreach (var name in bundle.Keys)
            {
                File.Move(Path.Combine(temp, name), Files.Inside(folder, name), true);
                done.Push(name);
            }
        }
        catch
        {
            while (done.TryPop(out string? name))
            {
                string previous = Path.Combine(temp, "previous", name), dest = Files.Inside(folder, name);
                if (File.Exists(previous)) File.Move(previous, dest, true);
                else File.Delete(dest);
            }
            throw;
        }
        finally { Directory.Delete(temp, true); }
    }

    public static byte[] Encode(object data) => Encoding.UTF8.GetBytes(JsonSerializer.Serialize(data, Files.Json) + "\n");
    public static string Digest(byte[] data) => Convert.ToHexStringLower(System.Security.Cryptography.SHA256.HashData(data));

    /// Record the scene, house tables, program and locked choices that determine the performance.
    public static JsonObject Fingerprint(Context ctx)
    {
        var hashes = new JsonObject();
        foreach (string path in Directory.EnumerateFiles(ctx.Film, "*.lua").Order())
        {
            string name = Path.GetFileName(path);
            hashes[name] = Files.Sha(Files.Inside(ctx.Film, name));
        }
        foreach (string name in new[] { "script.md", "out/approved.json", "out/take-decisions.json", "out/saved-times.json", "out/checks/night/options.json" })
        {
            string path = Files.Inside(ctx.Film, name);
            if (File.Exists(path)) hashes[name] = Files.Sha(path);
        }
        foreach (string path in Directory.EnumerateFiles(ctx.House, "*.lua").Order())
            hashes["house/" + Path.GetFileName(path)] = Files.Sha(path);
        foreach (string folder in new[] { Files.Inside(ctx.Film, "media"), Files.Inside(ctx.Home,"library","music") })
            if (Directory.Exists(folder))
                foreach (string path in Directory.EnumerateFiles(folder).Order())
                    hashes[Path.GetRelativePath(ctx.Home,path)] = Files.Sha(Files.Inside(folder,Path.GetFileName(path)));
        hashes["app"] = Files.Sha(typeof(Directed).Assembly.Location);
        return hashes;
    }

    /// Resolve the edit, perform all actors and sample every shot without publishing anything.
    public static Performance Play(Context ctx, FilmLua lua, JsonArray? events = null, JsonObject? scene = null, bool checkLength = true)
    {
        scene ??= lua.Read("scene").Obj();
        var voices = lua.Read("voices").Obj();
        events ??= Dialogue(ctx,lua,scene,voices);
        var plan = Directions.Resolve(scene, events, SceneSetup.ReadHouse(ctx.House), checkLength: checkLength);
        var hooks = new FilmHooks(lua, plan);
        var art = Articulation.Speech(plan, e => Voicebank.Samples(ctx, e));
        var anim = Directions.Animate(plan, art, hooks);
        var crew = Performance.Playback(plan, anim, hooks);
        var cameras = Directions.CameraFrames(plan, hooks, (key, f) =>
        {
            var (at, turn, _) = crew.Spot(key, f);
            return (at, turn);
        });
        var captions = Subtitles.Compose(events, plan.Board.A("shots"), plan.Frames, scene.O("subtitles"), e => Voicebank.Samples(ctx,e));
        string srt = Subtitles.Write(captions);
        return new(plan, anim, art, cameras, voices) { Captions = Subtitles.Read(srt), Sidecar = srt };
    }

    public static Performance Compile(Context ctx, bool publish = true)
    {
        var before = Fingerprint(ctx);
        using var lua = new FilmLua(ctx.Film, ctx.House);
        var film = Play(ctx, lua);
        var plan = film.Plan;
        Require(JsonNode.DeepEquals(before, Fingerprint(ctx)), "inputs", "changed during compile, retry");
        if (!publish) return film;
        var bundle = new Dictionary<string, byte[]>
        {
            ["cues.json"] = Encode(plan.Setup.Scene),
            ["voices.json"] = Encode(film.Voices),
            ["performance.json"] = Encode(plan.Events),
            ["shots.json"] = Encode(plan.Board),
            ["cameras.json"] = Encode(new { frames = film.Cameras.Select(c => c.Json()) }),
            ["animation.json"] = Encode(film.Animation),
            ["articulation.json"] = Encode(film.Articulation),
            ["candidate.srt"] = Encoding.UTF8.GetBytes(film.Sidecar)
        };
        var hashes = bundle.ToDictionary(p => p.Key, p => Digest(p.Value));
        bundle["direction.json"] = Encode(new { version = 2, inputs = before, actors = plan.Setup.Actors.Keys().Order(), outputs = hashes, beats = plan.Beats });
        Publish(ctx.Out, bundle);
        return film;
    }

    /// Load exactly the bytes that passed the receipt check and reject stale or incomplete files.
    public static Performance Load(Context ctx)
    {
        string hint = $"stale direction, run gia build {ctx.Episode} prep";
        string path = Files.Inside(ctx.Out, "direction.json");
        Require(File.Exists(path), "direction.json", hint);
        var receipt = Files.Load(path).Obj();
        var before = receipt.O("inputs");
        var current = Fingerprint(ctx);
        foreach (var name in current.Keys().Union(before.Keys()))
            Require(JsonNode.DeepEquals(current[name], before[name]), name, hint);
        var bundle = new Dictionary<string, byte[]>();
        foreach (var name in Output)
        {
            path = Files.Inside(ctx.Out, name);
            Require(File.Exists(path), name, hint);
            var bytes = File.ReadAllBytes(path);
            Require(Digest(bytes) == receipt.O("outputs").S(name), name, hint);
            bundle[name] = bytes;
        }
        JsonNode Read(string key) => JsonNode.Parse(bundle[key + ".json"])!;
        var events = Read("performance").Arr();
        foreach (var line in events) Voicebank.Recording(ctx, line.Obj());
        var animation = JsonSerializer.Deserialize<Animation>(bundle["animation.json"])!;
        var art = JsonSerializer.Deserialize<Dictionary<string, double[][]>>(bundle["articulation.json"])!;
        var plan = Directions.Resolve(Read("cues").Obj(), events, SceneSetup.ReadHouse(ctx.House), animation.Columns);
        Require(JsonNode.DeepEquals(plan.Board, Read("shots")) && JsonNode.DeepEquals(plan.Beats, receipt["beats"]), "direction.json", hint);
        var cameras = Read("cameras").Obj().A("frames").Select(r => CameraRow.Read(r.Arr())).ToArray();
        Require(cameras.Length == plan.Frames, "cameras.json", hint);
        var srt = Encoding.UTF8.GetString(bundle["candidate.srt"]);
        return new(plan, animation, art, cameras, Read("voices").Obj()) { Captions = Subtitles.Read(srt), Sidecar = srt };
    }
}
