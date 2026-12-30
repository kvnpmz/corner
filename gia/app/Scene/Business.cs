using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Business
{
    public const string HandFields = "side to grip pose until rise fall arc lean offset";
    public const string MoveFields = "to turn with by over arc curve";
    public const string Adjust = "wrist fwd palm elbow shape point where sink reach pivot";
    public static readonly string[] Rests = ["table", "lap", "hang", "row"];
    public static readonly string[] Places = ["top", "rim", "side", "axis", "under", "origin"];
    public static readonly string[] Curves = ["ease", "linear", "drop", "arrive"];
    public static readonly IReadOnlyDictionary<string, int> Sides = new Dictionary<string, int> { ["L"] = 1, ["R"] = -1 };

    /// Check a point in metres or an array of allowed lengths.
    public static JsonArray Point(JsonNode? value, string where, params int[] sizes)
    {
        Require(value is JsonArray list && (sizes.Length == 0 ? list.Count == 3 : sizes.Contains(list.Count))
                && list.All(x => x.IsNumber()), where, "give [x, y, z] in metres");
        return value.DeepClone().AsArray();
    }

    /// Check a box or cylinder resting on a prop's origin, with an optional offset.
    public static JsonObject Solid(JsonNode? value, string where)
    {
        Require(value is JsonObject, where, "use an object");
        var body = value.Obj();
        Fields(body, "box cylinder at", where);
        string kind = body.ContainsKey("box") ? "box" : "cylinder";
        Require(body.Count == 1 + (body.ContainsKey("at") ? 1 : 0)
                && body[kind] is JsonArray dims && dims.Count == (kind == "box" ? 3 : 2)
                && dims.All(x => x.IsNumber() && x.Num() > 0), where,
                "give a box with [width, height, depth] or a cylinder with [radius, height] in metres, standing on its origin");
        if (body.ContainsKey("at")) Point(body["at"], where);
        return body.DeepClone().AsObject();
    }

    internal static (string Head, string Part) Split(string place)
    {
        int dot = place.IndexOf('.');
        return dot < 0 ? (place, "") : (place[..dot], place[(dot + 1)..]);
    }

    internal static bool Hook(JsonNode? value) => value.IsString() && value.Str() is "lua" or "python";

    internal static bool Rest(JsonNode? value) => value.IsString() && Rests.Contains(value.Str());

    internal static bool PartIs(JsonNode? value, string name) =>
        value.IsString() && Split(Split(value.Str()).Part).Head == name;

    private static JsonObject Props(SceneSetup setup)
    {
        var scene = setup.Scene;
        Require(!scene.ContainsKey("props") || scene["props"] is JsonObject, "props", "give each prop a name of its own");
        var rows = scene.O("props");
        Require(!rows.Keys().Any(setup.Known.Contains), "props", "give each prop a name of its own");
        HashSet<string> names = [..setup.Known, ..rows.Keys()];
        var found = new JsonObject();
        foreach (var (name, spec) in rows)
        {
            if (Hook(spec))
            {
                found[name] = new JsonObject { ["at"] = spec.Str() };
                continue;
            }
            Require(spec is JsonObject, name, "use an object");
            var row = spec.DeepClone().AsObject();
            Fields(row, "at grip by turn solid spots set", name);
            Require(row.ContainsKey("at"), name, "say where it starts, at a point, a mark, a prop or part of an actor, or lua");
            if (!Hook(row["at"])) Acting.Place(row["at"], names, name);
            if (row.ContainsKey("grip"))
            {
                var grips = setup.House.O("grips").Merge(setup.Own.O("grips"));
                Require(row["at"].IsString() && Sides.ContainsKey(Split(row.S("at")).Part),
                        name, "a held prop starts in a hand, e.g. M.R");
                Require(row["grip"].IsString() && grips.O(row.S("grip")).ContainsKey("wrist"), name,
                        "hold it with one of " + string.Join(", ", grips.Where(x => x.Value.Obj().ContainsKey("wrist")).Select(x => x.Key)));
                row["grip"] = grips[row.S("grip")]!.DeepClone();
            }
            Require(row["by"] is null || row["by"].IsString() && row.O("spots").ContainsKey(row.S("by")),
                    name, "by names one of its own spots");
            Require(!PartIs(row["at"], "front") || row.ContainsKey("solid") || row.ContainsKey("by"),
                    name, "give it a solid, so that it stands clear of the clothes");
            if (row.ContainsKey("turn")) Turn(row["turn"], name);
            if (row.ContainsKey("solid")) Solid(row["solid"], name);
            foreach (var (spot, at) in row.O("spots")) Point(at, name + "." + spot);
            found[name] = row;
        }
        return found;
    }

    internal static Vec Turn(JsonNode? value, string where)
    {
        if (value.IsNumber()) return new(0, value.Num(), 0);
        Require(value is JsonArray { Count: 3 } a && a.All(v => v.IsNumber()), where,
                "give a heading in degrees, or [x, y, z] degrees");
        return Vec.From(value);
    }

    private static int Frames(JsonObject cue, string name, int duration, double tempo = 1)
    {
        JsonNode? value = cue.TryGetPropertyValue(name, out var v) ? v : Math.Max(1, (int)Math.Round(duration / tempo));
        Require(value.IsInt() && value.Int() is >= 0 and <= 900, cue.S("id"), $"use whole frames for {name}");
        return value.Int();
    }

    private static JsonObject Adjusted(JsonObject row, JsonObject cue, string key)
    {
        var adjusted = row.DeepClone().AsObject();
        foreach (string name in Adjust.Split(' '))
        {
            if (!cue.TryGetPropertyValue(name, out var value)) continue;
            if (name is "wrist" or "fwd" or "palm" or "elbow") Point(value, key);
            else if (name is "sink" or "reach") Require(value.IsNumber(), key, $"give {name} in metres");
            else if (name == "pivot") Require(value.IsNumber() && value.Num() is >= 0 and <= 1, key,
                                               "pivot runs from 0, turning with the thing, to 1");
            else
            {
                IEnumerable<string> allowed = name switch
                {
                    "shape" => Hands.Shapes.Keys,
                    "point" => Hands.Points.Keys,
                    _ => Places
                };
                Require(value.IsString() && allowed.Contains(value.Str()), key, $"choose {name} from {string.Join(", ", allowed)}");
            }
            adjusted[name] = value!.DeepClone();
        }
        return adjusted;
    }

    /// Resolve a reaching hand's lead, hold, grip or pose and return time.
    public static JsonObject Hand(JsonObject cue, JsonObject profile, SceneSetup setup)
    {
        string key = cue.S("id");
        double tempo = profile.N("tempo", 1);
        Fields(cue, $"id do actor at {HandFields} {Adjust}", key);
        string side = cue.S("side");
        Require(side is "L" or "R" or "both", key, "name the hand, side L, R or both");
        int rise = Frames(cue, "rise", 16, tempo);
        var row = new JsonObject { ["side"] = side, ["rise"] = rise, ["fall"] = Frames(cue, "fall", 14, tempo) };
        if (cue.ContainsKey("pose"))
        {
            var poses = setup.House.O("poses").Merge(setup.Own.O("poses"));
            string name = cue.S("pose");
            Require(poses.ContainsKey(name), key, $"choose a pose from {string.Join(", ", poses.Keys().Order(StringComparer.Ordinal))}");
            Require(!cue.ContainsKey("grip") && poses.O(name).ContainsKey("reach") == cue.ContainsKey("to"), key,
                    "a pose is free in the air. Only point needs something to aim at");
            row["pose"] = Adjusted(poses.O(name), cue, key);
        }
        else
        {
            var grips = setup.House.O("grips").Merge(setup.Own.O("grips"));
            string name = cue.ContainsKey("grip") ? cue.S("grip") : "touch";
            Require(cue.ContainsKey("to"), key, "say what the hand goes to, or give it a pose");
            Require(grips.ContainsKey(name), key, $"choose a grip from {string.Join(", ", grips.Keys().Order(StringComparer.Ordinal))}");
            row["grip"] = Adjusted(grips.O(name), cue, key);
        }
        if (cue.TryGetPropertyValue("to", out var to))
            row["to"] = Rest(to) ? to!.DeepClone() : Acting.Place(to, setup.Known, key);
        var target = row["to"];
        string prop = target.IsString() ? Split(target.Str()).Head : "";
        if (cue.ContainsKey("offset"))
        {
            Require(row.ContainsKey("grip") && target.IsString() && setup.Props.ContainsKey(prop),
                    key, "offset moves a grip in the prop's own axes, give a prop or prop.spot");
            row["offset"] = Point(cue["offset"], key);
        }
        Require(!cue.ContainsKey("arc") || cue["arc"].IsNumber(), key, "give arc in metres");
        row["arc"] = cue.N("arc", 0.09);
        Require(side != "both" || !row.ContainsKey("grip") || Rest(target) || setup.Props.O(prop).ContainsKey("solid"),
                key, "give the prop a solid, so that each hand can find its own side of it");
        if (cue.ContainsKey("elbow")) row["elbow"] = true;
        Require(!cue.ContainsKey("lean") || cue["lean"] is JsonValue flag && flag.TryGetValue<bool>(out _),
                key, "lean is true, or false to keep the body still while it reaches");
        row["lean"] = cue.B("lean", true);
        return Timing("hand", rise, row);
    }

    private static JsonObject Timing(string kind, int over, JsonObject row) => new()
    {
        ["begin"] = -over, ["finish"] = 1, ["gain"] = 1, ["controls"] = new JsonArray(), [kind] = row
    };

    /// Resolve a prop's destination, angle, curve, arc or change of leader.
    public static JsonObject Move(JsonObject cue, JsonObject profile, SceneSetup setup)
    {
        string key = cue.S("id"), actor = cue.S("actor");
        Fields(cue, $"id do actor at {MoveFields}", key);
        bool withLeader = cue.ContainsKey("with");
        Require(withLeader != (cue.ContainsKey("to") || cue.ContainsKey("turn")), key,
                "say where it goes to, how it should turn, or what it goes with from now on");
        int over = withLeader ? 0 : Frames(cue, "over", 18);
        string curve = cue.ContainsKey("curve") ? cue.S("curve") : "ease";
        Require(Curves.Contains(curve), key, "choose a curve from " + string.Join(", ", Curves));
        var row = new JsonObject { ["over"] = over, ["curve"] = curve };
        JsonNode? arc = cue.TryGetPropertyValue("arc", out var a) ? a : 0;
        row["arc"] = arc.IsNumber() ? new JsonArray(0, arc.DeepClone(), 0) : Point(arc, key);
        if (cue.ContainsKey("by"))
        {
            Require(cue.ContainsKey("to") && cue["by"].IsString() && setup.Props.O(actor).O("spots").ContainsKey(cue.S("by")),
                    key, "by names the prop's own spot that should arrive");
            row["by"] = cue.S("by");
        }
        Require(!PartIs(cue["to"], "front") || cue.ContainsKey("by") || setup.Props.O(actor).ContainsKey("solid"),
                key, "give the prop a solid, so that it stands clear of the clothes");
        foreach (string name in new[] { "to", "with" })
            if (cue.ContainsKey(name)) row[name] = Acting.Place(cue[name], setup.Known, key);
        if (cue.ContainsKey("turn")) row["turn"] = Turn(cue["turn"], key).ToJson();
        return Timing("move", over, row);
    }

    /// Check the film's own grip and pose rows against the house vocabulary.
    public static JsonObject Tables(JsonObject scene, JsonObject house)
    {
        var own = new JsonObject();
        foreach (string field in new[] { "grips", "poses" })
        {
            Require(!scene.ContainsKey(field) || scene[field] is JsonObject, field, "name each one");
            var allowed = house.O(field).SelectMany(pair => pair.Value.Obj().Keys()).ToHashSet();
            var rows = new JsonObject();
            foreach (var (name, value) in scene.O(field))
            {
                Require(value is JsonObject row && row.Keys().All(allowed.Contains) && row.ContainsKey("shape") && row.ContainsKey("palm"),
                        $"{field}.{name}", "give shape, palm and any of " + string.Join(", ", allowed.Order(StringComparer.Ordinal)));
                rows[name] = field == "grips" ? new JsonObject { ["where"] = "origin", ["sink"] = 0.004, ["point"] = "palm" }.Merge(value.Obj())
                                               : value!.DeepClone();
            }
            own[field] = rows;
        }
        return own;
    }

    private static JsonObject HandRests(JsonNode? value, string where)
    {
        var both = value as JsonObject ?? new JsonObject { ["L"] = value?.DeepClone(), ["R"] = value?.DeepClone() };
        Require(both.Count == 2 && Sides.Keys.All(side => Rest(both[side])), where, "rest each hand on one of " + string.Join(", ", Rests));
        return both.DeepClone().AsObject();
    }

    /// Check placed actors, rest positions, tables and props. Empty stages can be omitted.
    public static JsonObject? Staged(SceneSetup setup)
    {
        var props = Props(setup);
        Require(!setup.Scene.ContainsKey("surfaces") || setup.Scene["surfaces"] is JsonObject, "surfaces", "name each one");
        var surfaces = setup.Scene.O("surfaces");
        foreach (var (name, surface) in surfaces) Point(surface, name, 5, 6);
        var starts = new JsonObject();
        var rests = new JsonObject();
        foreach (var (key, value) in setup.Actors)
        {
            var profile = value.Obj();
            if (profile.ContainsKey("sit") || profile.ContainsKey("stand") || profile.ContainsKey("seat"))
                starts[key] = Footwork.Placed(profile, setup.Marks, key);
            string fallback = profile.ContainsKey("sit") ? (surfaces.Count > 0 ? "table" : "lap") : "hang";
            if (profile.ContainsKey("hands") || starts.ContainsKey(key))
                rests[key] = HandRests(profile.TryGetPropertyValue("hands", out var hands) ? hands : fallback, key);
        }
        if (props.Count + setup.Marks.Count + surfaces.Count + starts.Count + rests.Count == 0) return null;
        return new JsonObject
        {
            ["props"] = props, ["marks"] = setup.Marks.DeepClone(), ["surfaces"] = surfaces.DeepClone(),
            ["starts"] = starts, ["rests"] = rests
        };
    }
}
