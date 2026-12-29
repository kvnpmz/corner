namespace Gia;

public sealed record Command(Func<Context, Result> Run, string Description, params string[] Examples);

public static class Parts
{
    public sealed record DrawingPath(bool Portable);
    public static readonly IReadOnlyDictionary<string, DrawingPath> Drawing = new Dictionary<string, DrawingPath>
    {
        ["native"] = new(false),
        ["portable"] = new(true)
    };

    public static DrawingPath Painter(Context ctx)
    {
        string strategy = ctx.Settings.Text("drawing.path","native");
        return Drawing.TryGetValue(strategy,out var path) ? path : throw Failure.Usage($"Unknown drawing path {strategy}");
    }

    public static readonly IReadOnlyDictionary<string, Func<string?, bool>> Encoders = new Dictionary<string, Func<string?, bool>>
    {
        ["superfast"] = mode => mode is "turn" or "fit" or "clip" or "workprint",
        ["fast"] = mode => mode is not ("turn" or "fit" or "clip" or "workprint")
    };

    public static readonly IReadOnlyDictionary<string, IVoice> Voices = new Dictionary<string, IVoice>
    {
        ["pocket"] = new ExternalVoice("pocket_tts", "pocket-tts 3.3.0", "marv", "javert", "jean"),
        ["phonon"] = new ExternalVoice("phonon", "ptts 0.9.0")
    };

    public static readonly IReadOnlyDictionary<string, Func<Context, IListener>> Listeners = new Dictionary<string, Func<Context, IListener>>
    {
        ["nano"] = ctx => new Nano(ctx,ctx.Settings.Number("listener.threads"))
    };

    public static IListener Listener(Context ctx)
    {
        string name = ctx.Settings.Text("listener.name","nano");
        return Listeners.TryGetValue(name,out var create) ? create(ctx) : throw Failure.Usage($"Unknown listener {name}");
    }

    public static readonly Dictionary<string, Command> Commands = new(StringComparer.Ordinal)
    {
        ["build"] = new(Build.Run, "Build and wait", "gia build 56 voices", "gia build 56 approve", "gia build 56 prep", "gia build 56 workprint", "gia build 56 look"),
        ["check"] = new(Check.Run, "Test the scene", "gia check 56", "gia check 56 --deep", "gia check 56 --replay"),
        ["convert"] = new(ConvertFilm.Run, "Translate released cues and readings into editable Lua", "gia convert 56"),
        ["direct"] = new(Direct.Run, "Check, measure and preview a scene", "gia direct actions", "gia direct 56 compile", "gia direct 56 shot shoe", "gia direct 56 geometry 665", "gia direct 56 rehearse 0,39,ride", "gia direct 56 preview ride"),
        ["doctor"] = new(Doctor.Run, "Check this computer and prove the film tools work together", "gia doctor --json"),
        ["geometry"] = new(Geometry.Run, "Dress a cast member and count the triangles and material maps", "gia geometry --cast M", "gia geometry --cast D --path legacy --portrait --glb"),
        ["help"] = new(Help.Run, "List commands or explain one", "gia help doctor")
    };

    public static Dictionary<string, string[]> Strategies() => new()
    {
        ["voices"] = Voices.Keys.ToArray(),
        ["listener"] = Listeners.Keys.ToArray(),
        ["drawing"] = Drawing.Keys.ToArray(),
        ["encoder"] = Encoders.Keys.ToArray(),
        ["workers"] = Capacity.Sizing.Keys.ToArray(),
        ["commands"] = Commands.Keys.Order().ToArray()
    };
}
