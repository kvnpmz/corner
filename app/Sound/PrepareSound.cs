using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Directed
{
    /// Bind the edit, its six mastered files and the list of recordings used for the sound design.
    public static JsonObject Binding(Context ctx)
    {
        string Hash(string name)
        {
            var path = Files.Inside(ctx.Out,name);
            Require(File.Exists(path),name,$"missing, run gia build {ctx.Episode} prep");
            return Files.Sha(path);
        }
        return Object(new
        {
            direction = Hash("direction.json"),
            mix = Hash("audio/mix.wav"),
            sounds = Hash("audio/sources.json"),
            stems = Mixer.Layers.Where(k => k != "mix").ToDictionary(k => k,k => Hash($"audio/{k}.wav"))
        });
    }

    /// Check that neither the edit nor its recordings or mix have changed since preparation.
    public static Performance Prepared(Context ctx)
    {
        var film = Load(ctx);
        using var lua = new FilmLua(ctx.Film,ctx.House);
        var events = Dialogue(ctx,lua,film.Plan.Setup.Scene,film.Voices);
        Require(JsonNode.DeepEquals(events,film.Plan.Events),"takes",$"timing changed, run gia build {ctx.Episode} prep");
        string stamp = Files.Inside(ctx.Out,"prepared.json");
        Require(File.Exists(stamp) && JsonNode.DeepEquals(Files.Load(stamp),Binding(ctx)),"mix",$"stale, run gia build {ctx.Episode} prep");
        Inputs.Verify(ctx,Files.Load(Files.Inside(ctx.Out,"direction.json")).Obj());
        return film;
    }

    internal static JsonArray Dialogue(Context ctx, FilmLua lua, JsonObject scene, JsonObject voices)
    {
        var events = Voicebank.Locked(ctx,scene,voices,lua);
        string? text = null;
        foreach (var line in events.Select(Data.Obj))
            if (line["words"] == null && (text ??= scene.ToJsonString()).Contains("word." + line.S("id") + ".",StringComparison.Ordinal))
                line["words"] = Data.Array(Words.Starts(line,e => Voicebank.Samples(ctx,e)));
        return events;
    }


    public static MixResult Prep(Context ctx) => Prepare(ctx).Mix!;

    /// Check the sound that will actually be encoded before starting a whole cut.
    public static MixResult Precheck(Context ctx,Performance show)
    {
        using var lua = new FilmLua(ctx.Film,ctx.House);
        var path = Files.Inside(ctx.Out,"audio/mix.wav");
        var levels = Mixer.Precheck(path,show.Plan.Events,show.Plan.Frames,
            lua.Present("checks") ? lua.Read("checks").Obj() : [],Files.Inside(ctx.Out,"cache"));
        return new(Path.GetDirectoryName(path)!,path,levels.Loudness,levels.Peak,levels.Spoken,levels.Pauses);
    }

    /// A short beat can diagnose a bad mix. A complete preparation always enforces today's level limits.
    public static (Performance Show,MixResult? Mix,bool Reused) Prepare(Context ctx,bool preview=false,Action<string>? log=null)
    {
        RenderCut.Writable(ctx);
        Performance? current = null;
        try
        {
            var show = Prepared(ctx);
            var captions = Files.Load(Files.Inside(ctx.Out,"checks/captions.json")).Obj();
            if (captions.S("sha256") == Files.Sha(Files.Inside(ctx.Out,"candidate.srt"))) current = show;
        }
        catch (Exception e) when (e is Failure or IOException or System.Text.Json.JsonException or InvalidOperationException) { }
        if (current != null)
        {
            var levels = preview ? null : Precheck(ctx,current);
            log?.Invoke("PASS current preparation");
            return (current,levels,true);
        }
        var film = Compile(ctx);
        string path = Files.Inside(ctx.Out,"direction.json");
        string before = Files.Sha(path);
        using var lua = new FilmLua(ctx.Film,ctx.House);
        _ = new FilmHooks(lua,film.Plan);
        var mix = Mixer.Assemble(ctx,film.Plan,lua,preview,film.Animation);
        var binding = Binding(ctx);
        using (var play = new Play(ctx,film)) Production.Gates(play,log);
        var validated = Verify(ctx);
        Require(binding.S("direction") == before && JsonNode.DeepEquals(binding,Binding(ctx)),
            "inputs","changed during the mix, retry");
        RenderCut.Writable(ctx);
        Inputs.Verify(ctx,Files.Load(path).Obj(),capture:true);
        Files.Save(Files.Inside(ctx.Out,"prepared.json"),binding);
        return (validated,mix,false);
    }
}
