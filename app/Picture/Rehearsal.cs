using System.Globalization;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace Gia;

public static partial class Rehearsal
{
    /// Reuse the checked performance, or run one compile in memory when a writer has changed the scene.
    public static (Performance Show,bool Current) Scene(Context ctx)
    {
        try { return (Directed.Load(ctx),true); }
        catch (Failure e) when (e.Message.Contains("stale direction, run gia build ",StringComparison.Ordinal))
        {
            return (Directed.Compile(ctx,false),false);
        }
    }

    /// Try distinct changes to one existing cue or prop, leaving the authored scene untouched.
    public static JsonObject Variant(JsonObject source, string setting)
    {
        int split = setting.IndexOf('=');
        string key = split < 0 ? setting : setting[..split];
        JsonNode? changes;
        try { changes = JsonNode.Parse(split < 0 ? "" : setting[(split+1)..]); }
        catch (JsonException) { throw Failure.Usage("use --try ID= followed by a JSON object of settings"); }
        if (changes is not JsonObject patch || patch.Count == 0 || patch.ContainsKey("id"))
            throw Failure.Usage("try settings as a nonempty object without changing the ID");
        var scene = source.DeepClone().AsObject();
        if (key.StartsWith("props.",StringComparison.Ordinal))
        {
            var props = scene.O("props");
            string name = key[6..];
            if (!props.TryGetPropertyValue(name,out var value)) throw Failure.Usage($"{key}: choose a prop from scene.lua");
            var original = value.IsString() && value.Str() is "lua" or "python" ?
                new JsonObject { ["at"] = value.Str() } : value.Obj();
            props[name] = original.Merge(patch);
            return scene;
        }
        var rows = Directions.ActionRows(scene.A("actions"));
        var cues = Directions.Index(rows,"cue");
        if (!cues.TryGetValue(key,out var row)) throw Failure.Usage($"{key}: choose a cue ID or props.NAME");
        rows[rows.IndexOf(row)] = row.Merge(patch);
        scene["actions"] = rows;
        return scene;
    }

    /// Use the audition's measured words without writing a lock. Only draft playback assumes pick zero.
    public static (Performance Show,string[] Assumed) Draft(Context ctx)
    {
        using var lua = new FilmLua(ctx.Film,ctx.House);
        string path = Voicebank.Options(ctx);
        if (!File.Exists(path) && Voicebank.ScriptLines(File.ReadAllText(Files.Inside(ctx.Film,"script.md"))).Count != 0)
            throw Failure.Usage($"finish the audition first with gia build {ctx.Episode} voices");
        var bank = File.Exists(path) ? Files.Load(path).Obj() : new();
        var events = new JsonArray();
        var assumed = new List<string>();
        foreach (var (key,_,line,guessed) in Voicebank.Projected(ctx,lua,bank,draft:true))
        {
            Voicebank.Recording(ctx,line);
            events.Add(line.DeepClone());
            if (guessed) assumed.Add(key);
        }
        return (Directed.Play(ctx,lua,events),assumed.ToArray());
    }

    /// Reapply motion and camera hooks for one temporary edit. The script, recordings and voice times are shared.
    public static Performance Alternative(Context ctx, Performance source, JsonObject scene)
    {
        using var lua = new FilmLua(ctx.Film,ctx.House);
        var plan = Directions.Resolve(scene,source.Plan.Events,source.Plan.Setup.House,source.Animation.Columns);
        if (plan.Frames != source.Plan.Frames || !JsonNode.DeepEquals(plan.Board["shots"],source.Plan.Board["shots"]))
            return Directed.Play(ctx,lua,source.Plan.Events,scene);
        var hooks = new FilmHooks(lua,plan);
        var animation = Directions.Animate(plan,source.Articulation,hooks);
        var crew = LuaSet.CameraCrew(ctx,lua,plan,animation,hooks);
        var cameras = Directions.CameraFrames(plan,hooks,(key,frame) =>
        {
            var (at,turn,_) = crew.Spot(key,frame);
            return (at,turn);
        });
        return source with { Plan = plan, Animation = animation, Cameras = cameras };
    }

    internal static double[] Numbers(string spec, int count, string fix)
    {
        var parts = spec.Split(',');
        var values = new double[count];
        if (parts.Length != count) throw Failure.Usage(fix);
        for (int i = 0; i < count; i++)
            if (!double.TryParse(parts[i],NumberStyles.Float,CultureInfo.InvariantCulture,out values[i]) || !double.IsFinite(values[i]))
                throw Failure.Usage(fix);
        return values;
    }

    public static CameraRow Lens(string spec)
    {
        const string fix = "use --lens X,Y,Z,X,Y,Z,FOV with a valid position, aim and field of view";
        var row = Numbers(spec,7,fix);
        var eye = new Vec(row.AsSpan(0,3));
        var aim = new Vec(row.AsSpan(3,3));
        if (!(row[6] > 0 && row[6] < 180 && (eye-aim).Length > 1e-6 && (eye.X != aim.X || eye.Z != aim.Z)))
            throw Failure.Usage(fix);
        return new("",eye,aim,row[6]);
    }
}
