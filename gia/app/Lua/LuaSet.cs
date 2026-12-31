using System.Text.Json.Nodes;

namespace Gia;

public sealed partial class FilmLua
{
    private int nextDrawing;
    internal int NextDrawing() => checked(++nextDrawing);
}

/// Run the set, prop and acting hooks of one drawing worker.
public sealed partial class LuaSet
{
    private const string Drawing = "house.drawing";
    private readonly FilmLua lua;
    private readonly Performance show;
    private readonly Crew crew;
    private readonly JsonObject[] shots;
    private readonly bool present, details, moving, maps, extra, values;
    private bool active;

    public Func<string, Figure>? Resolve { get; set; }
    public bool HasPose { get; }
    public bool HasCar { get; }
    public bool Single { get; }
    public bool Street { get; }
    public bool Shadows { get; } = true;
    public bool PropsFirst { get; }
    public bool Plain { get; } = true;
    public string? Paint { get; }
    public string[] Painters { get; } = [];

    public LuaSet(FilmLua lua, Performance show, Crew crew) : this(lua,show,crew,false) { }

    LuaSet(FilmLua lua, Performance show, Crew crew, bool poseOnly)
    {
        this.lua = lua;
        this.show = show;
        this.crew = crew;
        shots = new JsonObject[show.Plan.Frames];
        foreach (var row in show.Plan.Board.A("shots"))
        {
            var shot = row.Obj();
            int start = shot.I("start");
            Array.Fill(shots, shot, start, shot.I("end") - start);
        }
        lua.Bind("pose", PoseHook)
           .Bind("joint", Joint)
           .Bind("pose.custom", _ => HasPose)
           .Bind("pose.crew", a =>
           {
               CheckScope();
               return Register(crew.Pose(a[0].Str(), a[1].Int()));
           })
           .Bind("mesh", Shape)
           .Bind("check.geometry", CheckGeometry)
           .Bind("check.lens", CheckLens)
           .Bind("portrait", Portrait)
           .Bind("page", Letter);
        present = !poseOnly && lua.Present("set");
        if (!present) return;
        var settings = Call(Drawing, "settings").Obj();
        HasPose = lua.Has("set", "pose");
        HasCar = settings.B("car");
        Shadows = settings.B("shadows");
        Single = settings.B("single");
        PropsFirst = settings.B("props_first");
        Plain = settings.B("plain");
        Street = settings.B("street");
        Paint = settings["paint"]?.Str();
        if (Paint is not null && (!Paint.EndsWith(".glsl", StringComparison.Ordinal) ||
            Paint != Path.GetFileName(Paint) || Paint.Contains('\\') || Paint.StartsWith('.')))
            throw new Failure("set.paint needs the name of a shader in the film folder");
        Painters = settings.A("painters").Strings();
        crew.CheckPainters(Painters);
        details = lua.Has("set", "details");
        moving = settings.B("moving");
        maps = lua.Has("set", "maps");
        extra = lua.Has("set", "extra");
        values = lua.Has("set", "values");
    }

    private T Work<T>(Mesh? target, Func<T> action)
    {
        if (active) throw new Failure("A drawing hook is already running");
        active = true;
        mesh = target;
        try
        {
            var result = action();
            if (placements.Count != 0 || parts.Count != 0 || sitting != null) throw new Failure("Unfinished placement, portrait or prop");
            return result;
        }
        finally
        {
            while (placements.TryPop(out var place)) place.Dispose();
            parts.Clear();
            poses.Clear();
            pages.Clear();
            images.Clear();
            photos.Clear();
            sitting = null;
            shoot = null;
            pixels = vertices = 0;
            mesh = null;
            active = false;
        }
    }

    /// Call a check in a fresh scope. Its pose and page handles expire as soon as it returns.
    public JsonNode? Call(string module, string hook, params JsonNode?[] args) =>
        Work(null, () => lua.Call(module, hook, args));

    Pose FitPose(string key, Pose pose) => crew.RoleFit?.Key == key ? crew.RoleFit.Fit(pose) : pose;

    public Pose Pose(string key, int frame) => FitPose(key, !HasPose ? crew.Pose(key, frame) :
        Work(null, () => Accept(lua.Call(Drawing, "prepare", key, frame).Obj())));

    public static JsonObject Fields(Pose p) => p.Items;

    /// A film can dress a fitted actor itself while retaining the face and hand rig.
    public void Fit(Figure figure)
    {
        if (!figure.Design.CustomDress) return;
        Data.Require(lua.Has("set", "dress"), figure.Key, "define set.dress for this costume");
        figure.DressOverride = (m,p) => Work(m, () => lua.Call(Drawing, "dress", figure.Key, Register(p)));
    }

    public void Details(string key, Mesh m, Pose p)
    {
        if (details) Work(m, () => lua.Call(Drawing, "details", key, Register(p)));
    }

    public void DrawProp(string name, Mesh m, int frame) =>
        Work(m, () => lua.Call(Drawing, "prop", name, frame));

    public void DrawProps(Mesh m, int frame, IReadOnlySet<string>? names = null)
    {
        foreach (string name in Painters)
        {
            if ((names != null && !names.Contains(name)) || !crew.Shown(name, frame)) continue;
            var (at, turn) = crew.Prop(name, frame);
            using (m.At(at, turn)) DrawProp(name, m, frame);
        }
    }

    public void Moving(Mesh m, int frame)
    {
        if (moving) Work(m, () => lua.Call(Drawing, "moving", frame));
    }

    public Mesh Build(string name)
    {
        var m = new Mesh();
        if (present) Work(m, () => lua.Call(Drawing, "build", name));
        return m;
    }

    public Dictionary<string, PaintMap> Maps(Photographer? photographer = null) => !maps ? [] : Work(null, () =>
    {
        shoot = photographer;
        var result = new Dictionary<string, PaintMap>(StringComparer.Ordinal);
        foreach (var (name, id) in lua.Call("set", "maps").Obj())
        {
            if (guests.Count != 0 && name.StartsWith("guest.",StringComparison.Ordinal)) throw new Failure("Use a separate name for a set map");
            result[name] = images.TryGetValue(id.Int(), out var image) ? image : throw new Failure($"Finish {name} with :grain or :image");
        }
        return result;
    });

    public JsonNode Light(string name) => present ? Call(Drawing, "light", name) ?? "day" : "day";

    public JsonObject? Car(int frame) => !HasCar ? null : Call(Drawing, "car", frame) switch
    {
        null => null,
        JsonObject place => place,
        var flag => flag.Bool() ? new JsonObject() : null
    };

    public JsonArray Extra(int frame) => extra ? Call("set", "extra", frame)?.Arr() ?? [] : [];
    public JsonObject Values(int frame) => values ? Call("set", "values", frame)?.Obj() ?? [] : [];
}
