using System.Globalization;
using System.Text;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.Data;

namespace Gia;

public interface IVoice
{
    string Version { get; }
    void Record(Context ctx, string voice, string delivery, string path, uint seed);
    string[] List(Context ctx);
}

public sealed class ExternalVoice(string setting, string version, params string[] fixedNames) : IVoice
{
    public string Version => version;
    string Launcher(Context ctx) => ctx.Settings.Text("paths." + setting);

    public string[] List(Context ctx) => fixedNames.Length != 0 ? fixedNames :
        ProcessTool.Run(Launcher(ctx),["--list"], ctx.Root).Require(setting).Split('\n',StringSplitOptions.RemoveEmptyEntries)
            .Select(line => line.Split('\t')[0]).ToArray();

    public string Check(Context ctx)
    {
        string actual = ProcessTool.Run(Launcher(ctx),["--version"],ctx.Root).Require(setting).Trim();
        Data.Require(actual == Version, setting, $"restore pinned {Version}");
        return actual;
    }

    /// Run the owner's offline launcher, which finishes Marv before returning the file.
    public void Record(Context ctx, string voice, string delivery, string path, uint seed)
    {
        Data.Require(fixedNames.Length == 0 || fixedNames.Contains(voice),setting,"choose an active voice");
        Check(ctx);
        string output = Files.Inside(ctx.Root, path);
        if (File.Exists(output)) throw Failure.Refuse($"Keep the existing recording {output}");
        ProcessTool.Run(Launcher(ctx),[voice, delivery, output, seed.ToString(CultureInfo.InvariantCulture)], ctx.Root, 600,
            env: new Dictionary<string,string?> { ["HF_HUB_OFFLINE"] = "1", ["TRANSFORMERS_OFFLINE"] = "1" }).Require(setting);
    }
}

public static partial class Voicebank
{
    public const string MarvRevision = "atlanta-clear-v1";
    public static readonly IReadOnlyDictionary<string,string> Leads = new Dictionary<string,string> { ["M"] = "marv", ["G"] = "javert" };
    public static string Speaker(string voice) => voice is "marv" or "javert" or "jean" ? "pocket" : "phonon";

    [GeneratedRegex("[^a-z0-9]+",RegexOptions.CultureInvariant)]
    private static partial Regex Slug();

    static string QuoteKey(string text)
    {
        var result = new StringBuilder("\"");
        foreach (char c in text)
            result.Append(c switch
            {
                '"' => "\\\"", '\\' => "\\\\", '\n' => "\\n", '\r' => "\\r", '\t' => "\\t", '\b' => "\\b", '\f' => "\\f",
                < ' ' or >= '\x7f' => "\\u" + ((ushort)c).ToString("x4",CultureInfo.InvariantCulture),
                _ => c.ToString()
            });
        return result.Append('"').ToString();
    }

    /// Preserve the original voice, delivery, alternate and revision cache identity.
    public static string TakeKey(string voice, string text, string alt) => TakeKey(voice,text,alt,MarvRevision);

    static string TakeKey(string voice, string text, string alt, string revision, bool vulkan = false)
    {
        string engine = Speaker(voice);
        string version = engine == "pocket" && !vulkan ? LegacyPocketVersion : Parts.Voices[engine].Version;
        List<string> key = [version, voice, text, alt];
        if (voice == "marv") key.Add(revision);
        return Files.Digest("[" + string.Join(", ", key.Select(QuoteKey)) + "]");
    }

    public static string TakePath(string voice, string text, string alt) => TakePath(voice,text,alt,MarvRevision);

    static string TakePath(string voice, string text, string alt, string revision, bool vulkan = false)
    {
        string slug = Slug().Replace(voice.ToLowerInvariant(),"-").Trim('-');
        string prefix = voice == "marv" ? $"pocket-marv-{revision}-" : $"{Speaker(voice)}-{slug}-";
        if (vulkan) prefix += "vulkan-";
        return $"library/vo/cache/{prefix}{TakeKey(voice,text,alt,revision,vulkan)[..24]}.wav";
    }

    /// A selected repair needs both the original recording and the edited one even after a fresh checkout.
    internal static IEnumerable<string> RepairSources(Context ctx, JsonObject locked)
    {
        if (locked.Count == 0) yield break;
        using var lua = new FilmLua(ctx.Film,ctx.House);
        var voices = lua.Read("voices").Obj();
        var lines = voices.O("lines");
        foreach (var (key,(actor,caption)) in ScriptLines(File.ReadAllText(Files.Inside(ctx.Film,"script.md"))))
        {
            if (locked[key] is not JsonArray selection || lines[key] is not JsonObject row) continue;
            int pick = row.I("pick",-1);
            var reads = row.A("reads");
            if (pick < 0 || pick >= reads.Count || reads[pick] is not JsonObject spec ||
                !spec.ContainsKey("shorten") && spec.S("repair") == "") continue;
            string path = selection[1].Str();
            string lead = actor == "M" && path.StartsWith("library/vo/cache/pocket-jean-",StringComparison.Ordinal)
                ? "jean" : Leads.GetValueOrDefault(actor,voices.O("voices").S(actor));
            string revision = path.StartsWith("library/vo/cache/pocket-marv-deadpan-tone-v1-",StringComparison.Ordinal)
                ? "deadpan-tone-v1" : MarvRevision;
            bool vulkan = path.StartsWith("library/vo/cache/pocket-",StringComparison.Ordinal) &&
                path.Contains("-vulkan-",StringComparison.Ordinal);
            yield return TakePath(spec.S("voice",lead),spec.S("delivery",caption),spec.S("tag",$"{key}-{pick}"),revision,vulkan);
        }
    }

    public sealed record Reading(JsonObject Row, JsonObject[] Variants);

    /// Match the script to directed readings and protect the two regular voices.
    public static Dictionary<string,Reading> Lines(Context ctx, JsonObject scene, JsonObject config, string script, string[]? guests = null)
    {
        Fields(config,"voices lines silent","voices.lua");
        var dialogue = ScriptLines(script);
        Require((dialogue.Count == 0) == config.B("silent"), "voices.lua", "supply dialogue or explicitly set silent");
        var actors = scene.O("actors");
        var lines = config["lines"].Obj();
        Require(dialogue.Keys.ToHashSet().SetEquals(lines.Keys()), "voices.lua", "match script.md line IDs exactly");
        var bank = config.O("voices");
        Require(bank.Keys().All(actor => actors.ContainsKey(actor) && !Leads.ContainsKey(actor)), "voices.lua", "only add other cast voices");
        var menu = new HashSet<string>(guests ?? (bank.Count == 0 ? [] : Parts.Voices["phonon"].List(ctx)));
        var result = new Dictionary<string,Reading>();
        foreach (var (key,(actor,caption)) in dialogue)
        {
            Require(actors.ContainsKey(actor), key, "add the speaker to scene.lua");
            string voice = Leads.TryGetValue(actor, out string? fixedName) ? fixedName : bank.S(actor);
            Require(fixedName != null || menu.Contains(voice), actor, "choose a listed Phonon voice");
            var row = lines.O(key);
            Fields(row,"direction reads gap at sample pick why overlap",key);
            Require(!string.IsNullOrWhiteSpace(row.S("direction")), key, "supply a direction");
            var reads = row.ContainsKey("reads") ? row.A("reads") : new JsonArray(caption,caption);
            Require(reads.Count >= 2,key,"supply at least two audition reads");
            var variants = new List<JsonObject>();
            foreach (var raw in reads)
            {
                var item = raw.IsString() ? new JsonObject { ["delivery"] = raw.Str() } : raw.Obj();
                Fields(item,"delivery tag repair voice shorten",key);
                if (item.ContainsKey("shorten"))
                {
                    var span = item.A("shorten");
                    Require(item.S("repair") == "" && span.Count == 2 && span[0].IsInt() && span[1].IsInt() &&
                            span[0].Int() > 0 && span[0].Int() < span[1].Int(), key, "use shorten [first, end] separately from a custom repair");
                }
                string v = item.S("voice",voice);
                Require(v == voice || fixedName == null && menu.Contains(v),key,"invalid alternate voice");
                var delivery = item.S("delivery",caption);
                var tag = item.S("tag",$"{key}-{variants.Count}");
                Require(!string.IsNullOrWhiteSpace(delivery) && !string.IsNullOrWhiteSpace(tag),key,"empty read");
                var variant = Object(new { id=key, speaker=actor, text=caption, voice=v, direction=row.S("direction"),
                    delivery, tag, repair=item["repair"] });
                if (item.ContainsKey("shorten")) variant["shorten"] = item["shorten"]!.DeepClone();
                variants.Add(variant);
            }
            result[key] = new(row, variants.ToArray());
        }
        return result;
    }
}
