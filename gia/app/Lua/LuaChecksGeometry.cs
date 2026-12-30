using System.Runtime.CompilerServices;
using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public sealed partial class LuaSet
{
    private readonly ConditionalWeakTable<Mesh,Dictionary<string,float[][]>> snapshots = new();
    private readonly Dictionary<int,float[][]> shapes = [];
    private IReadOnlyDictionary<string,(Pose Pose,Mesh Mesh)>? checking;

    /// Ask the film for its ground model once, then evaluate the shoe vertices in the host.
    public double[] Floor(string actor, int frame, Vec[] shoes)
    {
        var result = Call("checks","floor",actor,frame,new JsonObject { ["count"] = shoes.Length, ["car"] = Cabin.Floor });
        if (result.IsNumber()) return [result.Num()];
        var rule = result.Obj();
        double[] heights = new double[shoes.Length];
        switch (rule.S("kind"))
        {
            case "steps":
                double tread = rule["tread"].Num(), rise = rule["rise"].Num();
                Require(tread > 0,"checks.floor","give the stairs a positive tread");
                for (int i = 0; i < shoes.Length; i++) heights[i] = Math.Ceiling(-shoes[i].Z/tread)*rise;
                break;
            case "split":
                double z = rule["z"].Num(), before = rule["before"].Num(), after = rule["after"].Num();
                for (int i = 0; i < shoes.Length; i++) heights[i] = shoes[i].Z <= z ? before : after;
                break;
            default:
                throw new Failure("checks.floor: return a height, steps or a split floor");
        }
        Require(heights.All(double.IsFinite),"checks.floor","use finite ground heights");
        return heights;
    }

    private int KeepShape(float[][] blocks)
    {
        Require(shapes.Count < 1024,"checks.crossings","use fewer temporary shapes");
        int id = lua.NextDrawing();
        shapes.Add(id,blocks);
        return id;
    }

    private JsonNode? CheckGeometry(JsonNode?[] a)
    {
        CheckScope();
        string operation = a[0].Str();
        if (operation == "snapshot")
        {
            if (mesh == null || checking != null || parts.Count > 0)
                throw new Failure("Take a snapshot of a dressed actor inside set.details");
            string name = a[1].Str();
            var named = snapshots.GetOrCreateValue(mesh);
            Require(name.Length is > 0 and <= 256 && named.Count < 16 && !named.ContainsKey(name),
                "set.details","use a distinct name for each of up to 16 snapshots");
            named[name] = MeshChecks.Blocks(mesh);
            return null;
        }
        if (checking == null) throw new Failure("Use temporary shapes only in checks.crossings");
        switch (operation)
        {
            case "shown":
                string prop = a[1].Str();
                return Painters.Contains(prop) && crew.Shown(prop,a[2].Int());
            case "hands":
                string key = a[1].Str();
                Require(checking.TryGetValue(key,out var person),"checks.crossings","choose a visible actor");
                var actor = Resolve?.Invoke(key) ?? throw new Failure($"No actor for {key}");
                var hands = MeshChecks.Hands(person.Mesh,actor);
                return new JsonObject { ["L"] = KeepShape([hands[0]]), ["R"] = KeepShape([hands[1]]) };
            case "start":
                Require(mesh == null,"checks.crossings","finish the previous shape");
                mesh = new Mesh();
                return null;
            case "finish":
                Require(mesh != null && placements.Count == 0 && parts.Count == 0,
                    "checks.crossings","finish all placements before returning a shape");
                Mesh done = mesh;
                mesh = null;
                return a[1].Bool() ? KeepShape(MeshChecks.Blocks(done)) : null;
            default:
                throw new Failure($"Unknown geometry operation {operation}");
        }
    }

    /// Resolve the film's extra contact tests against the dressed people of this frame.
    public ContactPair[] Crossings(int frame, IReadOnlyDictionary<string,(Pose Pose,Mesh Mesh)> people) =>
        Work(null, () =>
        {
            checking = people;
            try
            {
                var visible = new JsonObject();
                foreach (var (key,(pose,body)) in people)
                {
                    var named = new JsonObject();
                    if (snapshots.TryGetValue(body,out var saved))
                        foreach (var (name,blocks) in saved) named[name] = KeepShape(blocks);
                    visible[key] = new JsonObject
                    {
                        ["mesh"] = KeepShape(MeshChecks.Blocks(body)), ["pose"] = Register(pose), ["shapes"] = named
                    };
                }
                var rows = lua.Call(Drawing,"crossings",frame,visible,Node(people.Keys.ToArray())).Arr();
                Require(mesh == null,"checks.crossings","finish each shape");
                return rows.Select(ParsePair).ToArray();
            }
            finally
            {
                checking = null;
                shapes.Clear();
            }
        });

    private ContactPair ParsePair(JsonNode? item)
    {
        var row = item.Arr();
        Require(row.Count is 4 or 5,"checks.crossings","supply two names, two shapes and an optional depth");
        string first = row[0].Str(), second = row[2].Str();
        double allow = row.Count == 5 ? row[4].Num() : 0;
        Require(first.Length > 0 && second.Length > 0 && allow >= 0,
            "checks.crossings","give each side a name and a nonnegative depth");
        float[][] Blocks(int slot) => shapes.TryGetValue(row[slot].Int(),out var blocks)
            ? blocks : throw new Failure("This shape belongs to another crossing check");
        return new(first,Blocks(1),second,Blocks(3),allow);
    }
}
