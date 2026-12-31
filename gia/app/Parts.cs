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

    public static readonly IReadOnlyDictionary<string,Func<Context,CancellationToken,IHearingJudge>> HearingJudges =
        new Dictionary<string,Func<Context,CancellationToken,IHearingJudge>>
        {
            ["codex"] = (ctx,cancel) => new CodexJudge(ctx,cancel)
        };

    public static readonly IReadOnlyDictionary<string,Viewer> Viewers=new Dictionary<string,Viewer>
    {
        ["claude"]=new("Claude",ViewingServices.Claude),
        ["codex"]=new("GPT",ViewingServices.Codex)
    };

    public static readonly IReadOnlyDictionary<string,ISessionReader> SessionReaders = new Dictionary<string,ISessionReader>
    {
        ["goose"] = new GooseSessions(),
        ["codex"] = new CodexSessions(),
        ["claude"] = new ClaudeSessions()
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

    public static readonly IReadOnlyDictionary<string,Action<CheckStep>> Checks=new Dictionary<string,Action<CheckStep>>
    {
        ["direction-ready"]=s=>s.Ready(),
        ["review-direction-verify"]=s=>s.Direction(),
        ["review-direction-candidate"]=s=>s.Rendered(),
        ["direction-candidate"]=s=>s.Rendered(),
        ["review-production-gates"]=s=>s.Gates(),
        ["review-production-models"]=s=>s.Models(),
        ["video-normal"]=s=>s.Video(),
        ["video-deep"]=s=>s.Video(),
        ["engine-check"]=s=>s.Engine(),
        ["review-delivery-encode"]=s=>s.Delivery(),
        ["review-production-screen"]=s=>s.Screen(),
        ["candidate-sidecar"]=s=>s.Sidecar()
    };

    public static readonly IReadOnlyDictionary<string, IBatchChat> ChatRunners = new Dictionary<string, IBatchChat>
    {
        ["goose"] = new GooseChat()
    };

    public static readonly IReadOnlyDictionary<string, IVideoPlatform> VideoPlatforms = new Dictionary<string, IVideoPlatform>
    {
        ["youtube"] = new YouTubePlatform(),
        ["instagram"] = new InstagramPlatform(),
        ["tiktok"] = new TikTokPlatform()
    };

    public static readonly Dictionary<string, Command> Commands = new(StringComparer.Ordinal)
    {
        ["library"] = new(LibraryCommand.Run,"Find approved assets and recorded versions","gia library","gia library 66 --json"),
        ["storage"] = new(StorageCommand.Run,"Measure films and estimate ten-film capacity","gia storage","gia storage 57-66 --json"),
        ["cleanup"] = new(Cleanup.Run,"Review verified delivery leftovers","gia cleanup --preview","gia cleanup restore N ID"),
        ["batch"] = new(BatchCommand.Run,"Make batches and learn","gia batch status","gia batch ask --traits","gia batch film 37","gia batch prepare PARTS","gia batch run BATCH"),
        ["build"] = new(Build.Run, "Build and wait", "gia build 56 voices", "gia build 56 approve", "gia build 56 prep", "gia build 56 workprint", "gia build 56 look"),
        ["check"] = new(Check.Run, "Test the scene", "gia check 56", "gia check 56 --deep", "gia check 56 --replay"),
        ["convert"] = new(ConvertFilm.Run, "Import a film", "gia convert 56", "gia convert 56 --records"),
        ["direct"] = new(Direct.Run, "Stage a scene", "gia direct actions", "gia direct 56 compile", "gia direct 56 shot shoe", "gia direct 56 geometry 665", "gia direct 56 rehearse 0,39,ride", "gia direct 56 preview ride"),
        ["doctor"] = new(Doctor.Run, "Test this machine", "gia doctor --json"),
        ["fork"] = new(Fork.Run, "Claim a film", "gia fork 26 --dry-run", "gia fork 26 --from 24"),
        ["prepare"] = new(Prepare.Run, "Commit and prepare", "gia prepare 56", "gia prepare 56 --candidate --until movie"),
        ["numbers"] = new(NumbersCommand.Run, "Review video numbers", "gia numbers history", "gia numbers report", "gia numbers report --date 2026-12-28", "gia numbers path", "gia numbers reindex"),
        ["new"] = new(New.Run, "Same as fork", "gia new 26"),
        ["status"] = new(Status.Run, "Show progress", "gia status 56", "gia status 56 --resume", "gia status --brief --json", "gia status 56 --brief --watch 120"),
        ["explain"] = new(Explain.Run, "Diagnose a failure", "gia explain", "gia explain engine-stale --episode 56", "gia explain -"),
        ["stop"] = new(Stop.Run, "Stop a job", "gia stop 56"),
        ["verify"] = new(Verify.Run, "Run the checks", "gia verify 56", "gia verify 56 --changed --dry-run", "gia verify 56 --only standard,episode", "gia verify 56 --full", "gia verify 56 --detach"),
        ["gate"] = new(Gate.Run, "Check readiness", "gia gate 56 --sha SHA"),
        ["evidence"] = new(Evidence.Run, "Inspect evidence", "gia evidence 56 --report", "gia evidence 56 --snapshot first", "gia evidence 56 --packet", "gia evidence 56 --history"),
        ["release"] = new(Release.Run, "Deliver a cut", "gia release 56 --preflight", "gia release 56 --status", "gia release 56 --sha SHA"),
        ["ratchet"] = new(RatchetCommand.Run, "Compare quality", "gia ratchet 56"),
        ["review"] = new(ReviewCommand.Run, "Examine a cut", "gia review 56 --overview", "gia review 56 --frame 40", "gia review 56 --speech"),
        ["look"] = new(LookCommand.Run, "Ask a fresh viewer", "gia look 56", "gia look 56 --tell", "gia look 56 --repair", "gia look 56 --fine 1 \"The hand clears the door before it shuts.\""),
        ["listen"] = new(Listen.Run, "Ask about sound", "gia listen line.wav --local", "gia listen masters/part56.mp4@1:3 --ask \"Where is the pause?\""),
        ["save"] = new(Save.Run, "Retry a milestone", "gia save 19 prep"),
        ["reference"] = new(Reference.Run, "Find past examples", "gia reference find poster", "gia reference frames 26 90,910"),
        ["geometry"] = new(Geometry.Run, "Inspect the cast", "gia geometry --cast M", "gia geometry --cast D --path legacy --portrait --glb"),
        ["prompt"] = new(Prompt.Run, "Start a film chat", "gia prompt write", "gia prompt plan 26", "gia prompt save 26 draft.md --title \"Late Bus\"", "gia prompt check 26", "gia prompt produce 26", "gia prompt iterate 26 --notes @feedback.txt", "gia prompt release 26 --sha SHA", "gia prompt audit"),
        ["metrics"] = new(Metrics.Run, "Measure work", "gia metrics --episodes 42-46", "gia metrics --discover 26", "gia metrics --audit 42-46", "gia metrics --audit 42-46 --against 37-41 --draft"),
        ["lint"] = new(Lint.Run, "Check the project", "gia lint", "gia lint 26 --strict", "gia lint --json"),
        ["workshop"] = new(Workshop.Run,"Rehearse and map","gia workshop map --check","gia workshop map 56","gia workshop cycle 56"),
        ["index"] = new(IndexCommand.Run,"Search history","gia index refill","gia index find fern","gia index film 56","gia index frames 56 0,55"),
        ["inspect"] = new(Inspect.Run, "Read source or maps", "gia inspect app/Ensemble/Hands.cs --symbol Hands.Touching", "gia inspect house/drawing.lua --outline", "gia inspect --map 56", "gia inspect house/drawing.lua --summary", "gia inspect house/drawing.lua --imports", "gia inspect app/Model/Mesh.cs --callers Mesh.At", "gia inspect house/drawing.lua --changed --base saved/drawing.lua", "gia inspect house/drawing.lua --budget 400 --page 2 --if-sha 0123456789ab"),
        ["help"] = new(Help.Run, "Search and list", "gia help doctor", "gia help helpers", "gia help hands", "gia help hands.Touching", "gia help carry a tray", "gia help holds")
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
