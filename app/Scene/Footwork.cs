using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static class Footwork
{
    public const double Stand = .96, Seat = .118, Pad = .436, Leg = .9;
    public const string WalkFields = "to via face gait over leaving keep";
    public const string PlaceFields = "sit stand seat over";
    internal static readonly Vec[] Sole = (from x in new[] { -.055, 0, .055 }
                                           from z in new[] { -.075, 0, .1, .17, .209 }
                                           select new Vec(x, -.092, z)).ToArray();

    /// A film may supply new gaits, inheriting numbers it leaves out from the ordinary walk.
    public static JsonObject Tables(JsonObject scene, JsonObject house)
    {
        Require(!scene.ContainsKey("gaits") || scene["gaits"] is JsonObject, "gaits", "name each one");
        var walk = house.O("gaits").O("walk");
        var gaits = new JsonObject();
        foreach (var (name, data) in scene.O("gaits"))
        {
            Require(data is JsonObject row && row.All(p => walk.ContainsKey(p.Key) && p.Value.IsNumber() && p.Value.Num() >= 0),
                $"gaits.{name}", $"use numbers for {string.Join(", ", walk.Keys())}");
            gaits[name] = walk.Merge(data.Obj());
        }
        return new() { ["gaits"] = gaits };
    }

    public static double[] Spot(JsonNode? value, JsonObject marks, string where, int size = 3)
    {
        if (size == 2 && value.IsString())
        {
            string name = value.Str();
            Require(marks.ContainsKey(name), where, "name a mark: " + (marks.Count == 0 ? "the scene has none" : string.Join(", ", marks.Keys())));
            var mark = marks.A(name);
            return [mark[0].Num(), mark[2].Num()];
        }
        Require(value is JsonArray row && row.Count == size && row.All(Data.IsNumber), where,
            size == 3 ? "give [x, z, heading in degrees]" : "give [x, z] in metres");
        return value.Doubles();
    }

    public static JsonObject Placed(JsonObject row, JsonObject marks, string where)
    {
        bool seated = row.ContainsKey("sit");
        string kind = seated ? "sit" : "stand";
        Require(seated || !row.ContainsKey("seat"), where, "seat is the height of a chair, so it goes with sit");
        Require(seated != row.ContainsKey("stand"), where, "say either \"sit\" or \"stand\" as [x, z, heading in degrees]");
        var at = Spot(row[kind], marks, where);
        const string height = "give the seat's height in metres";
        Require(!row.ContainsKey("seat") || row["seat"].IsNumber(), where, height);
        double seat = seated ? row.N("seat", Pad) : Stand;
        Require(seat is > .05 and < 1.4, where, height);
        return new() { ["kind"] = kind, ["x"] = at[0], ["z"] = at[1], ["heading"] = at[2], ["seat"] = seat };
    }

    /// Place at a cut or infer a matching seat and standing mark for a timed change.
    public static JsonObject Place(JsonObject cue, JsonObject profile, SceneSetup scene)
    {
        string key = cue.S("id"), actor = cue.S("actor");
        Fields(cue, "id do actor at " + PlaceFields, key);
        Require(scene.Here.ContainsKey(actor), key, $"give {actor} an initial \"sit\" or \"stand\" in actors before using place");
        Require(!cue.ContainsKey("over") || cue["over"].IsInt() && cue.I("over") is 0 or (>= 6 and <= 1800),
            key, "give over in frames, at least 6 for a seat change");
        int over = cue.I("over");
        var here = scene.Here.O(actor);
        if (over > 0)
        {
            string kind = here.S("kind") == "stand" ? "sit" : "stand";
            Require(cue.ContainsKey(kind), key, $"from {here.S("kind")} use {kind} for a seat change");
            if (cue[kind] is JsonValue value && value.TryGetValue<bool>(out bool inferred) && inferred)
            {
                double d = kind == "stand" ? .38 : -.38;
                var (sin, cos) = Math.SinCos(Model.Rad(here.N("heading")));
                cue = cue.Merge(new() { [kind] = new JsonArray(here.N("x") + d * sin, here.N("z") + d * cos, here.N("heading")) });
            }
        }
        var now = Placed(cue, scene.Marks, key);
        scene.Here[actor] = now.DeepClone();
        if (over > 0) now.Add("change", over);
        return Plan(-over, 1, now);
    }

    static JsonObject Plan(int begin, int finish, JsonObject place) => new()
    {
        ["begin"] = begin, ["finish"] = finish, ["gain"] = 1, ["controls"] = new JsonArray(), ["ground"] = place
    };

    static bool Truth(JsonNode? value) => value switch
    {
        null => false,
        JsonArray array => array.Count > 0,
        JsonObject obj => obj.Count > 0,
        _ when value.IsString() => value.Str().Length > 0,
        _ when value.IsNumber() => value.Num() != 0,
        _ => value.Bool()
    };

    /// Plan a route, the time it takes to cover it and which way the actor finishes facing.
    public static JsonObject Walk(JsonObject cue, JsonObject profile, SceneSetup scene)
    {
        string key = cue.S("id"), actor = cue.S("actor");
        var defaults = scene.House.O("gaits");
        Fields(cue, "id do actor at " + WalkFields + " " + string.Join(' ', defaults.O("walk").Keys()), key);
        var here = scene.Here.O(actor);
        Require(here.S("kind") == "stand", key, $"give {actor} a place to walk from, \"stand\": [x, z, heading]");
        var table = defaults.Merge(scene.Own.O("gaits"));
        string gaitName = cue.ContainsKey("gait") ? cue["gait"]?.ToString() ?? "" : "walk";
        Require(table.ContainsKey(gaitName), key, $"choose a gait from {string.Join(", ", table.Keys().Order(StringComparer.Ordinal))}");
        var gait = table.O(gaitName).DeepClone().AsObject();
        foreach (string name in gait.Keys().Intersect(cue.Keys()).ToArray())
        {
            Require(cue[name].IsNumber() && cue.N(name) >= 0, key, $"use a number for {name}");
            gait[name] = cue.N(name);
        }
        Require(gait.N("speed") > .05 && gait.N("step") > .1, key, "use a faster or longer step");
        double[] start = [here.N("x"), here.N("z")];
        double[] to = cue.ContainsKey("to") ? Spot(cue["to"], scene.Marks, key, 2) : start;
        Require(cue.ContainsKey("to") || cue.ContainsKey("face"), key, "say where to walk \"to\", or which way to \"face\"");
        List<double[]> path = [start];
        var previous = start;
        foreach (var point in cue.A("via").Select(p => Spot(p, scene.Marks, key, 2)).Append(to))
        {
            if (double.Hypot(point[0] - previous[0], point[1] - previous[1]) > 1e-6) path.Add(point);
            previous = point;
        }
        var (route, along) = Rounded(path);
        double length = along[^1], first = here.N("heading");
        double last = length > .02 ? Model.Deg(Math.Atan2(route[^1].X - route[^2].X, route[^1].Z - route[^2].Z)) : first;
        bool keep = Truth(cue["keep"]), leaving = Truth(cue["leaving"]);
        double face = keep ? first : last;
        if (cue["face"].IsString())
        {
            var mark = Spot(cue["face"], scene.Marks, key, 2);
            face = Model.Deg(Math.Atan2(mark[0] - to[0], mark[1] - to[1]));
        }
        else if (cue.ContainsKey("face"))
        {
            Require(cue["face"].IsNumber(), key, "give a heading in degrees or a mark to face");
            face = cue.N("face");
        }
        face = Near(face, first);
        double turning = 0, about = first;
        if (length >= .02 && !keep)
        {
            foreach (double way in Headings(route))
            {
                turning += Math.Abs(Near(way, about) - about);
                about = way;
            }
        }
        turning += Math.Abs(Near(face, about) - about);
        double natural = 30 * length / gait.N("speed") + 14 * Math.Min(1, length / .5) + 9 * Math.Max(0, turning - 45) / 90;
        Require(!cue.ContainsKey("over") || cue["over"].IsInt(), key, "use whole frames for over");
        double duration = cue.ContainsKey("over") ? cue.I("over") : Math.Max(16, Math.Round(natural / profile.N("tempo", 1)));
        Require(duration is >= 4 and <= 1800, key, "use whole frames for over");
        int over = (int)duration;
        JsonObject now = new() { ["kind"] = "stand", ["x"] = to[0], ["z"] = to[1], ["heading"] = face, ["seat"] = here.N("seat") };
        scene.Here[actor] = now.DeepClone();
        now["walk"] = new JsonObject { ["path"] = Node(path), ["over"] = over, ["leaving"] = leaving, ["keep"] = keep }.Merge(gait);
        return Plan(leaving ? 0 : -over, leaving ? over + 1 : 1, now);
    }

    /// Round the path three times and retain the distance along it at every point.
    public static ((double X, double Z)[] Route, double[] Along) Rounded(IEnumerable<double[]> points)
    {
        var path = points.Select(p => (X: p[0], Z: p[1])).ToArray();
        for (int pass = 0; pass < 3 && path.Length > 2; pass++)
        {
            var next = new (double X, double Z)[2 * path.Length - 2];
            next[0] = path[0];
            next[^1] = path[^1];
            for (int i = 1; i < path.Length - 1; i++)
            {
                var (x, z) = path[i];
                next[2 * i - 1] = (.25 * path[i - 1].X + .75 * x, .25 * path[i - 1].Z + .75 * z);
                next[2 * i] = (.75 * x + .25 * path[i + 1].X, .75 * z + .25 * path[i + 1].Z);
            }
            path = next;
        }
        var along = new double[path.Length];
        for (int i = 1; i < path.Length; i++)
            along[i] = along[i - 1] + double.Hypot(path[i].X - path[i - 1].X, path[i].Z - path[i - 1].Z);
        return (path, along);
    }

    public static double[] Headings((double X, double Z)[] route)
    {
        var heading = new double[route.Length - 1];
        double correction = 0, previous = 0;
        for (int i = 0; i < heading.Length; i++)
        {
            double a = Math.Atan2(route[i + 1].X - route[i].X, route[i + 1].Z - route[i].Z);
            if (i > 0 && Math.Abs(a - previous) > Math.PI)
                correction -= Math.CopySign(2 * Math.PI, a - previous);
            previous = a;
            heading[i] = Model.Deg(a + correction);
        }
        return heading;
    }

    /// Smooth a requested clearance without ever falling below it.
    public static double[] Eased(double[] need, int span = 5)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(span);
        if (need.Length == 0 || span == 0) return [.. need];
        int size = checked(2 * span + 1);
        var wide = new double[checked(need.Length + 2 * span)];
        for (int i = 0; i < wide.Length; i++)
        {
            double peak = double.NegativeInfinity;
            int end = Math.Min(i, need.Length - 1);
            for (int j = Math.Max(0, i - 2 * span); j <= end; j++) peak = Math.Max(peak, need[j]);
            wide[i] = peak;
        }
        var result = new double[need.Length];
        double scale = 1.0 / size;
        for (int i = 0; i < result.Length; i++)
            for (int j = 0; j < size; j++) result[i] += wide[i + j] * scale;
        return result;
    }
}
