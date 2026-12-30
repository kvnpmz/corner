using System.Text.Json.Nodes;

namespace Gia;

/// Count what a film describes in cues and what it implements in its own source.
public sealed partial class AuditCode(Context ctx)
{
    public static readonly string[] Purposes =
    [
        "scenery and props", "costume and cast", "light and shaders", "movement", "acting",
        "handling", "camera", "sound", "stage setup", "checks"
    ];

    public static readonly (string Label,string Names)[] Hooks =
    [
        ("Movement and pose","base pose"), ("Contact and things in hands","details crossings floor"),
        ("Costume and cast","fit cast paint dress"), ("Camera","camera"),
        ("Stage, light and drawing","stage prepare draw palette inputs"), ("Sound","design levels reflection process repair"),
        ("Own checks","check check_stems check_eyes check_mouth landmarks review")
    ];

    public sealed record Source(string File,int Size,int Copied);
    public sealed record Block(string File,string Name,int A,int Size,string Why,int Fresh);
    public sealed record Function(string Name,string File,int A,string Wraps,int Size,string Why);

    public sealed class Report
    {
        public List<Source> Files { get; } = [];
        public List<Block> Blocks { get; } = [];
        public int Physical { get; internal set; }
        public int Python { get; internal set; }
        public int Lua { get; internal set; }
        public int Shader { get; internal set; }
        public int Copied { get; internal set; }
        public int Lines => Python+Lua+Shader;
        public Dictionary<string,int> Purposes { get; } = [];
        public Dictionary<string,int> Fresh { get; } = [];
        public Dictionary<string,int> Sources { get; } = [];
        public Dictionary<string,int> Kinds { get; } = [];
        public HashSet<string> Engine { get; } = [];
    }

    public sealed record Direction(int Shots,int NamedShots,Dictionary<string,int> Views,int Actions,int Named,
        Dictionary<string,int> Types,int Tuned,int Actors,int Placed,int Idle,Dictionary<string,int> Names,int Lines,int? Takes);

    static void Add(Dictionary<string,int> counts,string key,int amount=1) =>
        counts[key] = counts.GetValueOrDefault(key)+amount;

    /// Report fixed and moving shots, named actions, stage directions, voice lines and available takes.
    public Direction Directing(string folder)
    {
        var root = File.Exists(Files.Inside(folder,"scene.lua")) ? Files.Inside(folder,"out") : folder;
        JsonObject Load(string file)
        {
            string path=Files.Inside(root,file);
            return Files.Regular(path) ? Files.Load(path).Obj() : [];
        }
        var cues = Load("cues.json");
        var shots = cues.A("shots").Select(Data.Obj).ToArray();
        var actions = cues.A("actions").Select(Data.Arr).ToArray();
        var cameras = cues.O("cameras");
        var views = new Dictionary<string,int>();
        foreach (var shot in shots)
            Add(views,cameras[shot.S("camera")] switch
            {
                JsonArray => "fixed", JsonObject => "moving", { } c when c.IsString() => "code", _ => "other"
            });
        Dictionary<string,int> types = [];
        int tuned = 0;
        foreach (var row in actions)
        {
            Add(types,row[2].Str());
            if (row.Count>4 && row[4] is JsonObject options && options.Any(k => k.Key is not ("to" or "already"))) tuned++;
        }
        var actors = cues.O("actors").Select(pair => pair.Value).OfType<JsonObject>().ToArray();
        var names = new Dictionary<string,int>();
        foreach (string key in new[]{"moments","marks","surfaces","props"})
        {
            int count = cues[key] switch { JsonObject obj => obj.Count, JsonArray a => a.Count, _ => 0 };
            if (count>0) names[key] = count;
        }
        string bank = Files.Inside(root,"checks","night","options.json");
        int? takes = Files.Regular(bank) ? Files.Load(bank).Obj().Sum(p => p.Value.Arr().Count) : null;
        return new(shots.Length,shots.Count(s=>s["at"].IsString()),views,actions.Length,
            actions.Count(a=>a.Count>3 && a[3].IsString()),types,tuned,actors.Length,
            actors.Count(a=>a.ContainsKey("sit") || a.ContainsKey("stand")),actors.Count(a=>a.ContainsKey("idle")),
            names,Load("voices.json").O("lines").Count,takes);
    }
}
