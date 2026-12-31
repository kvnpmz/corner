using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.Data;

namespace Gia;

public sealed record Retained(string? Clearance=null,string? Poses=null,bool Picture=false,bool Timing=false);

/// Keep trial timing, the positions in the scene and the burned lettering separate.
public static class SceneReuse
{
    public static JsonObject Keys(Context ctx,JsonObject plan,JsonObject runtime)
    {
        var steps=plan.A("steps").Select(Data.Obj).ToArray();
        if (steps.Length!=Verification.Standard.Length || !steps.Select(s=>s.S("name")).ToHashSet().SetEquals(Verification.Standard) ||
            VerifyCache.Rules(ctx).Count!=0 || VideoCheck.Dependencies(ctx).Count!=0 ||
            Verification.Own(ctx).A("rules").Count!=0) return [];
        JsonNode Read(string name) => Files.Load(Files.Inside(ctx.Out,name));
        var receipt=Read("direction.json").Obj();
        var inputs=receipt.O("inputs").DeepClone().AsObject();
        var outputs=receipt.O("outputs").DeepClone().AsObject();
        var untouched=Directory.EnumerateFiles(ctx.Film).Where(p=>!inputs.ContainsKey(Path.GetFileName(p)) &&
            Path.GetFileName(p) is not ("card.md" or "notes.md")).Order(StringComparer.Ordinal)
            .ToDictionary(p=>Path.GetFileName(p),Files.Sha);
        var common=Kept.Digest(new {plan=Verification.Choices(plan),runtime,untouched,
            facts=new[]{"version","tooling","actors","operations","beats"}.ToDictionary(k=>k,k=>receipt[k])});
        inputs.Remove("sound.lua");
        foreach (string music in inputs.Keys().Where(name=>name.StartsWith("library/music/",StringComparison.Ordinal)).ToArray())
            inputs.Remove(music);
        string picture=Kept.Digest(new {common,inputs,outputs});
        foreach (string key in new[]{"script.md","out/checks/night/options.json","out/take-decisions.json"}) inputs.Remove(key);
        outputs.Remove("candidate.srt");
        outputs.Remove("performance.json");
        var events=Read("performance.json").Arr();
        var scene=Read("cues.json").Obj();
        string cues=scene.ToJsonString();
        foreach (var item in events.Select(Data.Obj))
        {
            if (!cues.Contains("word."+item.S("id")+".",StringComparison.Ordinal)) item.Remove("text");
            else if (item["words"] is JsonObject {Count:>0} or JsonArray {Count:>0})
                item["text"]=Data.Array(item.S("text").Split((char[]?)null,StringSplitOptions.RemoveEmptyEntries)
                    .Select(word=>Regex.Replace(word.ToLowerInvariant(),@"[\W_]+","")));
        }
        string staging=Kept.Digest(new {common,inputs,outputs,events});
        foreach (var (name,camera) in scene.O("cameras").ToArray())
            if (camera is JsonArray) scene.O("cameras")[name]=new JsonArray();
        inputs.Remove("scene.lua");
        outputs.Remove("cues.json");
        outputs.Remove("cameras.json");
        string timing=Kept.Digest(new {common,inputs,outputs,events,scene});
        return Object(new {picture,staging,timing});
    }

    public static JsonObject Seal(JsonObject index,JsonObject scene)
    {
        var sealedIndex=index.DeepClone().AsObject();
        if (scene.Count>0) sealedIndex["scene"]=scene.DeepClone();
        sealedIndex.Remove("checksum");
        sealedIndex["checksum"]=Kept.Digest(sealedIndex);
        return sealedIndex;
    }

    public static void Checksum(JsonObject index)
    {
        string expected=index.S("checksum");
        var copy=index.DeepClone().AsObject();
        copy.Remove("checksum");
        Require(Kept.Digest(copy)==expected,"proof","damaged verification record");
    }

    /// Check the earlier seal and the actual pose bytes before taking any permission from them.
    public static Retained Matches(Context ctx,JsonObject scene)
    {
        if (scene.Count==0 || Kept.Fresh) return new();
        try
        {
            var index=Ratchet.Read(Verification.Receipt(ctx,false));
            Checksum(index);
            if (index.I("episode")!=ctx.Episode || index["sha256"]!=null ||
                !index.A("passed").Strings().ToHashSet().SetEquals(Verification.Standard)) return new();
            string prefix=Path.GetRelativePath(ctx.Root,ctx.Out)+"/checks/";
            var evidence=index["evidence"].Obj();
            foreach (var (name,digest) in evidence)
                if (name!=prefix+"captions.json" && (!name.StartsWith(prefix,StringComparison.Ordinal) ||
                    Verification.Hash(ctx.PathTo(name))!=digest.Str())) return new();
            string source=prefix+"poses/source.json";
            if (!evidence.ContainsKey(source) || !evidence.ContainsKey(prefix+"poses/blender.json")) return new();
            var poses=Files.Load(ctx.PathTo(source)).Arr();
            if (poses.Count==0) return new();
            foreach (var row in poses.Select(Data.Obj))
            {
                string name=prefix+"poses/"+row.S("name");
                if (evidence.S(name)!=row.S("sha256") || Verification.Hash(ctx.PathTo(name))!=row.S("sha256")) return new();
            }
            var prior=index["scene"].Obj();
            bool Same(string key) => scene.S(key).Length==64 && prior.S(key)==scene.S(key);
            return new(Same("staging") ? evidence[prefix+"clearance.json"].Str() : null,
                Same("staging") ? evidence[prefix+"poses/validation.json"].Str() : null,Same("picture"),Same("timing"));
        }
        catch (Exception e) when (ReviewFiles.Missing(e)) { return new(); }
    }
}
