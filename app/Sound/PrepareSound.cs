using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Directed
{
    /// Bind a performance to the six files mastered from that same edit.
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
        return film;
    }

    static JsonArray Dialogue(Context ctx, FilmLua lua, JsonObject scene, JsonObject voices)
    {
        var events = Voicebank.Locked(ctx,scene,voices,lua);
        string? text = null;
        foreach (var line in events.Select(Data.Obj))
            if (line["words"] == null && (text ??= scene.ToJsonString()).Contains("word." + line.S("id") + ".",StringComparison.Ordinal))
                line["words"] = Data.Array(Words.Starts(line,e => Voicebank.Samples(ctx,e)));
        return events;
    }

    public static MixResult Prep(Context ctx)
    {
        var film = Compile(ctx);
        string path = Files.Inside(ctx.Out,"direction.json");
        string before = Files.Sha(path);
        using var lua = new FilmLua(ctx.Film,ctx.House);
        _ = new FilmHooks(lua,film.Plan);
        var mix = Mixer.Build(ctx,film.Plan,lua);
        var binding = Binding(ctx);
        Require(binding.S("direction") == before && JsonNode.DeepEquals(Files.Load(path)["inputs"],Fingerprint(ctx)),
            "inputs","changed during the mix, retry");
        Files.Save(Files.Inside(ctx.Out,"prepared.json"),binding);
        return mix;
    }
}
