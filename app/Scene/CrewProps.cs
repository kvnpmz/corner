using System.Text.Json.Nodes;
using static Gia.Business;
using static Gia.Data;

namespace Gia;

public sealed partial class Crew
{
    /// Locate a prop on a frame, refusing circular dependencies between props and hands.
    public (Vec At, Mat Turn) Prop(string name, int frame) => props.Get((name, frame), BuildProp);

    private (Vec, Mat) BuildProp((string Name, int Frame) item)
    {
        var (name, f) = item;
        Require(Props.ContainsKey(name), name, "choose a prop declared in the scene");
        var row = Props.O(name);
        bool hook = Hook(row["at"]);
        Require(!hook || other != null, name, "define prop(name, frame) in scene.lua or set.lua and return its position and rotation");
        Require(busy.Add(item), name, $"is carried by something that waits for it on frame {f}");
        try
        {
            return hook ? other!(name, f) : Travel(name, row, f);
        }
        finally { busy.Remove(item); }
    }

    private static double Curve(string name, double t) => name switch
    {
        "ease" => t * t * (3 - 2 * t),
        "linear" => t,
        "drop" => t * t,
        "arrive" => 1 - Math.Pow(1 - t, 3),
        _ => throw new Failure($"Unknown prop curve {name}")
    };

    private (Vec, Mat) Travel(string name, JsonObject row, int f, int count = -1)
    {
        var (at, spin, normal) = Spot(row["at"], f);
        if (row["grip"] is JsonObject grip)
        {
            var (key, side) = Split(row.S("at"));
            var (wrist, fwd, palm) = Fixed(grip, side);
            spin *= Palmed(fwd, palm).T;
            at = Held(key, side, f).Wrist - spin * wrist;
        }
        var spots = row.O("spots");
        var body = row["solid"] as JsonObject;
        Vec angle = row.ContainsKey("turn") ? Turn(row["turn"], name) : Vec.Zero;
        Vec By(JsonObject move) => move["by"].IsString() ? Vector(spots, move.S("by")) : Vec.Zero;
        Vec Clear(JsonNode? place, JsonObject move, Vec outward) =>
            body != null && move["by"] == null && PartIs(place, "front") ? outward : Vec.Zero;
        Vec by = By(row), off = Clear(row["at"], row, normal);
        int i = 0;
        foreach (var (go, peak) in Begun(name, f))
        {
            if (i == count) break;
            if (go.ContainsKey("with"))
            {
                var (old, prior) = Travel(name, row, peak, i);
                var (origin, first, _) = Spot(go["with"], peak);
                var (there, now, _) = Spot(go["with"], f);
                at = there + now * first.T * (old - origin);
                spin = now * first.T * prior;
                angle = by = off = Vec.Zero;
                i++;
                continue;
            }
            int over = go.I("over");
            double w = over == 0 ? 1 : Curve(go.S("curve"), Math.Min(1, 1 - (double)(peak - f) / over));
            if (go.ContainsKey("to"))
            {
                var (there, now, outward) = Spot(go["to"], f);
                at = Lerp(at, there, w) + Math.Sin(Math.PI * w) * Vec.From(go["arc"]);
                spin = Rotation.Slerp(spin, now, w);
                by = Lerp(by, By(go), w);
                off = Lerp(off, Clear(go["to"], go, outward), w);
            }
            if (go.ContainsKey("turn")) angle = Lerp(angle, Vec.From(go["turn"]), w);
            i++;
        }
        spin *= Rotation.Euler(angle.X, angle.Y, angle.Z);
        if (off != Vec.Zero) at += Reaches(body!, -(off * spin) / off.Length) * off;
        return (at - spin * by, spin);
    }

    /// Return all moves that have begun, including completed motion, in arrival order.
    public IEnumerable<(JsonObject Move, int Peak)> Begun(string name, int frame)
    {
        if (!moves.TryGetValue(name, out var list)) yield break;
        foreach (string id in list)
        {
            var beat = Beats.O(id);
            var go = beat.O("move");
            int peak = beat.I("peak"), over = go.I("over"), begin = peak - over;
            if (frame < begin || (frame == begin && (over != 0 || go.ContainsKey("with")))) break;
            yield return (go, peak);
        }
    }

    private int? Taken(string key, string side, string name, int f)
    {
        int? since = null;
        foreach (var (go, peak) in Begun(name, f))
            if (go.ContainsKey("with") || go.ContainsKey("to"))
                since = go["with"].IsString() && go.S("with") == key + "." + side ? peak : null;
        return since;
    }

    /// Return the actor carrying a prop, following intermediate props back to the actor.
    public string? Owner(string name, int frame)
    {
        var seen = new HashSet<string>();
        while (true)
        {
            Require(seen.Add(name), name, $"is carried by something that waits for it on frame {frame}");
            var at = Props.O(name)["at"];
            foreach (var (go, _) in Begun(name, frame)) at = go["with"] ?? go["to"] ?? at;
            if (!at.IsString() || Hook(at)) return null;
            string head = Split(at.Str()).Head;
            if (!Props.ContainsKey(head)) return Stage.O("marks").ContainsKey(head) ? null : head;
            name = head;
        }
    }

    private (string? Name, JsonObject? Grip) Riding(string key, string side, int frame)
    {
        string hand = key + "." + side;
        foreach (var (name, data) in Props)
        {
            var row = data.Obj();
            var anchor = row["at"];
            var grip = row["grip"] as JsonObject;
            foreach (var (go, peak) in Begun(name, frame))
            {
                if (go.ContainsKey("with"))
                {
                    anchor = go["with"];
                    grip = null;
                    if (!Steps.TryGetValue((key, side), out var steps)) continue;
                    foreach (var (_, cue, _) in steps)
                    {
                        if (cue == null || Thing(cue) != name || Beats.O(cue).I("peak") > peak) continue;
                        grip = Beats.O(cue).O("hand").O("grip");
                    }
                }
                else if (go.ContainsKey("to"))
                {
                    anchor = go["to"];
                    grip = null;
                }
            }
            if (grip != null && anchor.IsString() && anchor.Str() == hand) return (name, grip);
        }
        return (null, null);
    }

    /// Check whether a prop is hidden in a pocket now.
    public bool Stowed(string name, int frame)
    {
        bool inside = PartIs(Props.O(name)["at"], "pocket");
        foreach (var (go, peak) in Begun(name, frame))
            if (go.ContainsKey("to") || go.ContainsKey("with"))
                inside = PartIs(go["to"], "pocket") && frame >= peak;
        return inside;
    }

    private JsonObject Shot(int frame)
    {
        foreach (var value in Plan.Board.A("shots"))
        {
            var shot = value.Obj();
            if (shot.I("start") <= frame && frame < shot.I("end")) return shot;
        }
        throw new Failure($"No shot covers frame {frame}");
    }

    public bool Shown(string name, int frame)
    {
        var shot = Shot(frame);
        if (Props.O(name).S("set", shot.S("set")) != shot.S("set") || Stowed(name, frame)) return false;
        var actor = Owner(name, frame);
        return actor == null || shot.A("visible").Any(item => item.Str() == actor);
    }

    /// Locate the visible props, or exactly the requested props regardless of visibility.
    public Dictionary<string, Vec> Places(int frame, IReadOnlySet<string>? names = null) =>
        Props.Keys().Where(name => names?.Contains(name) ?? Shown(name, frame))
             .ToDictionary(name => name, name => Prop(name, frame).At);

    /// Reject drawings that have no prop in the scene.
    public void CheckPainters(IEnumerable<string> painters)
    {
        foreach (string name in painters)
            Require(Props.ContainsKey(name), $"set.lua props {name}", "add it to props in scene.lua");
    }

    /// Report touched props without a drawing for the clearance check.
    public string[] Unchecked(IReadOnlySet<string> painters)
    {
        if (!Used()) return [];
        CheckPainters(painters);
        var found = new SortedSet<string>(StringComparer.Ordinal);
        foreach (var list in Steps.Values)
            foreach (var step in list)
                if (Thing(step.Key) is string name) found.Add(name);
        foreach (var (name, row) in Props)
            if (row.Obj().ContainsKey("grip")) found.Add(name);
        found.ExceptWith(painters);
        return found.Select(name => $"nothing checks hands against {name}, add how it looks to the props in set.lua").ToArray();
    }
}
