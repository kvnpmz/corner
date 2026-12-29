using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static class Gestures
{
    public static readonly string[] Speech = ["jaw", "fric", "round", "wide"];

    public static void Channels(JsonNode? values, IEnumerable<string> allowed, string where)
    {
        Require(values is JsonObject { Count: > 0 }, where, "supply named controls");
        var available = allowed.ToHashSet();
        foreach (var (name, v) in values.Obj())
            Require(available.Contains(name) && v.IsNumber(), where, $"check control {name} and supply a finite number");
    }

    static int Count(JsonObject cue, string name, int fallback)
    {
        var n = cue.I(name, fallback);
        Require(n is >= 0 and <= 1800, cue.S("id"), $"use 0 to 1800 whole frames for {name}");
        return n;
    }

    /// Calculate an action's lead, duration and controls before resolving the edit.
    public static JsonObject Timing(JsonObject cue, JsonObject profile, string[] columns, JsonObject table)
    {
        var key = cue.S("id");
        var kind = cue.S("do");
        const string common = "id do actor at blend strength";
        Require(kind == "phrase" || table.ContainsKey(kind), key, "choose a known action with gia direct actions");
        double gain = cue.N("strength", profile.N("strength", 1));
        Require(cue.S("blend", "reject") is "reject" or "add", key, "use blend \"add\" for intentional overlap");
        if (kind == "phrase")
        {
            Fields(cue, common + " channels keys", key);
            var names = cue.S("channels").Split((char[]?)null, StringSplitOptions.RemoveEmptyEntries);
            Require(names.Length > 0 && names.Distinct().Count() == names.Length &&
                !names.Except(columns.Except(Speech)).Any(), key, "choose distinct non-speech columns");
            var rows = cue.A("keys");
            Require(rows.Count >= 2, key, "supply two or more [offset, ...] keys");
            int? last = null;
            foreach (var item in rows)
            {
                var row = item.Arr();
                Require(row.Count == names.Length + 1 && row[0].IsInt() && (last == null || row[0].Int() > last) &&
                    row.Skip(1).All(Data.IsNumber), key, "use increasing integer offsets and one value per channel");
                last = row[0].Int();
            }
            int begin = rows[0]![0].Int();
            Require(begin <= 0 && last > 0, key, "include the anchor in the key range");
            return Data.Object(new { begin, finish = last, controls = names, gain, keys = rows });
        }
        var defaults = table[kind].Obj();
        var fields = common + " rise hold fall until";
        if (defaults.ContainsKey("width")) fields += " width";
        if (kind == "turn") fields += " eyes lead";
        if (defaults.ContainsKey("allowed")) fields += " values";
        Fields(cue, fields, key);
        var values = (cue.ContainsKey("values") ? cue["values"] : defaults["controls"]).Obj().DeepClone().AsObject();
        Channels(values, defaults["allowed"]?.Strings() ?? defaults.O("controls").Keys().ToArray(), key);
        int lead = 0;
        if (cue.ContainsKey("eyes") || cue.ContainsKey("lead"))
        {
            var eyes = cue.A("eyes");
            Require(eyes.Count == 2 && eyes.All(Data.IsNumber), key, "give eyes [horizontal, vertical] in degrees");
            values["gazeX"] = eyes[0].Num();
            values["gazeY"] = eyes[1].Num();
            lead = Count(cue, "lead", 3);
        }
        double tempo = profile.N("tempo", 1);
        int Scale(int ticks) => Math.Max(1, (int)Math.Round(ticks / tempo));
        int rise = Count(cue, "rise", Scale(defaults.I("rise")));
        int fall = Count(cue, "fall", defaults.I("fall") > 0 ? Scale(defaults.I("fall")) : cue.ContainsKey("until") ? rise : 0);
        Require(!(cue.ContainsKey("hold") && cue.ContainsKey("until")), key, "use hold or until, not both");
        bool held = cue["hold"].IsString() ? cue.S("hold") == "end" : !cue.ContainsKey("hold") && kind == "settle" && fall == 0;
        int hold = held ? 0 : Count(cue, "hold", 0);
        if (held) Require(!cue.ContainsKey("fall") || fall == 0, key, "remove fall for a held pose");
        double? width = null;
        if (defaults.ContainsKey("width"))
        {
            width = cue.N("width", defaults.N("width") / tempo);
            Require(width > 0, key, "set a positive width");
        }
        Require(!values.Keys().Except(columns.Append("silent")).Any(), key, "check rig columns for this action");
        return new()
        {
            ["begin"] = -rise - lead, ["finish"] = held ? null : hold + fall + 1, ["controls"] = values,
            ["gain"] = gain, ["lead"] = lead, ["rise"] = rise, ["fall"] = fall,
            ["hold"] = held ? JsonValue.Create("end") : JsonValue.Create(hold), ["width"] = width
        };
    }

    /// Emit each sparse per-frame control change up to the exclusive end.
    public static IEnumerable<(int Frame, string Name, double Value)> Samples(JsonObject spec, int start, int peak, int end)
    {
        double gain = spec.N("gain");
        if (spec.ContainsKey("keys"))
        {
            var rows = spec.A("keys").Select(r => r.Doubles()).ToArray();
            var names = spec["controls"].Strings();
            for (int f = start; f < end; f++)
            {
                var values = Motion.Keys(f - peak, rows);
                for (int i = 0; i < names.Length; i++) yield return (f, names[i], values[i] * gain);
            }
            yield break;
        }
        int rise = spec.I("rise"), fall = spec.I("fall"), offset = spec.I("lead");
        int hold = spec["hold"].IsString() ? int.MaxValue : spec.I("hold");
        double width = spec["width"]?.Num() ?? 0;
        var controls = spec.O("controls").Select(p => (p.Key, p.Value.Num())).ToArray();
        for (int f = start; f < end; f++)
        {
            int t = f - peak;
            foreach (var (name, v) in controls)
            {
                int lead = name is "gazeX" or "gazeY" ? offset : 0;
                if (t < -rise - lead) continue;
                var (x, length) = t < -lead ? (-lead - t, rise) : t <= hold ? (0, 1) : (t - hold, fall);
                double weight = width > 0 ? Motion.Pulse(x, 0, width) : 1 - Motion.Ease(x, 0, length);
                yield return (f, name, v * gain * weight);
            }
        }
    }
}
