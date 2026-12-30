using System.Text.Json.Nodes;

namespace Gia;

/// Call the film's own motion, lens and prop functions against its resolved clock.
public sealed class FilmHooks : IFilmHooks
{
    private readonly FilmLua lua;
    private readonly ScenePlan plan;
    private readonly Dictionary<string, string?> modules = new(StringComparer.Ordinal);
    private readonly Dictionary<string, int> frames = new(StringComparer.Ordinal);

    public FilmHooks(FilmLua lua, ScenePlan plan)
    {
        this.lua = lua;
        this.plan = plan;
        lua.Bind("when", When);
        lua.Bind("spot", _ => throw new Failure("The crew is still being put together, call spot after resolving the edit"));
        lua.Bind("prop_at", _ => throw new Failure("The crew is still being put together, call prop_at after resolving the edit"));
    }

    /// Resolve a mark or prop against the same crew used to pose the actors.
    public void Attach(Func<string, int, string, (Vec, Mat, Vec)> spot, Func<string, int, (Vec, Mat)> prop)
    {
        lua.Bind("spot", args =>
        {
            Data.Require(args.Length is 2 or 3, "spot", "supply a name, frame and optional hand");
            string side = args.Length == 3 ? args[2].Str() : "L";
            Data.Require(side is "L" or "R", "spot", "choose L or R");
            var (at, turn, normal) = spot(args[0].Str(), args[1].Int(), side);
            return new JsonArray(at.ToJson(), turn.ToJson(), normal.ToJson());
        });
        lua.Bind("prop_at", args =>
        {
            Data.Require(args.Length == 2, "prop_at", "supply a prop name and frame");
            var (at, turn) = prop(args[0].Str(), args[1].Int());
            return new JsonArray(at.ToJson(), turn.ToJson());
        });
    }

    private JsonNode When(JsonNode?[] args)
    {
        Data.Require(args.Length == 1, "when", "supply one frame or anchor");
        if (args[0].IsInt()) return args[0].Int();
        string anchor = args[0].Str();
        if (!frames.TryGetValue(anchor, out int frame))
            frames.Add(anchor, frame = Directions.When(plan, anchor));
        return frame;
    }

    private string? Module(string function)
    {
        if (!modules.TryGetValue(function, out var module))
        {
            module = lua.Has("scene", function) ? "scene" : lua.Has("set", function) ? "set" : null;
            modules.Add(function, module);
        }
        return module;
    }

    private JsonArray Tuple(string function, params JsonNode?[] arguments)
    {
        var module = Module(function) ?? throw new Failure($"Define {function} in scene.lua or set.lua");
        var values = lua.CallTuple(module, function, arguments);
        return values is [JsonArray row] ? row : values;
    }

    public JsonNode? Base(string actor, int frame, double[] speech)
    {
        var module = Module("base");
        return module == null ? null : lua.CallBase(module, actor, frame, plan.Events, Data.Array(speech));
    }

    public double[] Camera(int frame, JsonObject shot)
    {
        var parts = Tuple("camera", frame, shot);
        if (parts.Count == 7) return parts.Doubles();
        Data.Require(parts.Count == 3 && parts[0] is JsonArray { Count: 3 } && parts[1] is JsonArray { Count: 3 },
            $"camera at frame {frame}", "return the eye, aim and vertical field of view");
        return [..parts[0].Doubles(), ..parts[1].Doubles(), parts[2].Num()];
    }

    public (Vec, Mat) Prop(string name, int frame)
    {
        var parts = Tuple("prop", name, frame);
        Data.Require(parts.Count == 2 && parts[0] is JsonArray { Count: 3 } &&
            parts[1] is JsonArray { Count: 3 } rows && rows.All(row => row is JsonArray { Count: 3 }),
            $"{name} at frame {frame}", "return a position and three rows of rotation");
        return (Vec.From(parts[0]), Mat.From(parts[1]));
    }
}
