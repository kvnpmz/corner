namespace Gia;

public sealed record Command(Func<Context, Result> Run, string Description, params string[] Examples)
{
    internal Command(Func<Context,Result> run,CommandHelp help) : this(run,help.Description,help.Examples) {}
}

public static partial class Parts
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

    public sealed record Encoder(string[] Options, IReadOnlyDictionary<string,string>? Delivery);
    public static readonly IReadOnlyDictionary<string, Encoder> Encoders = new Dictionary<string, Encoder>
    {
        ["superfast"] = new([], null),
        ["fast"] = new(["-aq-strength", "0.6"], new Dictionary<string,string>
        {
            ["ref"] = "2", ["subme"] = "6", ["mixed_ref"] = "1", ["trellis"] = "1", ["rc_lookahead"] = "30"
        }),
        ["veryfast"] = new(["-x264-params", "subme=3:rc-lookahead=20"], new Dictionary<string,string>
        {
            ["ref"] = "1", ["subme"] = "3", ["mixed_ref"] = "0", ["trellis"] = "0", ["rc_lookahead"] = "20",
            ["aq"] = "1:1.00"
        })
    };

    public static readonly IReadOnlyDictionary<string, IVoice> Voices = new Dictionary<string, IVoice>
    {
        ["pocket"] = new ExternalVoice("pocket_tts", Voicebank.PocketVersion, "marv", "javert"),
        ["phonon"] = new ExternalVoice("phonon", "ptts 0.9.0")
    };

    public static readonly IReadOnlyDictionary<string, Func<Context, IListener>> Listeners = new Dictionary<string, Func<Context, IListener>>
    {
        ["nano"] = ctx => new Nano(ctx,ctx.Settings.Number("listener.threads"))
    };

    public static readonly IReadOnlyDictionary<string,Func<Context,CancellationToken,IHearingJudge>> HearingJudges =
        new Dictionary<string,Func<Context,CancellationToken,IHearingJudge>>
        {
            ["codex"] = (ctx,cancel) => new CodexJudge(ctx,cancel)
        };

    public static readonly IReadOnlyDictionary<string, Func<Capacity, int>> Sizing =
        new Dictionary<string, Func<Capacity, int>>(StringComparer.Ordinal)
        {
            ["current"] = c => c.Visible / 2,
            ["quota"] = c => c.Budget / 2
        };

    public static IListener Listener(Context ctx)
    {
        string name = ctx.Settings.Text("listener.name","nano");
        return Listeners.TryGetValue(name,out var create) ? create(ctx) : throw Failure.Usage($"Unknown listener {name}");
    }

    public static readonly IReadOnlyDictionary<string,Action<CheckStep>> Checks=
        CheckCatalog.Rules.ToDictionary(rule=>rule.Name,rule=>rule.Run).AsReadOnly();

    public static readonly Dictionary<string, Command> Commands = new(StringComparer.Ordinal)
    {
        ["library"] = new(LibraryCommand.Run,CommandHelp.Library),
        ["storage"] = new(StorageCommand.Run,CommandHelp.Storage),
        ["cleanup"] = new(Cleanup.Run,CommandHelp.Cleanup),
        ["batch"] = new(BatchCommand.Run,CommandHelp.Batch),
        ["build"] = new(Build.Run,CommandHelp.Build),
        ["check"] = new(Check.Run,CommandHelp.Check),
        ["convert"] = new(ConvertFilm.Run,CommandHelp.Convert),
        ["direct"] = new(Direct.Run,CommandHelp.Direct),
        ["doctor"] = new(Doctor.Run,CommandHelp.Doctor),
        ["fork"] = new(Fork.Run,CommandHelp.Fork),
        ["prepare"] = new(Prepare.Run,CommandHelp.Prepare),
        ["numbers"] = new(NumbersCommand.Run,CommandHelp.Numbers),
        ["new"] = new(New.Run,CommandHelp.New),
        ["status"] = new(Status.Run,CommandHelp.Status),
        ["explain"] = new(Explain.Run,CommandHelp.Explain),
        ["stop"] = new(Stop.Run,CommandHelp.Stop),
        ["verify"] = new(Verify.Run,CommandHelp.Verify),
        ["gate"] = new(Gate.Run,CommandHelp.Gate),
        ["evidence"] = new(Evidence.Run,CommandHelp.Evidence),
        ["release"] = new(Release.Run,CommandHelp.Release),
        ["ratchet"] = new(RatchetCommand.Run,CommandHelp.Ratchet),
        ["review"] = new(ReviewCommand.Run,CommandHelp.Review),
        ["look"] = new(LookCommand.Run,CommandHelp.Look),
        ["listen"] = new(Listen.Run,CommandHelp.Listen),
        ["save"] = new(Save.Run,CommandHelp.Save),
        ["reference"] = new(Reference.Run,CommandHelp.Reference),
        ["geometry"] = new(Geometry.Run,CommandHelp.Geometry),
        ["prompt"] = new(Prompt.Run,CommandHelp.Prompt),
        ["metrics"] = new(Metrics.Run,CommandHelp.Metrics),
        ["lint"] = new(Lint.Run,CommandHelp.Lint),
        ["workshop"] = new(Workshop.Run,CommandHelp.Workshop),
        ["index"] = new(IndexCommand.Run,CommandHelp.Index),
        ["inspect"] = new(Inspect.Run,CommandHelp.Inspect),
        ["help"] = new(Help.Run,CommandHelp.Help)
    };

    public static Dictionary<string, string[]> Strategies() => new()
    {
        ["video_platform"] = VideoPlatforms.Keys.ToArray(),
        ["chat_runner"] = ChatRunners.Keys.ToArray(),
        ["voices"] = Voices.Keys.ToArray(),
        ["listener"] = Listeners.Keys.ToArray(),
        ["hearing_judge"] = HearingJudges.Keys.ToArray(),
        ["viewer"] = Viewers.Keys.ToArray(),
        ["sessions"] = SessionReaders.Keys.ToArray(),
        ["drawing"] = Drawing.Keys.ToArray(),
        ["encoder"] = Encoders.Keys.ToArray(),
        ["workers"] = Sizing.Keys.ToArray(),
        ["checks"] = Checks.Keys.ToArray(),
        ["commands"] = Commands.Keys.Order().ToArray()
    };
}
