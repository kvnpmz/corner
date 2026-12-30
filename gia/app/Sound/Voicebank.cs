using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.Data;

namespace Gia;

public static partial class Voicebank
{
    [GeneratedRegex(@"^\s*\*\*[^*]*/")]
    private static partial Regex Dialogue();
    [GeneratedRegex(@"^\*\*([A-Za-z_][A-Za-z_0-9-]*) / ([A-Za-z_][A-Za-z_0-9-]*)\*\* (.+)$")]
    private static partial Regex Caption();

    /// Read the script in the order in which its lines enter the film.
    public static Dictionary<string, (string Actor, string Text)> ScriptLines(string script)
    {
        var lines = new Dictionary<string, (string, string)>();
        foreach (var raw in script.Split('\n'))
        {
            if (!Dialogue().IsMatch(raw)) continue;
            var match = Caption().Match(raw.Trim());
            Require(match.Success && lines.TryAdd(match.Groups[2].Value, (match.Groups[1].Value, match.Groups[3].Value)),
                raw, "expected unique **actor / id** Caption");
        }
        return lines;
    }

    /// Place one selected reading on the sample clock without changing the audition.
    public static JsonObject Placed(JsonObject e, JsonObject row, JsonArray events)
    {
        string key = e.S("id");
        var timing = row.Keys().Where(k => k is "gap" or "at" or "sample").ToArray();
        Require(timing.Length <= 1 && timing.All(k => row[k].IsInt()), key, "use gap, at or sample");
        var prev = events.Count == 0 ? new JsonObject() : events[^1].Obj();
        int start = row.ContainsKey("sample") ? row.I("sample") : checked(row.I("at", prev.I("end") + row.I("gap")) * Sound.Spf);
        Require(start >= prev.I("startSample") && (events.All(p => p.Obj().I("endSample") <= start) || row.B("overlap")),
            key, "reversed cue or undeclared interruption");
        Require(events.All(p => p.Obj().S("speaker") != e.S("speaker") || p.Obj().I("end") <= start / Sound.Spf),
            key, "same-speaker overlap");
        int end = checked(start + e.I("samples"));
        Require(end > start, key, "supply a nonempty take");
        var item = e.DeepClone().AsObject();
        if (row.B("overlap")) item["overlap"] = true;
        else item.Remove("overlap");
        item["start"] = start / Sound.Spf;
        item["end"] = checked(end + Sound.Spf - 1) / Sound.Spf;
        item["startSample"] = start;
        item["endSample"] = end;
        return item;
    }

    /// Resolve a selected file by its approved fingerprint, preferring GIA's own cache.
    public static string Recording(Context ctx, JsonObject line)
    {
        var relative = line.S("path");
        Require(Path.GetDirectoryName(relative) == "library/vo/cache" && Path.GetExtension(relative) == ".wav",
            line.S("id"), "use a recording from the take library");
        string local = Files.Inside(ctx.Root, relative);
        string path = File.Exists(local) ? local : Files.Inside(ctx.Settings.Text("paths.corner"), relative);
        Require(File.Exists(path) && Files.Sha(path) == line.S("sha256"), line.S("id"), "restore the approved recording");
        return path;
    }

    public static float[] Samples(Context ctx, JsonObject line)
    {
        var trim = ctx.Episode is >= 18 and < 26 && File.Exists(Files.Inside(ctx.Out, "saved-times.json")) &&
            !CurrentTrim(ctx)
            ? SpeechTrim.Core : SpeechTrim.Standard;
        return Sound.Wav(Recording(ctx, line), trim);
    }

    static bool CurrentTrim(Context ctx)
    {
        string path=Files.Inside(ctx.Out,"take-decisions.json");
        return File.Exists(path) && Files.Load(path).Obj().S("speech_trim")=="current";
    }

    /// Verify a saved take lock, allowing timing revisions but keeping the recorded text and word starts.
    public static JsonArray Locked(Context ctx, JsonObject scene, JsonObject voices, FilmLua? lua = null)
    {
        string Source(string name) => Files.Inside(ctx.Out, name);
        if (File.Exists(Source("take-decisions.json")) && Files.Load(Source("take-decisions.json")).Obj().S("format") == "gia")
        {
            using var owned = lua == null ? new FilmLua(ctx.Film,ctx.House) : null;
            return Conform(ctx, lua ?? owned!);
        }
        var selected = Source("saved-times.json");
        if (!File.Exists(selected)) throw Failure.Refuse("Missing locked takes", $"gia build {ctx.Episode} voices");
        var saved = Directions.Index(Files.Load(selected), "line");
        var approved = Files.Load(Source("approved.json")).Obj();
        var choices = Files.Load(Source("take-decisions.json")).Obj().O("choices");
        var script = ScriptLines(File.ReadAllText(Files.Inside(ctx.Film, "script.md")));
        Fields(voices, "lines voices silent", "voices.lua");
        var lines = voices.O("lines");
        var lineKeys = script.Keys.ToHashSet();
        Require(lineKeys.SetEquals(saved.Keys) && lineKeys.SetEquals(approved.Keys()) && lineKeys.SetEquals(lines.Keys()) &&
            lineKeys.SetEquals(choices.Keys()), "voices.lua", "match the script and locked line IDs exactly");
        Require((script.Count == 0) == voices.B("silent"), "script.md", "supply dialogue or explicitly set silent");
        var events = new JsonArray();
        foreach (var (key, (actor, text)) in script)
        {
            var e = saved[key];
            var row = lines.O(key);
            Require(scene.O("actors").ContainsKey(actor) && e.S("speaker") == actor && e.S("text") == text, key, "the script changed since the audition");
            Require(row["pick"].IsInt() && row.I("pick") == choices.A(key)[0].Int() && row.S("why").Trim() != "" &&
                row.S("why") == choices.A(key)[1].Str(), key, "the choice changed, audition and approve again");
            int pick = row.I("pick");
            JsonArray reads = row.ContainsKey("reads") ? row.A("reads") : new JsonArray(text, text);
            Require(pick >= 0 && pick < reads.Count, key, "choose an auditioned reading");
            var spec = reads[pick] as JsonObject;
            string delivery = spec?.S("delivery",text) ?? reads[pick].Str();
            string lead = actor == "M" && ctx.Episode is >= 18 and <= 46 ? "jean" :
                Leads.GetValueOrDefault(actor,voices.O("voices").S(actor));
            string voice = spec?.S("voice",lead) ?? lead;
            Require(e.S("delivery",text) == delivery && row.S("direction") == e.S("direction") && e.S("voice") == voice,
                key, "the selected reading changed, audition and approve it again");
            string tag = spec?.S("tag", $"{key}-{pick}") ?? $"{key}-{pick}";
            string? repair = spec?.S("repair");
            if (spec?.ContainsKey("shorten") == true)
                repair = $"shorten-{spec.A("shorten")[0].Int()}-{spec.A("shorten")[1].Int()}";
            Require(string.IsNullOrEmpty(repair) ? e.S("take") == tag : e.S("take").StartsWith(tag + "-" + repair + "-", StringComparison.Ordinal),
                key, "choose the approved read");
            Require(JsonNode.DeepEquals(approved[key], new JsonArray(e.S("take"), e.S("path"), e.S("sha256"))), key, "restore the approved take");
            Recording(ctx, e);
            events.Add(Placed(e, row, events));
        }
        return events;
    }
}
