using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public sealed partial class FilmLua
{
    int nextClip;
    internal int ClipId() => checked(++nextClip);
    internal Rng Stream(int id) => streams[id];
    internal void Unbind(string name) => callbacks.Remove(name);

    public bool Present(string module) => Run("present", module, "", [])!.GetValue<bool>();
}

/// Native waveform operations for one film, with temporary clip handles scoped to a single hook.
internal sealed partial class LuaAudio : IDisposable
{
    const long MaxBytes = 128L * 1024 * 1024;
    const int MaxLength = 60*Sound.Rate;
    readonly FilmLua lua;
    readonly MixSession? session;
    readonly Animation? motion;
    readonly IReadOnlyDictionary<string, float[]>? layers;
    readonly Dictionary<int, SoundClip> clips = [];
    long bytes, work;
    int calls;
    bool designing;

    public LuaAudio(FilmLua lua, MixSession? session = null, IReadOnlyDictionary<string, float[]>? layers = null,
                    Animation? motion = null)
    {
        this.lua = lua;
        this.session = session;
        this.motion = motion;
        this.layers = layers;
        lua.Bind("audio", Execute).Bind("mix", Mix).Bind("audio.keep", Keep);
    }

    void Charge(long samples = 0)
    {
        work = checked(work + samples);
        Require(samples >= 0 && work <= 500_000_000 && ++calls <= 50000, "audio", "operation limit reached");
    }

    JsonArray Store(SoundClip clip)
    {
        Charge(clip.Samples.LongLength);
        bytes = checked(bytes + clip.Samples.LongLength * sizeof(double));
        Require(bytes <= MaxBytes, "audio", "temporary sample memory limit reached");
        int id = lua.ClipId();
        clips.Add(id, clip);
        return new JsonArray(id, clip.Length, clip.Channels, bytes > MaxBytes/2);
    }

    JsonNode? Keep(JsonNode?[] args)
    {
        Charge();
        var available = args[0].Arr().Select(Data.Int).ToHashSet();
        foreach (int id in clips.Keys.Where(id => !available.Contains(id)).ToArray())
        {
            bytes -= clips[id].Samples.LongLength * sizeof(double);
            clips.Remove(id);
        }
        return null;
    }

    void Reset()
    {
        clips.Clear();
        bytes = 0;
        work = 0;
        calls = 0;
        designing = false;
    }

    SoundClip Get(JsonNode? node)
    {
        int id = node.Arr()[0].Int();
        Require(clips.TryGetValue(id, out var result), "audio", "use a live clip from this hook");
        return result;
    }

    public SoundClip Transform(string function, SoundClip input, params JsonNode?[] args)
    {
        try
        {
            var value = lua.Call("house.audio", function, [..args, Store(input)]);
            return Get(value);
        }
        finally { Reset(); }
    }

    public void Reflection(JsonObject e, SoundClip input)
    {
        try
        {
            designing = true;
            lua.Call("house.audio", "reflection", e, Store(input));
        }
        finally { Reset(); }
    }

    public void Design(ScenePlan plan)
    {
        try
        {
            designing = true;
            lua.Call("house.audio", "design", plan.Events, checked(plan.Frames * Sound.Spf));
        }
        finally { Reset(); }
    }

    public void CheckStems(ScenePlan plan)
    {
        try { lua.Call("house.audio", "check_stems", plan.Events, checked(plan.Frames * Sound.Spf)); }
        finally { Reset(); }
    }

    JsonNode? Mix(JsonNode?[] args)
    {
        Require(designing && session != null, "audio", "place clips only from design or reflection");
        string op = args[0].Str();
        if (op == "contacts")
        {
            Require(motion != null && motion.Slots.ContainsKey("walk"), "contacts", "use the performed walk during the sound design");
            string[] keys = args.Length<2 || args[1]==null ? [..motion.Actors.Keys] : args[1].Strings();
            Require(keys.Distinct().Count()==keys.Length, "contacts", "give each actor once");
            int column=motion.Slots["walk"];
            var walks=new Dictionary<string,double[]>();
            foreach(string actor in keys)
            {
                Require(motion.Actors.TryGetValue(actor,out var rows) && rows.Length==session.Plan.Frames, actor, "choose an actor in this film");
                Charge(rows.Length);
                walks.Add(actor, System.Array.ConvertAll(rows,row=>row[column]));
            }
            return Data.Array(Footsteps.Contacts(walks).Select(c=>new {frame=c.Frame, actor=c.Actor, side=c.Side}));
        }
        string name = op == "engine" ? "engine" : args[1].Str();
        int From(int i) => args.Length > i && args[i] != null ? args[i].Int() : 0;
        int To(int i) => args.Length > i && args[i] != null ? args[i].Int() : session.Samples;
        Charge();
        switch (op)
        {
            case "add":
                var x = Get(args[2]);
                Charge(x.Length);
                session.Add(name, x, args[3].Obj());
                break;
            case "fx":
                var options = args[2].Obj();
                var (first, last) = session.Span(name, options["at"], options["until"]);
                var duration = options["seconds"]?.Num() ??
                    (options["until"] == null ? Sound.Effects.GetValueOrDefault(name).Duration : null);
                Charge(duration == null ? (last-first)*Sound.Spf : checked((int)(duration*Sound.Rate)));
                session.Fx(name, options);
                break;
            case "radio":
                Charge((long)session.Samples * (args[2].Obj().A("then").Count+1));
                session.Radio(name, args[2].Obj());
                break;
            case "engine":
                Charge((long)session.Samples * (args[1].Obj().A("then").Count+1));
                session.Engine(args[1].Obj());
                break;
            case "saturate":
                Charge(session.Samples);
                session.Saturate(name, From(4), To(5), args[2].Num(), args[3].Num());
                break;
            case "set": case "multiply": case "overlay":
                var clip = args[2].IsNumber() ? new SoundClip([args[2].Num()], 1, true) : Get(args[2]);
                Charge(To(4) - From(3));
                session.Edit(op, name, From(3), To(4), clip);
                break;
            default: throw new Failure($"unknown mixing operation {op}");
        }
        return null;
    }

    public void Dispose()
    {
        Reset();
        lua.Unbind("audio");
        lua.Unbind("mix");
        lua.Unbind("audio.keep");
    }
}
