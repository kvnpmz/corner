using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public sealed record PictureFrame(int Frame, string Set, CameraRow Camera, Layer[] Layers,
                                  JsonObject? Car, JsonObject Values);

/// One worker's copy of a compiled film, its actors, set and authored motion.
public sealed class Play : IDisposable
{
    public Context Context { get; }
    public Performance Show { get; }
    public FilmLua Lua { get; }
    public Crew Crew { get; }
    public LuaSet Staging { get; }
    public JsonObject Checks { get; }
    public Dictionary<string,Figure> Cast { get; }
    public JsonObject[] Cut { get; }
    public JsonObject[] Shots { get; }
    public int Frames => Show.Plan.Frames;
    public string[] Sets { get; }
    public JsonObject Lights { get; }
    readonly Dictionary<string,int> artists;

    public Play(Context ctx, Performance show)
    {
        Context = ctx;
        Show = show;
        Lua = new FilmLua(ctx.Film,ctx.House);
        try
        {
            var hooks = new FilmHooks(Lua,show.Plan);
            Crew = Performance.Playback(show.Plan,show.Animation,hooks);
            Staging = new LuaSet(Lua,show,Crew);
            Checks = Lua.Present("checks") ? Lua.Read("checks").Obj() : [];
            Cast = Ensemble.Register(show.Plan.Setup.Actors.Keys(),ctx.Episode!.Value,Checks.O("cast"));
            Staging.Resolve = Actor;
            foreach (var actor in Cast.Values) Staging.Fit(actor);
            var others = Cast.Keys.Where(k => k != "M" && k != "G");
            artists = new[] { "M","G" }.Concat(others).Index().ToDictionary(k => k.Item,k => k.Index);
            Shots = show.Plan.Board.A("shots").Select(Data.Obj).ToArray();
            Cut = new JsonObject[Frames];
            int pos = 0;
            foreach (var shot in Shots)
            {
                int start = shot.I("start"), end = shot.I("end");
                Require(start == pos && end > start && end <= Frames && end-start == shot.I("duration"),
                    shot.S("id"),"use a continuous shot list");
                System.Array.Fill(Cut,shot,start,end-start);
                pos = end;
            }
            Require(pos == Frames,"shots.json","finish on the final frame");
            Sets = Staging.Single ? [""] : Shots.Select(s => s.S("set")).Distinct().ToArray();
            Lights = Lua.Read("house.lights").Obj();
        }
        catch
        {
            Lua.Dispose();
            throw;
        }
    }

    public void Dispose() => Lua.Dispose();

    public Figure Actor(string key) => Cast.TryGetValue(key,out var actor) ? actor :
        throw new Failure($"{key}: name an actor in the scene");

    internal int Artist(string key) => artists[key];

    public string Place(int frame) => Staging.Single ? "" : Cut[frame].S("set");

    public Pose Pose(string key, int frame) => Staging.Pose(key,frame);

    public (Pose Pose,Mesh Mesh) Person(string key, int frame)
    {
        var actor = Actor(key);
        var p = Pose(key,frame);
        var m = new Mesh();
        actor.Draw(m,p,frame);
        Staging.Details(key,m,p);
        return (p,m);
    }

    public Dictionary<string,float[]> Build(string name)
    {
        Require(Sets.Contains(name),name,"choose a set in the edit");
        var set = Staging.Build(name);
        return Staging.Plain ? Studio.Plain(set,30) : set.Pack();
    }

    static ContactShadow Shadow(JsonNode? node)
    {
        var pair = node.Arr();
        Require(pair.Count == 2,"shadow","supply a position and shape");
        var a = pair[0].Doubles();
        var b = pair[1].Doubles();
        Require(a.Length == 4 && b.Length == 4 && a[3] is >= 0 and <= 1 && Math.Min(b[0],b[1]) > 0,
            "shadow","choose two positive radii and strength from zero to one");
        return new(new Vec(a.AsSpan(0,3)),a[3],b[0],b[1],b[2],b[3]);
    }

    /// Build the visible actors and props in order and carry the shadow uniforms with the set.
    public PictureFrame Prepare(int frame)
    {
        Require((uint)frame < Frames,"frame",$"choose a frame from 0 to {Frames-1}");
        var layers = new List<Layer> { new() };
        var spots = Staging.Extra(frame).Select(Shadow).ToList();
        foreach (var actor in Cut[frame].A("visible").Strings())
        {
            var (p,m) = Person(actor,frame);
            layers.Add(new(Printed.Pack(Cast[actor],p,m),Cast[actor].Bind,new()
            {
                ["cabin"] = 2, ["artist"] = artists[actor], ["anchor"] = p.S, ["speech"] = p.Talk
            }));
            if (Staging.Shadows) spots.AddRange(Studio.Under(p));
        }
        var props = new Mesh();
        Staging.DrawProps(props,frame);
        Staging.Moving(props,frame);
        var moving = Staging.Plain ? Studio.Plain(props,31) : props.Pack();
        var values = Staging.Values(frame);
        if (!Staging.PropsFirst && moving.Count != 0) layers.Add(new(moving,Uniforms:new() { ["cabin"] = 0 }));
        var shades = Studio.Shades(spots);
        var uniforms = new Dictionary<string,object> { ["cabin"] = 0 };
        if (Staging.Shadows || spots.Count > 0)
        {
            uniforms["shadeCount"] = shades.Count;
            uniforms["shadeAt"] = shades.At;
            uniforms["shadeShape"] = shades.Shape;
        }
        if (Staging.PropsFirst)
            foreach (var (name,value) in values) uniforms[name] = Renderer.Uniform(value);
        layers[0] = new(Staging.PropsFirst ? moving : null, Uniforms:uniforms);
        return new(frame,Place(frame),Show.Cameras[frame],layers.ToArray(),Staging.Car(frame),values);
    }

    /// Measure the live geometry without creating a window or touching the saved cut.
    public static Result Geometry(Context ctx, int frame)
    {
        using var play = new Play(ctx,Directed.Compile(ctx,false));
        var picture = play.Prepare(frame);
        var layers = picture.Layers.Select((v,i) =>
        {
            var source = i == 0 ? play.Build(picture.Set) : v.Mesh!;
            var counts = source.ToDictionary(t => t.Key,t => t.Value.Length/Packed.Stride);
            if (i == 0 && v.Mesh != null)
                foreach (var (name,data) in v.Mesh) counts[name] = counts.GetValueOrDefault(name)+data.Length/Packed.Stride;
            return counts;
        }).ToArray();
        int vertices = layers.Sum(x => x.Values.Sum());
        var result = new Result().Note($"Frame {frame} • {play.Cut[frame].S("id")} • {layers.Length} layers • {vertices:N0} vertices");
        result.Data["geometry"] = new { frame, shot = play.Cut[frame].S("id"), set = picture.Set, vertices, layers, car = picture.Car };
        return result;
    }
}
