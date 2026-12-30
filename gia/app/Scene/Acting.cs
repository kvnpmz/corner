using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Acting
{
    public static readonly string[] Columns =
        "x y z bx by bz pitch yaw roll jaw fric round wide smile blink brow gazeX gazeY seat hips lx ly lz rx ry rz lopen ropen lcurl rcurl walk step cradle load".Split();
    public const string LookSettings = "to manner miss cheat until already";
    public const string FeelSettings = "mood strength over values until life";
    static readonly string[] MoodFields = "smile brow tilt pitch bx gazeX gazeY".Split();
    public static readonly Vec Eyes = new(0, -.001477, .0739555);

    static JsonObject Chosen(string name, string field, JsonObject house, JsonObject own, string where, string what)
    {
        var standard = house.O(field);
        var extra = own.O(field);
        var value = extra[name] ?? standard[name];
        if (value == null) throw new Failure($"{where}: choose a {what} from {string.Join(", ", standard.Keys().Union(extra.Keys()).Order())}");
        return value.DeepClone().AsObject();
    }

    public static JsonObject Tables(JsonObject scene, JsonObject house)
    {
        var own = new JsonObject();
        foreach (var (field, model) in new[] { ("manners", "turn"), ("moods", null), ("idles", "calm") })
        {
            var defaults = model == null ? new() : house.O(field).O(model);
            var allowed = model == null ? MoodFields : defaults.Keys().ToArray();
            var extra = new JsonObject();
            foreach (var (key, raw) in scene.O(field))
            {
                var row = raw.Obj();
                Require(row.Count > 0 && row.All(p => allowed.Contains(p.Key) && p.Value.IsNumber()), $"{field}.{key}",
                    $"use numbers for {string.Join(", ", allowed.Order())}");
                extra.Add(key, defaults.Merge(row));
            }
            own.Add(field, extra);
        }
        return own;
    }

    public static JsonNode Place(JsonNode? target, HashSet<string> known, string where)
    {
        if (target.IsString())
        {
            Require(known.Contains(target.Str().Split('.')[0]), where, $"name one of {string.Join(", ", known.Order())}, or give [x, y, z]");
            return target.DeepClone();
        }
        Require(target is JsonArray { Count: 2 or 3 } row && row.All(Data.IsNumber), where,
            "name an actor, prop or mark, give [x, y, z] in metres, or [degrees left, degrees up]");
        return target!.DeepClone();
    }

    /// Time the eyes, head and shoulders of a look, including a deliberate miss.
    public static JsonObject Look(JsonObject cue, JsonObject profile, SceneSetup setup)
    {
        var key = cue.S("id");
        var fields = setup.House.O("manners").O("turn").Keys().ToArray();
        Fields(cue, "id do actor at " + LookSettings + " " + string.Join(" ", fields), key);
        Require(cue.ContainsKey("to"), key, "say what to look to, or null to look ahead again");
        var manner = Chosen(cue.S("manner", "turn"), "manners", setup.House, setup.Own, key, "manner");
        foreach (var name in fields)
            if (cue.ContainsKey(name)) manner[name] = cue.N(name);
        foreach (var name in new[] { "eyes", "lag", "head" })
        {
            double value = cue.ContainsKey(name) ? manner.N(name) : Math.Round(manner.N(name) / profile.N("tempo", 1));
            Require(value == (int)value && value is >= 0 and <= 300, key, $"use whole frames for {name}");
            manner[name] = (int)value;
        }
        if (cue.B("already"))
            foreach (var name in new[] { "eyes", "lag", "head", "dip" }) manner[name] = 0;
        var miss = cue.ContainsKey("miss") ? cue.A("miss") : new JsonArray(0, 0);
        Require(miss.Count == 2 && miss.All(Data.IsNumber), key, "give miss as [degrees left, degrees up]");
        double cheat = cue.N("cheat");
        Require(cheat is >= 0 and <= 120, key, "cheat is how many degrees short of the target to stop, 0 to 120");
        var target = cue["to"] == null ? null : Place(cue["to"], setup.Known, key);
        Require(!target.IsString() || target.Str() != cue.S("actor"), key, "look at someone else");
        var look = Data.Object(new { to = target, miss, cheat }).Merge(manner);
        return Data.Object(new { begin = -manner.I("eyes"), finish = manner.I("lag") + manner.I("head") + 1, gain = 1,
            controls = new[] { "yaw", "pitch", "gazeX", "gazeY" }, look });
    }

    /// Combine the named mood with strength and explicit control values.
    public static JsonObject Feel(JsonObject cue, JsonObject profile, SceneSetup setup)
    {
        var key = cue.S("id");
        Fields(cue, "id do actor at " + FeelSettings, key);
        var values = cue["mood"] != null || !cue.ContainsKey("values")
            ? Chosen(cue.S("mood", "neutral"), "moods", setup.House, setup.Own, key, "mood") : new();
        var more = cue.O("values");
        Require(more.All(p => MoodFields.Contains(p.Key) && p.Value.IsNumber()), key, $"use numbers for {string.Join(", ", MoodFields.Order())}");
        double gain = cue.N("strength", profile.N("strength", 1));
        Require(gain is >= 0 and <= 3, key, "use a strength from 0 to 3");
        int over = cue.I("over", Math.Max(1, (int)Math.Round(12 / profile.N("tempo", 1))));
        Require(over is >= 0 and <= 600, key, "use whole frames for over");
        double life = cue.N("life", 1);
        Require(life is >= 0 and <= 1, key, "life is how much idle movement is left, from 0 for frozen to 1");
        foreach (var name in values.Keys().ToArray()) values[name] = values.N(name) * gain;
        var feel = values.Merge(more);
        return Data.Object(new { begin = -over, finish = 1, gain = 1, controls = feel.Keys().Where(c => c != "tilt"), feel, over, life });
    }

    public static JsonObject Idle(JsonNode? style, string where, SceneSetup setup)
    {
        var value = style.IsString() ? new JsonObject { ["style"] = style.Str() } : style.Obj();
        Fields(value, "style " + string.Join(" ", setup.House.O("idles").O("calm").Keys()), where);
        var row = Chosen(value.S("style", "calm"), "idles", setup.House, setup.Own, where, "idle style");
        foreach (var (name, number) in value)
            if (name != "style") row[name] = number.Num();
        Require(row.N("period") > 0 && row.N("blink") >= 0, where, "use numbers");
        return row;
    }

    /// Keep temporary cues on a stack and discard old states when a lasting cue takes over.
    public static List<(int At, string? Key, string By)> Chain(IEnumerable<string> cues, JsonObject beats)
    {
        var timeline = new List<(int At, bool Back, int Order, string Key)>();
        int i = 0;
        foreach (var key in cues)
        {
            var beat = beats[key].Obj();
            timeline.Add((beat.I("peak"), false, i, key));
            if (beat.ContainsKey("until")) timeline.Add((beat.I("until"), true, i, key));
            i++;
        }
        timeline.Sort();
        var steps = new List<(int, string?, string)>();
        var stack = new List<string?> { null };
        foreach (var (at, back, _, key) in timeline)
        {
            if (back)
            {
                var current = stack[^1] == key;
                if (stack.Remove(key) && current) steps.Add((at, stack[^1], key));
            }
            else
            {
                if (!beats[key].Obj().ContainsKey("until")) stack.RemoveRange(1, stack.Count - 1);
                stack.Add(key);
                steps.Add((at, key, key));
            }
        }
        return steps;
    }
}
