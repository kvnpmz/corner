using System.Text.Json.Nodes;

namespace Gia;

public sealed partial class LuaSet
{
    private readonly Dictionary<int, Pose> poses = [];

    private void CheckScope()
    {
        if (!active) throw new Failure("Use drawing operations inside a set or check hook");
    }

    private static Vec Point(JsonNode? node) => node == null ? default : Vec.From(node);
    private static Mat? RotationOf(JsonNode? node) => node == null ? null : Mat.From(node);
    private static Controls ControlsOf(JsonNode? node) => node == null ? default : Controls.From(node.Obj());

    private Pose Lookup(JsonNode? id) => poses.TryGetValue(id.Int(), out var p)
        ? p : throw new Failure("This pose belongs to another drawing call");

    private JsonNode? Joint(JsonNode?[] a)
    {
        Pose p = Lookup(a[0]);
        string bone = a[2].Str();
        return a[1].Str() switch
        {
            "P" => p.P.TryGetValue(bone, out var at) ? at.ToJson() : null,
            "R" => p.R.TryGetValue(bone, out var turn) ? turn.ToJson() : null,
            _ => throw new Failure("Choose positions or rotations")
        };
    }

    private JsonObject Register(Pose p)
    {
        CheckScope();
        if (poses.Count >= 2048) throw new Failure("Use fewer poses in one call");
        int id = lua.NextDrawing();
        poses.Add(id, p);
        var description = new JsonObject
        {
            ["id"] = id, ["frame"] = p.Frame, ["t"] = p.T,
            ["S"] = p.S.ToJson(), ["C"] = p.C.ToJson(), ["H"] = p.H.ToJson(),
            ["origin"] = p.Origin.ToJson(), ["seat"] = p.Seat.ToJson(), ["turn"] = p.Turn, ["rail"] = p.Rail,
            ["sit"] = p.Sit, ["blink"] = p.Blink, ["smile"] = p.Smile, ["brow"] = p.Brow, ["gaze"] = p.Gaze,
            ["look"] = p.Look, ["talk"] = p.Talk, ["round"] = p.Round, ["wide"] = p.Wide,
            ["chew"] = p.Chew, ["nose"] = p.Nose, ["arch"] = p.Arch, ["flare"] = p.Flare
        };
        foreach (var (key, value) in p.Items) description[key] = value?.DeepClone();
        return description;
    }

    private Pose Accept(JsonObject values)
    {
        Pose p = Lookup(values["id"]);
        p.S = Vec.From(values["S"]);
        p.C = Mat.From(values["C"]);
        p.H = Vec.From(values["H"]);
        p.Origin = Vec.From(values["origin"]);
        p.Seat = Mat.From(values["seat"]);
        p.Turn = values.N("turn");
        p.Rail = values.B("rail");
        p.Sit = values.N("sit");
        p.Blink = values.N("blink");
        p.Smile = values.N("smile");
        p.Brow = values.N("brow");
        p.Gaze = values.N("gaze");
        p.Look = values.N("look");
        p.Talk = values.N("talk");
        p.Round = values.N("round");
        p.Wide = values.N("wide");
        p.Chew = values.N("chew");
        p.Nose = values.N("nose");
        p.Arch = values.N("arch");
        p.Flare = values.N("flare");
        foreach (string field in Standard) values.Remove(field);
        p.Items = values;
        return p;
    }

    private static readonly string[] Standard =
        "id frame t S C H origin seat turn rail sit blink smile brow gaze look talk round wide chew nose arch flare".Split(' ');

    private static JsonObject Describe(Arm arm) => new()
    {
        ["wrist"] = arm.Wrist.ToJson(), ["guide"] = arm.Guide.ToJson(), ["fwd"] = arm.Fwd.ToJson(),
        ["palm"] = arm.Palm.ToJson(), ["thumb"] = arm.Thumb.ToJson(), ["oppose"] = arm.Oppose,
        ["curl"] = new JsonArray(Array.ConvertAll(arm.Curl, v => v.ToJson())),
        ["spread"] = new JsonArray(Array.ConvertAll(arm.Spread, v => JsonValue.Create(v)))
    };

    private static Arm ReadArm(JsonNode? node)
    {
        var a = node.Obj();
        Data.Require(a.A("curl").Count == 4 && a.A("spread").Count == 4, "arm", "choose four finger curls and spreads");
        return new()
        {
            Wrist = Vec.From(a["wrist"]), Guide = Vec.From(a["guide"]), Fwd = Vec.From(a["fwd"]),
            Palm = Vec.From(a["palm"]), Thumb = Vec.From(a["thumb"]), Oppose = a.N("oppose"),
            Curl = a.A("curl").Select(Vec.From).ToArray(), Spread = a["spread"].Doubles()
        };
    }

    private static Foot ReadFoot(JsonNode? node)
    {
        var row = node.Arr();
        return new(Vec.From(row[0]), Mat.From(row[1]), row.Count > 2 ? RotationOf(row[2]) : null);
    }

    private static Dictionary<string, T>? Sides<T>(JsonNode? node, Func<JsonNode?, T> read)
    {
        if (node == null) return null;
        var result = new Dictionary<string, T>();
        foreach (var (side, value) in node.Obj())
        {
            Bones.Sign(side);
            result.Add(side, read(value));
        }
        return result;
    }

    private Dictionary<string, double> Channels(string key, int frame)
    {
        var animation = show.Animation;
        var row = animation.Row(key, frame);
        return animation.Slots.ToDictionary(x => x.Key, x => row[x.Value]);
    }

    private JsonNode? PoseHook(JsonNode?[] a)
    {
        CheckScope();
        JsonNode? Arg(int index) => a.ElementAtOrDefault(index);
        double Read(int i, double fallback) => Arg(i)?.Num() ?? fallback;
        switch (a[0].Str())
        {
            case "shot": return shots[a[1].Int()];
            case "row": return Data.Node(Channels(a[1].Str(), a[2].Int()));
            case "body":
                int frame = a[2].Int();
                var channels = Channels(a[1].Str(), frame);
                Pose body = Hands.Body(channels, frame);
                body.Channels = channels;
                return Register(body);
            case "perform":
                var row = Perform.Row(a[1].Obj().Select(pair => (pair.Key, pair.Value.Num())).ToArray());
                return Register(Perform.Pose(row, a[2].Int()));
            case "ride":
                return Register(Fittings.Ride(a[1].Int(), a[2].Bool(), ControlsOf(a[3]), Point(a[4]), RotationOf(a[5]),
                    a[6]?.Obj().ToDictionary(x => x.Key, x => x.Value.Num())));
            case "in_car":
                return Register(Fittings.InCar(Lookup(a[1]), a[2].Bool(), ControlsOf(a[3]), Point(a[4]), RotationOf(a[5])));
            case "spec":
                return Describe(Hands.Spec(Vec.From(a[1]), Vec.From(a[2]), Vec.From(a[3]), Vec.From(a[4]), a[5]?.Str() ?? "rest"));
            case "touching":
                return Describe(Hands.Touching(a[1].Str(), Vec.From(a[2]), Vec.From(a[3]), Vec.From(a[4]), Vec.From(a[5]),
                    a[6].Str(), a[7].Str()));
            case "blend":
                var moves = a.Skip(2).Select(item =>
                {
                    var move = item.Arr();
                    return (move[0].Num(), ReadArm(move[1]), move.Count == 2 ? Vec.Zero : Vec.From(move[2]));
                }).ToArray();
                return Describe(Hands.Blend(ReadArm(a[1]), moves));
            case "repose":
                Hands.Repose(Lookup(a[1]), Sides(a[2], ReadArm), Sides(a[3], ReadFoot), a[4]?.Num());
                return null;
            case "grip":
                return Hands.Grip(Lookup(a[1]), a[2].Str(), a[3]?.Arr().Select(Data.Int).ToArray()).ToJson();
            case "drawn": return Hands.Drawn(Lookup(a[1]), a[2].Str(), Vec.From(a[3])).ToJson();
            case "reach_of": return Hands.ReachOf(a[1].Str(), a[2].Str(), a[3].Str()).ToJson();
            case "muzzle":
                var (point, linear) = Arg(1) is { } take ? MarvPistol.MuzzleAt(take.Int()) : (MarvPistol.Muzzle, Mat.Identity);
                return new JsonArray(point.ToJson(), linear.ToJson());
            case "hand_axes":
                var (fwd, palm) = Hands.HandAxes(Lookup(a[1]), a[2].Str());
                return new JsonArray(fwd.ToJson(), palm.ToJson());
            case "settled": return Describe(Hands.Settled(Lookup(a[1]), a[2].Str()));
            case "hang": return Describe(Hands.Hang(Lookup(a[1]), a[2].Int(), Arg(3)?.Str() ?? "loose"));
            case "thigh":
                return Describe(Hands.Thigh(Lookup(a[1]), a[2].Int(), Arg(3)?.Str() ?? "rest",
                    Read(4, .17), Read(5, .118), Read(6, .25), Read(7, .55)));
            case "shadow":
                var r = a[2].Arr();
                var shade = Studio.Shadow(Vec.From(a[1]), (r[0].Num(), r[1].Num()), Read(3, .55), Read(4, 0));
                return new JsonArray(new JsonArray(shade.At.X, shade.At.Y, shade.At.Z, shade.Strength),
                    new JsonArray(shade.Width, shade.Depth, shade.Sin, shade.Cos));
            default: throw new Failure("Unknown pose operation");
        }
    }
}
