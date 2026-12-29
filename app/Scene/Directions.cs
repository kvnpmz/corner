using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.Data;

namespace Gia;

public sealed class EditBoundsError(string message,bool length=false) : Failure(message)
{
    public bool Length { get; } = length;
}
public static partial class Directions
{
    public const int Fps = 30, Rate = 48000, Spf = Rate / Fps;
    public const int MinFrames = 1500, MaxFrames = 1800;
    static readonly HashSet<string> Verbs = ["look", "feel", "move", "hand", "walk", "place"];
    [GeneratedRegex(@"\A[A-Za-z_][A-Za-z_0-9-]*\z", RegexOptions.CultureInvariant)]
    private static partial Regex IdPattern();
    [GeneratedRegex(@"\A(line|shot|cue|word|moment)\.([A-Za-z_][A-Za-z_0-9-]*?)(?:\.([\p{L}\p{N}]+(?:\.\d+)?))?([+-]\d+)?\z", RegexOptions.CultureInvariant)]
    private static partial Regex Reference();

    public static bool Identifier(string? key) => key != null && IdPattern().IsMatch(key);

    public static void CheckLength(int frames)
    {
        if (frames is < MinFrames or > MaxFrames)
            throw new EditBoundsError($"end: got {frames} frames, the film must be {MinFrames}..{MaxFrames} frames (50–60 seconds at {Fps} fps)",true);
    }

    public static Dictionary<string, JsonObject> Index(JsonNode? items, string label)
    {
        var result = new Dictionary<string, JsonObject>();
        Require(items is JsonArray, label, "use an array");
        int i = 0;
        foreach (var raw in items.Arr())
        {
            var item = raw.Obj();
            var key = item.S("id");
            Require(Identifier(key) && result.TryAdd(key, item), $"{label}[{i++}]", $"give '{key}' a unique stable ID");
        }
        return result;
    }

    public static JsonArray ActionRows(JsonArray items)
    {
        var rows = new JsonArray();
        string[] names = ["id", "actor", "do", "at"];
        foreach (var item in items)
        {
            if (item is not JsonArray a) { rows.Add(item?.DeepClone()); continue; }
            Require(a.Count is 4 or 5, $"cue[{rows.Count}]", "use [id, actor, action, at, optional settings]");
            var settings = a.Count == 5 ? a[4].Obj() : new();
            Require(!settings.Keys().Intersect(names).Any(), a[0].Str(), "use a settings object without duplicate fields");
            var row = new JsonObject();
            for (int i = 0; i < 4; i++) row[names[i]] = a[i]?.DeepClone();
            rows.Add(row.Merge(settings));
        }
        return rows;
    }

    static (string Why, JsonNode? Start, JsonNode? End) DeclaredHold(string key, JsonNode? input)
    {
        var hold = input.IsString() ? new JsonObject { ["why"] = input.Str() } : input.Obj();
        Fields(hold, "why from to", $"{key} hold");
        var why = hold.S("why").Trim();
        Require(why.Length != 0, $"{key} hold", "say why the picture stays still");
        return (why, hold.ContainsKey("from") ? hold["from"] : $"shot.{key}.start",
            hold.ContainsKey("to") ? hold["to"] : $"shot.{key}.end");
    }

    static (string Kind, string Key, string Edge, int Offset) Parse(JsonNode? anchor, string where)
    {
        var m = Reference().Match(anchor.IsString() ? anchor.Str() : "");
        Require(m.Success, where, "use a frame, line.id.end-3, shot.id.start+2, cue.id.peak, word.id.word or moment.name");
        return (m.Groups[1].Value, m.Groups[2].Value, m.Groups[3].Value, m.Groups[4].Success ? int.Parse(m.Groups[4].Value) : 0);
    }

    /// Read an anchor from the resolved edit during motion, sound or playback.
    public static int When(ScenePlan plan, JsonNode? anchor)
    {
        if (anchor.IsInt()) return anchor.Int();
        if (anchor.IsString() && anchor.Str() == "end") return plan.Frames;
        var (kind, key, edge, offset) = Parse(anchor, anchor?.ToString() ?? "anchor");
        var row = kind switch
        {
            "word" or "line" => plan.Events.FirstOrDefault(e => e.Obj().S("id") == key),
            "cue" => plan.Beats[key],
            "shot" => plan.Board.A("shots").FirstOrDefault(e => e.Obj().S("id") == key),
            "moment" => plan.Board.O("moments")[key],
            _ => null
        };
        Require(row != null, anchor!.Str(), $"fix missing target {kind}.{key}");
        if (kind == "word") return checked(Words.Frame(row.Obj(), edge) + offset);
        var found = kind == "moment" ? edge == "" ? row : null : row[edge];
        Require(found.IsInt(), anchor.Str(), "use start, end or peak");
        return checked(found.Int() + offset);
    }

    static void ValidateCast(SceneSetup setup, string[] columns)
    {
        var scene = setup.Scene;
        Fields(scene, "version title end actors cameras shots actions subtitles moments marks props surfaces manners moods idles grips poses gaits", "scene");
        Require(scene["version"].IsInt() && scene.I("version") == 1, "scene", "use version 1");
        Require(setup.Actors.Count > 0 && setup.Actors.Keys().All(Identifier), "actors", "name the cast");
        Require(scene["cameras"] is JsonObject cameras && cameras.Keys().All(Identifier), "cameras", "name the setups");
        Require(columns.Distinct().Count() == columns.Length && !Gestures.Speech.Except(columns).Any() && !columns.Contains("silent"),
            "rig", "supply distinct columns including jaw, fric, round and wide");
        foreach (var (key, raw) in setup.Actors)
        {
            var actor = raw.Obj();
            Fields(actor, "rest strength tempo idle sit stand seat hands", key);
            if (actor.ContainsKey("rest")) Gestures.Channels(actor["rest"], columns.Except(Gestures.Speech), key);
            foreach (var name in new[] { "strength", "tempo" })
                Require(actor.N(name, 1) is >= .05 and <= 10, key, $"set {name} between .05 and 10");
        }
        var house = setup.House;
        setup.Own = Acting.Tables(scene, house).Merge(Business.Tables(scene, house)).Merge(Footwork.Tables(scene, house));
        foreach (var (key, raw) in setup.Actors)
            if (raw.Obj().ContainsKey("idle")) Acting.Idle(raw!["idle"], key, setup);
        Require(scene.O("moments").Keys().All(Identifier), "moments", "name each time in the film");
        Require(setup.Marks.Keys().All(Identifier) && !setup.Marks.Keys().Intersect(setup.Actors.Keys()).Any(), "marks", "give each place a name no actor has");
        foreach (var (name, value) in setup.Marks) Business.Point(value, name);
        setup.Stage = Business.Staged(setup);
        if (setup.Stage != null)
        {
            setup.Props = setup.Stage.O("props");
            setup.Known.UnionWith(setup.Props.Keys());
            setup.Here = setup.Stage.O("starts").DeepClone().AsObject();
        }
        foreach (var (key, camera) in scene.O("cameras"))
            if (camera is JsonObject move) Attached(move, setup.Known, $"camera {key}");
    }

    static JsonObject Timing(JsonObject cue, SceneSetup setup, string[] columns)
    {
        var actor = cue.S("actor");
        var action = cue.S("do");
        var actors = setup.Actors;
        Require(Identifier(actor) && (action == "move" ? setup.Props : actors).ContainsKey(actor), cue.S("id"),
            action == "move" ? "move one of the scene's props" : "choose a known actor");
        var profile = actors.O(actor);
        var spec = action switch
        {
            "look" => Acting.Look(cue, profile, setup),
            "feel" => Acting.Feel(cue, profile, setup),
            "hand" => Business.Hand(cue, profile, setup),
            "move" => Business.Move(cue, profile, setup),
            "walk" => Footwork.Walk(cue, profile, setup),
            "place" => Footwork.Place(cue, profile, setup),
            _ => Gestures.Timing(cue, profile, columns, setup.House.O("gestures"))
        };
        if (spec.O("ground").ContainsKey("change") && !profile.ContainsKey("hands"))
            setup.Stage!.O("rests")[actor] = new JsonObject { ["L"] = "auto", ["R"] = "auto" };
        spec["blend"] = cue["blend"]?.DeepClone();
        return spec;
    }

    /// Resolve line, shot, word, moment and cue dependencies before sampling any tracks.
    public static ScenePlan Resolve(JsonObject scene, JsonArray events, JsonObject house, string[]? columns = null, bool checkLength = true)
    {
        columns ??= Acting.Columns;
        var setup = new SceneSetup(scene, house);
        ValidateCast(setup, columns);
        var lines = Index(events, "line");
        var shots = Index(scene["shots"], "shot");
        var cues = Index(ActionRows(scene.A("actions")), "cue");
        var duplicates = shots.Keys.Intersect(cues.Keys).ToArray();
        Require(duplicates.Length == 0, string.Join(", ", duplicates), "give shots and actions distinct IDs");
        Require(shots.Count > 0, "shots", "add a shot starting at frame 0");
        var graph = new Dictionary<string, (JsonNode? Ref, int Delta)> { ["end"] = (scene["end"], 0) };
        var moments = scene.O("moments");
        foreach (var (key, value) in moments) graph["moment." + key] = (value, 0);
        foreach (var (key, line) in lines)
        {
            Require(line["start"].IsInt() && line["end"].IsInt() && line.I("start") >= 0 && line.I("start") < line.I("end"), key, "reconform the locked take");
            graph[$"line.{key}.start"] = (line["start"], 0);
            graph[$"line.{key}.end"] = (line["end"], 0);
        }
        var following = new Queue<string>(shots.Keys.Skip(1).Select(k => $"shot.{k}.start").Append("end"));
        var holds = new Dictionary<string, string>();
        foreach (var (key, shot) in shots)
        {
            Fields(shot, "id at camera visible action set hold subtitles", key);
            var visible = shot["visible"].Strings();
            Require(visible.Distinct().Count() == visible.Length && visible.All(setup.Actors.ContainsKey), key, "list visible actor IDs once each");
            Require(scene.O("cameras").ContainsKey(shot.S("camera")), key, "choose a named camera");
            graph[$"shot.{key}.start"] = (shot["at"], 0);
            graph[$"shot.{key}.end"] = (following.Dequeue(), 0);
            if (shot.ContainsKey("hold"))
            {
                var (why, from, to) = DeclaredHold(key, shot["hold"]);
                holds[key] = why;
                graph[$"shot.{key}.hold.start"] = (from, 0);
                graph[$"shot.{key}.hold.end"] = (to, 0);
            }
        }
        var specs = new JsonObject();
        HashSet<string> clipStart = [], clipEnd = [];
        foreach (var (key, cue) in cues)
        {
            string prefix = $"cue.{key}.", peak = prefix + "peak";
            var spec = Timing(cue, setup, columns);
            specs.Add(key, spec);
            graph[peak] = (cue["at"], 0);
            graph[prefix + "start"] = (peak, spec.I("begin"));
            graph[prefix + "end"] = spec["finish"] == null ? ("end", 0) : (peak, spec.I("finish"));
            if (Verbs.Contains(cue.S("do")))
            {
                clipStart.Add(prefix + "start");
                clipEnd.Add(prefix + "end");
            }
            if (cue.ContainsKey("until"))
            {
                graph[prefix + "until"] = (cue["until"], 0);
                if (spec.ContainsKey("hold")) graph[prefix + "end"] = (prefix + "until", spec.I("fall") + 1);
            }
        }
        var marks = new Dictionary<string, int>();
        var stack = new List<string>();
        var active = new HashSet<string>();
        int Frame(string name)
        {
            if (marks.TryGetValue(name, out int saved)) return saved;
            if (!active.Add(name)) throw new Failure($"{name}: circular timing via {string.Join(" > ", stack.TakeLast(3))}, anchor one to a frame");
            Require(stack.Count < 1024, name, "timing dependencies are too deep");
            stack.Add(name);
            var (reference, delta) = graph[name];
            int value;
            if (reference.IsInt()) value = reference.Int();
            else if (reference.IsString() && reference.Str() == "end") value = Frame("end");
            else
            {
                var (kind, key, edge, offset) = Parse(reference, name);
                var target = $"{kind}.{key}" + (edge == "" ? "" : "." + edge);
                if (kind == "word" && lines.TryGetValue(key, out var line)) value = Words.Frame(line, edge);
                else
                {
                    Require(graph.ContainsKey(target), name, $"fix missing target {target}");
                    value = Frame(target);
                }
                value = checked(value + offset);
            }
            value = checked(value + delta);
            if (clipStart.Contains(name)) value = Math.Max(0, value);
            else if (clipEnd.Contains(name) && marks.TryGetValue("end", out var length)) value = Math.Min(value, length);
            stack.RemoveAt(stack.Count - 1);
            active.Remove(name);
            return marks[name] = value;
        }
        int n = Frame("end");
        foreach (var name in graph.Keys) Frame(name);
        foreach (var (key, line) in lines)
        {
            if (line.I("end") > n) throw new EditBoundsError($"{key}: include the speaker and cover the whole take");
            Require(setup.Actors.ContainsKey(line.S("speaker")), key, "include the speaker and cover the whole take");
        }
        var board = new JsonObject { ["title"] = scene.S("title"), ["fps"] = Fps, ["rate"] = Rate, ["frames"] = n, ["shots"] = new JsonArray() };
        if (moments.Count > 0) board["moments"] = Data.Node(moments.Keys().ToDictionary(k => k, k => marks["moment." + k]));
        if (setup.Stage != null) board["stage"] = setup.Stage.DeepClone();
        foreach (var (key, shot) in shots)
        {
            int a = marks[$"shot.{key}.start"], b = marks[$"shot.{key}.end"];
            if (a < 0 || a >= b || b > n || (board.A("shots").Count == 0 && a != 0))
                throw new EditBoundsError($"{key}: order cuts from frame zero with positive durations");
            var present = lines.Values.Where(e => a < e.I("end") && e.I("start") < b).ToArray();
            var who = present.Select(e => e.S("speaker")).Distinct().Order(StringComparer.Ordinal).ToArray();
            var visible = shot["visible"].Strings();
            var row = Data.Object(new
            {
                id = key, start = a, end = b, duration = b-a, camera = shot.S("camera"), visible,
                action = shot.S("action"), set = shot.S("set"), lines = present.Select(e => e.S("id")),
                speakers = who, offscreen = who.Except(visible)
            });
            if (holds.TryGetValue(key, out var why))
            {
                var first = marks[$"shot.{key}.hold.start"];
                var last = marks[$"shot.{key}.hold.end"];
                if (first < a || first >= last || last > b) throw new EditBoundsError($"{key} hold: keep [{first},{last}) inside its shot [{a},{b})");
                row["hold"] = Data.Node(new { start = first, end = last, why });
            }
            if (shot.ContainsKey("subtitles")) row["subtitles"] = Subtitles.Place(shot["subtitles"], $"{key} subtitles");
            board.A("shots").Add(row);
        }
        var beats = new JsonObject();
        foreach (var (key, cue) in cues)
        {
            int a = marks[$"cue.{key}.start"], t = marks[$"cue.{key}.peak"], b = marks[$"cue.{key}.end"];
            if (a < 0 || a > t || t >= b || b > n) throw new EditBoundsError($"{key}: fit [{a},{b}) inside [0,{n}) by adjusting timing");
            var spec = specs.O(key);
            var controls = spec["controls"] is JsonObject values ? values.Keys().ToArray() : spec["controls"].Strings();
            var beat = Data.Object(new { actor = cue.S("actor"), action = cue.S("do"), start = a, peak = t, end = b, controls });
            if (cue.ContainsKey("until"))
            {
                int until = marks[$"cue.{key}.until"];
                Require(t <= until && until <= n, key, $"until is frame {until}, put it after {t}");
                beat["until"] = until;
                if (spec.ContainsKey("hold")) spec["hold"] = until - t;
            }
            foreach (var name in new[] { "look", "hand", "move", "ground" })
                if (spec.ContainsKey(name)) beat[name] = spec[name]?.DeepClone();
            beats.Add(key, beat);
        }
        var plan = new ScenePlan(setup, events, board, beats, specs, columns);
        CameraMoves(plan);
        if (checkLength) CheckLength(n);
        return plan;
    }
}
