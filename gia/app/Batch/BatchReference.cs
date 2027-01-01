using System.Text.Json.Nodes;

namespace Gia;

/// Bind a run to released performances independently of the series look.
public static class BatchReference
{
    public const string Rules="Direction v2 • latest explicit owner instruction for this part > MASTER.md > this brief > CONTRACT.md > other guides. Keep documented owner exceptions local. Examples, experiments and audience data have no authority. Work independently to review. Never release.";
    public const string Cast="Cast 66 • Pencil Me In, frames 325 and 1255 • Figure.Create(\"M\", 66), live eyes, hair, shirt, earpiece and maps. Pocket marv atlanta-clear-v1, tight low deadpan. Gus javert. Look style-1 • Hard Boiled.";
    public const string Master="748b6815adc4c3f78b10c7ad0dba303a2910c7f402f06bd158b0e125de01b6b1";
    static readonly Dictionary<string,string> Fixed=new()
    {
        ["library/cast/marv.npz"]="296c7d25f266cb2b962fc7cd8259d7f3caf8d38f4c88dfcccc19527a772df98d",
        ["library/cast/hair.npz"]="2e3dd399d9c2498850539203870f94f61d68d1a750d568422c534350e88d5a04",
        ["library/cast/gus.npz"]="f4414ed21cab226f4fbea8189e0ea29836432770f8b301a822937d3d688de4ba",
        ["library/cast/coat.npz"]="47fcf9280b6d736a2beb7af7ff1daf661496318f7069afaec1252f58ca44a3bb",
        ["library/cast/skeleton.npz"]="bafa7acbc3fa981a1e23714ff1c7b727fa6860df3bd608e63ad2dd314d0b7f24",
        ["library/cast/hands.npz"]="a02d383c912368c7a5f7e236782408c76d9eee48afdc7bb9a683a4dde923cd10",
        ["shaders/light.glsl"]="b41016cf6a44ddc4b9afc7be38ea1de6c1252e6d0f063b7e955a305e9dc91d84",
        ["shaders/contact.glsl"]="4cf3f677a5523d555c2b15bb7dc161026bd2c4b9f0f9f16831f0dae674a2c5a5",
        ["shaders/finish.glsl"]="8a344cf8578c976eaf6f71b5be2654a90d946c915e184d2a92480d77e7a3a53f",
        ["library/cast/base.png"]="3163d8482dd91b5fc3d8481fc4b41c83f8d46e2544687797f4186ea7ce726549",
        ["library/cast/cotton_jersey.png"]="401dcedb498a360df011e0ee3ba3fa3fe720f82316b84d80020c482e8d47f0fd",
        ["library/cast/twill.png"]="167617f8ce7fe1dd2d8e33da439f5e9ec251b5732a8a2afeb1f5b281ee10207a",
        ["masters/part66.mp4"]=Master,
        ["films/66/out/approved.json"]="7b5a4ab0aefae365a0994f1cbf4b57294296b762c8fd77d5905bb6bfa0a8977e"
    };

    internal static string Marv => Fixed["library/cast/marv.npz"];

    public static JsonObject Pin(string home)
    {
        JsonObject pins=new();
        void Check(string relative,string expected)
        {
            string path=Files.Inside(home,relative);
            if (!Files.Regular(path) || Files.Sha(path)!=expected)
                throw new Failure($"Part 66 reference missing or changed: {relative}. Restore SHA-256 {expected} before planning.");
            pins[relative]=expected;
        }
        foreach (var (file,sha) in Fixed) Check(file,sha);
        Check(ProductionLibrary.Source,ProductionLibrary.Digest);
        var edition=ProductionLibrary.EditionFiles(home);
        ProductionLibrary.Check(home,edition);
        foreach (var (name,sha) in edition.Where(e=>e.Key.StartsWith("app/Ensemble/"))) pins[name]=sha;
        if (Voicebank.MarvRevision!="atlanta-clear-v1" || Voicebank.Leads["M"]!="marv" || Voicebank.Leads["G"]!="javert")
            throw new Failure("Voicebank differs from Part 66. Restore released voices.");
        var takes=Files.Load(Files.Inside(home,"films/66/out/approved.json")).Obj();
        foreach (var take in takes) Check(take.Value![1]!.Str(),take.Value[2]!.Str());
        return pins;
    }

    public static string Describe(JsonObject pins) => Cast+"\n"+string.Join("\n",pins.Select(k=>$"{k.Key} {k.Value}"));

    public static void Current(JsonObject batch,BatchPlans plans,string home)
    {
        if (batch["reference"] is not JsonObject pins)
        {
            if (batch.S("contract")==BatchTen.Contract) throw new Failure("Missing frozen cast reference.");
            return;
        }
        if (!JsonNode.DeepEquals(pins,Pin(home))) throw new Failure("The Part 66 reference changed since preflight.");
        var guides=plans.Guides();
        var frozen=batch["revision_round"] is JsonObject round ? round.O("rules") : batch.O("rules");
        foreach (var source in frozen.Keys().Where(BatchPlans.Tracks).Union(guides.Keys()))
            if (!JsonNode.DeepEquals(frozen[source],guides[source])) throw new Failure($"Stale direction. {source} changed since preflight.");
    }
}
