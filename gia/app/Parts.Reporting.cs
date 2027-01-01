namespace Gia;

/// Viewer and reporting choices have no role in drawing or certifying a production frame.
public static partial class Parts
{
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
}

internal sealed record CommandHelp(string Description,params string[] Examples)
{
    public static readonly CommandHelp Library=new("Find approved assets and recorded versions","gia library","gia library 66 --json");
    public static readonly CommandHelp Storage=new("Measure films and estimate ten-film capacity","gia storage","gia storage 57-66 --json");
    public static readonly CommandHelp Cleanup=new("Review verified delivery leftovers","gia cleanup --preview","gia cleanup restore N ID");
    public static readonly CommandHelp Batch=new("Make ten films and learn","gia batch prompt","gia batch ten PARTS","gia batch status","gia batch watch BATCH","gia batch report BATCH","gia batch film 37");
    public static readonly CommandHelp Build=new("Build and wait", "gia build 56 voices", "gia build 56 approve", "gia build 56 prep", "gia build 56 workprint", "gia build 56 look");
    public static readonly CommandHelp Check=new("Test the scene", "gia check 56", "gia check 56 --deep", "gia check 56 --replay");
    public static readonly CommandHelp Convert=new("Import a film", "gia convert 56", "gia convert 56 --records");
    public static readonly CommandHelp Direct=new("Stage a scene", "gia direct actions", "gia direct 56 compile", "gia direct 56 shot shoe", "gia direct 56 geometry 665", "gia direct 56 rehearse 0,39,ride", "gia direct 56 preview ride");
    public static readonly CommandHelp Doctor=new("Test this machine", "gia doctor --json");
    public static readonly CommandHelp Fork=new("Claim a film", "gia fork 26 --dry-run", "gia fork 26 --from 24");
    public static readonly CommandHelp Prepare=new("Commit and prepare", "gia prepare 56", "gia prepare 56 --candidate --until movie");
    public static readonly CommandHelp Numbers=new("Review video numbers", "gia numbers history", "gia numbers report", "gia numbers report --date 2026-12-28", "gia numbers path", "gia numbers reindex");
    public static readonly CommandHelp New=new("Same as fork", "gia new 26");
    public static readonly CommandHelp Status=new("Show progress", "gia status 56", "gia status 56 --resume", "gia status --brief --json", "gia status 56 --brief --watch 120");
    public static readonly CommandHelp Explain=new("Diagnose a failure", "gia explain", "gia explain engine-stale --episode 56", "gia explain -");
    public static readonly CommandHelp Stop=new("Stop a job", "gia stop 56");
    public static readonly CommandHelp Verify=new("Run the checks", "gia verify 56", "gia verify 56 --changed --dry-run", "gia verify 56 --only standard,episode", "gia verify 56 --full", "gia verify 56 --detach");
    public static readonly CommandHelp Gate=new("Check readiness", "gia gate 56 --sha SHA");
    public static readonly CommandHelp Evidence=new("Inspect evidence", "gia evidence 56 --report", "gia evidence 56 --snapshot first", "gia evidence 56 --packet", "gia evidence 56 --history");
    public static readonly CommandHelp Release=new("Deliver a cut", "gia release 56 --preflight", "gia release 56 --status", "gia release 56 --sha SHA");
    public static readonly CommandHelp Ratchet=new("Compare quality", "gia ratchet 56");
    public static readonly CommandHelp Review=new("Examine a cut", "gia review 56 --overview", "gia review 56 --frame 40", "gia review 56 --speech");
    public static readonly CommandHelp Look=new("Ask a fresh viewer", "gia look 56", "gia look 56 --tell", "gia look 56 --repair", "gia look 56 --fine 1 \"The hand clears the door before it shuts.\"");
    public static readonly CommandHelp Listen=new("Ask about sound", "gia listen line.wav --local", "gia listen masters/part56.mp4@1:3 --ask \"Where is the pause?\"");
    public static readonly CommandHelp Save=new("Retry a milestone", "gia save 19 prep");
    public static readonly CommandHelp Reference=new("Find past examples", "gia reference find poster", "gia reference frames 26 90,910");
    public static readonly CommandHelp Geometry=new("Inspect the cast", "gia geometry --cast M", "gia geometry --cast D --path legacy --portrait --glb");
    public static readonly CommandHelp Prompt=new("Start a film chat", "gia prompt write", "gia prompt plan 26", "gia prompt save 26 draft.md --title \"Late Bus\"", "gia prompt check 26", "gia prompt produce 26", "gia prompt iterate 26 --notes @feedback.txt", "gia prompt release 26 --sha SHA", "gia prompt audit");
    public static readonly CommandHelp Metrics=new("Measure work", "gia metrics --episodes 42-46", "gia metrics --discover 26", "gia metrics --audit 42-46", "gia metrics --audit 42-46 --against 37-41 --draft");
    public static readonly CommandHelp Lint=new("Check the project", "gia lint", "gia lint 26 --strict", "gia lint --json");
    public static readonly CommandHelp Workshop=new("Rehearse and map","gia workshop map --check","gia workshop map 56","gia workshop cycle 56");
    public static readonly CommandHelp Index=new("Search history","gia index refill","gia index find fern","gia index film 56","gia index frames 56 0,55");
    public static readonly CommandHelp Inspect=new("Read source or maps", "gia inspect app/Ensemble/Hands.cs --symbol Hands.Touching", "gia inspect house/drawing.lua --outline", "gia inspect --map 56", "gia inspect house/drawing.lua --summary", "gia inspect house/drawing.lua --imports", "gia inspect app/Model/Mesh.cs --callers Mesh.At", "gia inspect house/drawing.lua --changed --base saved/drawing.lua", "gia inspect house/drawing.lua --budget 400 --page 2 --if-sha 0123456789ab");
    public static readonly CommandHelp Help=new("Search and list", "gia help doctor", "gia help helpers", "gia help hands", "gia help hands.Touching", "gia help carry a tray", "gia help holds");
}
