using System.Text.Json.Nodes;
using static Gia.Business;
using static Gia.Data;
using HandStep = (int At, string? Key, string By);

namespace Gia;

/// Resolve the props and reaching hands of one performance in any frame order.
public sealed partial class Crew
{
    internal IRoleFit? RoleFit { get; set; }

    private sealed class Recent<TKey, TValue>(int capacity) where TKey : notnull
    {
        private readonly LinkedList<(TKey Key, TValue Value)> order = new();
        private readonly Dictionary<TKey, LinkedListNode<(TKey Key, TValue Value)>> entries = new();

        public TValue Get(TKey key, Func<TKey, TValue> make)
        {
            if (entries.TryGetValue(key, out var node))
            {
                order.Remove(node);
                order.AddLast(node);
                return node.Value.Value;
            }
            TValue value = make(key);
            if (entries.Count == capacity)
            {
                entries.Remove(order.First!.Value.Key);
                order.RemoveFirst();
            }
            entries.Add(key, order.AddLast((key, value)));
            return value;
        }

        public void Clear()
        {
            entries.Clear();
            order.Clear();
        }
    }

    private readonly Recent<(string, int), Pose> figures = new(64);
    private readonly Recent<(string, int), (Vec, Mat)> props = new(256);
    private readonly Recent<string, (Vec, Vec, Vec)> grips = new(256);
    private readonly Recent<(string, string, int), (Vec, Mat, Vec, Vec)> held = new(256);
    private readonly HashSet<(string, int)> busy = [];
    private readonly Dictionary<string, List<string>> moves = new();
    private readonly Dictionary<string, double[][]> tracks;
    private readonly Dictionary<string, int> slots;
    private readonly Func<string, int, (Vec, Mat)>? other;
    private readonly Func<string, int, Pose>? figure;
    private readonly bool playback;
    private int[]? order;
    private Ground? ground;
    private Dictionary<string, double[]>? swings;
    public ScenePlan Plan { get; }
    public JsonObject Stage { get; }
    public JsonObject Beats { get; } = new();
    public JsonObject Props { get; }
    public Dictionary<(string Actor, string Side), List<HandStep>> Steps { get; } = new();
    public Ground Ground => ground ??= new(Stage.O("starts"), Plan.Beats, Plan.Frames);
    public Dictionary<string, double[]> Swings =>
        swings ??= Stage.O("starts").Keys().ToDictionary(key => key, key => Ground.Rows(key)["swing"]);

    public Crew(ScenePlan plan, Dictionary<string, double[][]> tracks, Dictionary<string, int> slots,
                Func<string, int, (Vec, Mat)>? prop = null, bool playback = false, Func<string, int, Pose>? figure = null)
    {
        Plan = plan;
        Stage = plan.Board["stage"] as JsonObject ?? plan.Setup.Stage ?? new JsonObject
        {
            ["marks"] = new JsonObject(), ["props"] = new JsonObject(), ["rests"] = new JsonObject(),
            ["starts"] = new JsonObject(), ["surfaces"] = new JsonObject()
        };
        Props = Stage.O("props");
        this.tracks = tracks;
        this.slots = slots;
        this.other = prop;
        this.playback = playback;
        this.figure = figure;

        var grouped = new Dictionary<(string Actor, string Side), List<string>>();
        foreach (var (id, value) in plan.Beats)
        {
            var beat = value.Obj();
            string actor = beat.S("actor");
            if (beat.ContainsKey("move"))
            {
                if (!moves.TryGetValue(actor, out var list)) moves[actor] = list = [];
                list.Add(id);
            }
            if (beat["hand"] is not JsonObject hand)
            {
                Beats[id] = beat.DeepClone();
                continue;
            }
            bool pair = hand.S("side") == "both";
            foreach (string side in Sides.Keys)
            {
                if (!pair && hand.S("side") != side) continue;
                var item = beat.DeepClone().AsObject();
                string name = pair ? id + "/" + side : id;
                if (pair)
                {
                    item.O("hand")["side"] = side;
                    item.O("hand")["pair"] = true;
                }
                Beats[name] = item;
                if (!grouped.TryGetValue((actor, side), out var list)) grouped[(actor, side)] = list = [];
                list.Add(name);
            }
        }
        foreach (string name in moves.Keys)
            moves[name] = moves[name].OrderBy(key => Beats.O(key).I("peak")).ToList();
        foreach (var (key, list) in grouped)
            Steps[key] = Acting.Chain(list, Beats);
    }

    /// Clear calculations made from rows that have since changed.
    public void Forget()
    {
        figures.Clear();
        props.Clear();
        grips.Clear();
        held.Clear();
    }

    public Pose Figure(string key, int frame) => figures.Get((key, frame), BuildFigure);

    private Pose BuildFigure((string Actor, int Frame) item)
    {
        var (key, f) = item;
        if (figure != null) return Ready(figure(key, f), key, f);
        Require(tracks.TryGetValue(key, out var track), key, "choose a known actor");
        int index = f < 0 ? track.Length + f : f;
        Require(index >= 0 && index < track.Length, key, $"frame {f} is outside this performance");
        order ??= Perform.Columns.Select(c => slots[c]).ToArray();
        var row = new double[order.Length];
        for (int j = 0; j < row.Length; j++) row[j] = track[index][order[j]];
        return Ready(Perform.Pose(row, f), key, f);
    }

    private Pose Ready(Pose p, string key, int f)
    {
        if (p.Seat == default)
        {
            p.Seat = p.R["root"];
            p.Origin = p.P["root"];
        }
        if (playback && Swings.TryGetValue(key, out var swing))
        {
            double amount = swing[f < 0 ? swing.Length + f : f];
            if (amount != 0)
            {
                double rise = .25 * Math.Abs(amount);
                p.Swing = new() { ["L"] = new(0, rise, -amount), ["R"] = new(0, rise, amount) };
            }
        }
        return p;
    }

    /// Name the prop a cue touches, if there is one.
    public string? Thing(string? key)
    {
        if (!Touches(key)) return null;
        var to = Beats.O(key!).O("hand")["to"];
        if (!to.IsString()) return null;
        string name = Split(to.Str()).Head;
        return Props.ContainsKey(name) ? name : null;
    }

    public bool Touches(string? key)
    {
        if (key == null) return false;
        var hand = Beats.O(key).O("hand");
        return hand.ContainsKey("grip") && !Rest(hand["to"]);
    }

    public int Begins(HandStep step) => step.Key == step.By
        ? step.At - Beats.O(step.By).O("hand").I("rise") : step.At;

    public int Lands(HandStep step) => step.Key == step.By
        ? step.At : step.At + Beats.O(step.By).O("hand").I("fall");

    /// Skin may press into a held thing by the largest declared grip allowance.
    public double Give(string actor, string side, string name)
    {
        double sink = Math.Max(.004, Props.O(name).O("grip").N("sink"));
        if (!Steps.TryGetValue((actor, side), out var list)) return sink;
        foreach (var (_, key, _) in list)
        {
            if (!Touches(key)) continue;
            var hand = Beats.O(key!).O("hand");
            if (hand["to"].IsString() && Split(hand.S("to")).Head == name)
                sink = Math.Max(sink, hand.O("grip").N("sink"));
        }
        return sink;
    }

    public (Vec At, Mat Turn, Vec Out) Spot(JsonNode? name, int frame, string side = "L") =>
        name is JsonArray ? (Vec.From(name), Mat.Identity, Vec.UnitY) : Spot(name.Str(), frame, side);

    /// Resolve a mark, a prop spot, a hand or a point on a body in world space.
    public (Vec At, Mat Turn, Vec Out) Spot(string name, int frame, string side = "L")
    {
        var (head, part) = Split(name);
        if (Props.ContainsKey(head))
        {
            var (at, spin) = Prop(head, frame);
            var local = Props.O(head).O("spots");
            Require(part == "" || local.ContainsKey(part), name,
                    $"name a spot of {head}: {(local.Count > 0 ? string.Join(", ", local.Keys()) : "it has none")}");
            return (at + spin * Vector(local, part), spin, spin.Col(1));
        }
        if (Stage.O("marks")[head] is JsonArray mark) return (Vec.From(mark), Mat.Identity, Vec.UnitY);
        if (Sides.ContainsKey(part))
        {
            var hand = Held(head, part, frame);
            return (hand.At, hand.Turn, hand.Out);
        }
        Pose p = Figure(head, frame);
        var (point, own) = Split(part);
        var body = Plan.Setup.House.O("body");
        Require(body.ContainsKey(point) && (own == "" || Sides.ContainsKey(own)), name,
                $"name a part of {head}: {string.Join(", ", body.Keys())}, L, R, with .R after it for the right one");
        var row = body.A(point);
        Vec mirror = new(Sides[own == "" ? side : own], 1, 1);
        var (origin, rotation) = row[0].Str() switch
        {
            "head" => (p.H + (RoleFit?.Key == head ? RoleFit.HeadOffset(p, point) : Vec.Zero), p.R["head"]),
            "chest" => (p.S, p.C),
            "hips" => (p.P["root"], p.R["root"]),
            _ => throw new Failure($"Unknown body anchor for {point}")
        };
        Vec offset = Vec.From(row[1]), normal = Vec.From(row[2]);
        Vec outward = rotation * (normal * mirror / normal.Length);
        Vec up = row.Count > 3 ? rotation * (Vec.From(row[3]) * mirror)
            : Math.Abs(outward.Dot(rotation.Col(1))) < .9 ? rotation.Col(1) : rotation.Col(2);
        up -= up.Dot(outward) * outward;
        up /= up.Length;
        return (origin + rotation * (offset * mirror), Mat.Columns(up.Cross(outward), up, outward), outward);
    }

    public (Vec At, Mat Turn, Vec Out, Vec Wrist) Held(string key, string side, int frame) =>
        held.Get((key, side, frame), BuildHeld);

    private (Vec, Mat, Vec, Vec) BuildHeld((string Actor, string Side, int Frame) item)
    {
        var (key, side, frame) = item;
        var p = Figure(key, frame) with { };
        Hands.Repose(p, new Dictionary<string, Arm> { [side] = Arm(key, side, frame) });
        var (fwd, palm) = Hands.HandAxes(p, side);
        return (Hands.Grip(p, side), Palmed(fwd, palm), -palm, p.P["wrist." + side]);
    }
}
