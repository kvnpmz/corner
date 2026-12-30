using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public sealed record MixResult(string Folder, string Master, double Loudness, double Peak, double? Spoken, double? Pauses);

public static partial class Mixer
{
    static JsonObject Rules(FilmLua lua) => lua.Present("checks") ? lua.Read("checks").Obj() : new JsonObject();

    /// Resolve a named local recording only from film media or the shared sound library.
    public static string Recording(Context ctx, string name)
    {
        const string message = "name a local recording in media or the shared library";
        Require(Path.GetExtension(name) is ".wav" or ".mp3" or ".flac" or ".ogg", name, message);
        string path;
        if (name == "marv_pistol/sync.wav") path = Files.Inside(ctx.Home, "library", "props", name);
        else
        {
            var file = Path.GetFileName(name);
            var folder = Path.GetDirectoryName(name);
            Require(folder is "" or "media" or "music", name, message);
            string own = Files.Inside(ctx.Film, "media", file);
            path = folder == "media" || (folder == "" && File.Exists(own)) ? own :
                Files.Inside(ctx.Home, "library", "music", file);
        }
        Require(File.Exists(path), name, message);
        return path;
    }

    /// Run the film's per-line treatment, levels, reflections and design over the locked recordings.
    public static (MixSession Session, double Gain) Render(ScenePlan plan, FilmLua lua, Func<JsonObject, float[]> read,
        Func<string, float[]> media, Animation? motion = null)
    {
        lua.Bind("when", values => Directions.When(plan, values[0]));
        var session = new MixSession(plan, media);
        using var audio = new LuaAudio(lua, session, motion: motion);
        Require(lua.Has("sound", "design"), "sound.lua", "supply a design function");
        var settings = lua.Read("sound").Obj();
        bool levels = lua.Has("sound", "levels"), reflection = lua.Has("sound", "reflection");
        foreach (var line in plan.Events.Select(Data.Obj))
        {
            var x = read(line);
            Require(x.Length == line.I("samples") && Dsp.Std(x) > .004, line.S("id"), "bad recording");
            var take = SoundClip.From(x, 1, Sound.Finished(line.S("path")));
            var processed = audio.Transform("process", take, line);
            session.Dialogue(line, processed, levels ? lua.Call("sound", "levels", line).Obj() : null);
            if (reflection) audio.Reflection(line, processed);
        }
        audio.Design(plan);
        return (session, settings.N("gain"));
    }

    /// Validate the saved layers and apply any additional stem tests supplied by the film.
    public static Dictionary<string, float[]> Verify(string folder, ScenePlan plan, FilmLua lua)
    {
        lua.Bind("when", values => Directions.When(plan, values[0]));
        var layers = Verify(folder, plan, Rules(lua));
        if (lua.Has("checks", "check_stems"))
        {
            using var audio = new LuaAudio(lua, layers: layers);
            audio.CheckStems(plan);
        }
        return layers;
    }

    /// Master and verify every layer before publishing the complete set together.
    public static MixResult Build(Context ctx, ScenePlan plan, FilmLua lua, Animation? motion = null) => Assemble(ctx,plan,lua,false,motion)!;

    internal static MixResult? Assemble(Context ctx,ScenePlan plan,FilmLua lua,bool preview,Animation? motion)
    {
        string output = Files.Inside(ctx.Out, "audio");
        string work = Directory.CreateDirectory(Path.Combine(output, ".mix-" + Guid.NewGuid().ToString("N"))).FullName;
        try
        {
            var sources=new SortedSet<string>(StringComparer.Ordinal);
            float[] Read(string name)
            {
                string file=Recording(ctx,name);
                string root=file.StartsWith(ctx.Film+"/",StringComparison.Ordinal) ? ctx.Film : ctx.Home;
                sources.Add(Path.GetRelativePath(root,file));
                return Sound.Raw(file);
            }
            var (session, gain) = Render(plan, lua, line => Voicebank.Samples(ctx, line), Read, motion);
            Sound.Master(work, session.Stems, gain);
            Verify(work, plan, lua);
            var levels = preview ? null : Precheck(Path.Combine(work, "mix.wav"), plan.Events, plan.Frames, Rules(lua), Files.Inside(ctx.Out, "cache"));
            var bundle=Layers.ToDictionary(k => k + ".wav", k => File.ReadAllBytes(Path.Combine(work, k + ".wav")));
            bundle["sources.json"]=Directed.Encode(sources);
            Directed.Publish(output,bundle);
            return levels == null ? null : new(output, Path.Combine(output, "mix.wav"), levels.Loudness, levels.Peak, levels.Spoken, levels.Pauses);
        }
        finally { Directory.Delete(work, true); }
    }
}
