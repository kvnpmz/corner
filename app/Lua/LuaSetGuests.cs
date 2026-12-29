using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public sealed partial class LuaSet
{
    internal Crew Crew => crew;
    Dictionary<string,string> guests = new(StringComparer.Ordinal);
    (Figure Actor,Pose Pose)? drawing;

    /// A guest's base pose also moves the camera targets, held objects and hand cues.
    internal static Crew CameraCrew(Context ctx,FilmLua lua,ScenePlan plan,Animation animation,FilmHooks hooks)
    {
        var names = Guest.Modules(ctx,lua,plan.Setup.Actors,Guest.Checks(lua).O("cast"));
        if (names.Count == 0) return Performance.Playback(plan,animation,hooks);
        return WithCrew(lua,new Performance(plan,animation,[],[],new()),hooks,names,true).Crew;
    }

    internal static LuaSet ForPlay(Context ctx,FilmLua lua,Performance show,FilmHooks hooks,JsonObject cast) =>
        WithCrew(lua,show,hooks,Guest.Modules(ctx,lua,show.Plan.Setup.Actors,cast),false);

    static LuaSet WithCrew(FilmLua lua,Performance show,FilmHooks hooks,Dictionary<string,string> names,bool poseOnly)
    {
        LuaSet? stage = null;
        Pose Body(string key,int frame) => names.TryGetValue(key,out string? module)
            ? stage!.GuestPose(module,key,frame) : Perform.Pose(show.Animation.Row(key,frame),frame);
        var crew = Performance.Playback(show.Plan,show.Animation,hooks,names.Count == 0 ? null : Body);
        stage = new LuaSet(lua,show,crew,poseOnly) { guests = names };
        if (names.Count != 0) lua.Bind("guest.draw",stage.Stock);
        return stage;
    }

    Pose GuestPose(string module,string key,int frame)
    {
        Pose Read()
        {
            var row = Data.Node(Channels(key,frame));
            var p = Accept(lua.Call(Drawing,"guest_pose",module,row,frame).Obj());
            Require(p.Frame == frame,key,"return a pose for this frame");
            return p;
        }
        return active ? Read() : Work(null,Read);
    }

    Guest PaintGuest(string module,string key) => Work(null,() =>
    {
        var materials = new JsonObject();
        var maps = new Dictionary<string,PaintMap>(StringComparer.Ordinal);
        foreach (var (label,id) in lua.Call(module,"paint",key).Obj())
        {
            string name = $"guest.{key}.{label}";
            Require(Directions.Identifier(label) && name.Length <= 256,key,"give the material a short name");
            if (!images.TryGetValue(id.Int(),out var image)) throw new Failure($"{key}: finish {label} with :grain or :image");
            materials[label] = name;
            maps.Add(name,image);
        }
        var actor = lua.Call(module,"cast",key,materials).Obj();
        Require(actor.S("id",key) == key,key,"adapter ID differs");
        actor["id"] = key;
        var fit = actor["fit"].Obj();
        Require(fit["adapter"].IsString() && !fit.B("dress"),key,"name a stock adapter in fit and use the module's dress function");
        return new Guest(module,actor,maps);
    });

    internal Dictionary<string,Figure> Cast(int part,JsonObject cast)
    {
        var actors = show.Plan.Setup.Actors.Keys();
        if (guests.Count == 0) return Ensemble.Register(actors,part,cast);
        var fitted = cast.DeepClone().AsObject();
        var roles = new Dictionary<string,Guest>(StringComparer.Ordinal);
        foreach (var (key,module) in guests)
        {
            var role = roles[key] = PaintGuest(module,key);
            fitted[key] = role.Adapter["fit"]!.DeepClone();
        }
        var figures = Ensemble.Register(actors,part,fitted);
        foreach (var (key,role) in roles)
        {
            var actor = figures[key];
            actor.Guest = role;
            actor.DrawOverride = (m,p) => Work(m,() =>
            {
                drawing = (actor,p);
                try { return lua.Call(Drawing,"guest_draw",role.Module,role.Adapter,Register(p)); }
                finally { drawing = null; }
            });
        }
        return figures;
    }

    JsonNode? Stock(JsonNode?[] a)
    {
        CheckScope();
        var subject = drawing ?? sitting ?? throw new Failure("Draw the borrowed figure inside build or dress");
        if (mesh == null || subject.Actor.Guest == null || a[1].Str() != subject.Actor.Key || !ReferenceEquals(Lookup(a[2]),subject.Pose))
            throw new Failure("Use the current guest's mesh, adapter and pose");
        Reserve(60_000);
        switch (a[0].Str())
        {
            case "build": subject.Actor.Build(mesh,subject.Pose); break;
            case "dress": subject.Actor.Dress(mesh,subject.Pose); break;
            default: throw new Failure("Choose build or dress");
        }
        return null;
    }
}
