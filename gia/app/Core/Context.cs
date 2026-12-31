namespace Gia;

public sealed class Context
{
    public string Root { get; }
    public string Home { get; }
    public string Command { get; }
    public bool Json { get; }
    public bool Quiet { get; }
    public bool HelpRequested { get; }
    public int? Episode { get; set; }
    internal string? ReleaseStep { get; set; }
    public Settings Settings { get; }
    public string[] Arguments { get; }
    public string PathTo(params string[] parts) => Files.Inside(Root, parts);
    public string Film => PathTo("films", (Episode ?? throw Failure.Usage("A film number is required")).ToString());
    public string Out => Files.Inside(Film, "out");
    public string House => Path.Combine(Home, "house");

    public Context(string home, string[] args)
    {
        Home = Path.GetFullPath(home);
        string? project = null;
        var local = new List<string>();
        for (var i = 0; i < args.Length; i++)
        {
            var arg = args[i];
            if (arg == "--") { local.AddRange(args[i..]); break; }
            if (arg == "--json") Json = true;
            else if (arg == "--quiet") Quiet = true;
            else if (arg == "--project") project = ++i < args.Length ? args[i] : throw Failure.Usage("--project needs a directory");
            else if (arg.StartsWith("--project=")) project = arg[10..];
            else
            {
                if (local.Count != 0 && arg is "--help" or "-h") HelpRequested = true;
                local.Add(arg);
                if (Values.Contains(arg) && i + 1 < args.Length) local.Add(args[++i]);
            }
        }
        Root = project == null ? Home : Files.Inside(Home, Path.GetFullPath(project));
        if (Root!=Home && Path.GetRelativePath(Home,Root).Split('/')[0] is "masters" or "films" or "library" or "private")
            throw Failure.Refuse("Choose a separate project outside protected film, library and archive folders.");
        if (!Directory.Exists(Root)) throw Failure.Usage($"No project at {Root}");
        Command = local.FirstOrDefault() switch { null => "cli", "-h" or "--help" => "help", var name => name };
        Arguments = local.Skip(1).ToArray();
        var config = PathTo("gia.toml");
        Settings = new(File.Exists(config) ? config : Path.Combine(Home, "gia.toml"));
    }

    static readonly HashSet<string> Values = new(StringComparer.Ordinal)
    {
        "--cast", "--path", "--notes", "--decision", "--sha", "--episodes", "--discover", "--audit", "--scratch", "--from", "--until",
        "--wait", "--watch", "--only", "--episode", "--symbol", "--callers", "--budget", "--page", "--if-sha", "--base",
        "--movie", "--compare", "--shot", "--frames", "--crop", "--board", "--frame", "--checks",
        "--request", "--style", "--lock-fd", "--release-run",
        "--events", "--snapshot", "--archive-iteration", "--ask", "--choices", "--effort", "--against", "--title",
        "--replace", "--lens", "--on", "--at", "--bone", "--line", "--fine", "--by", "--try",
        "--lanes", "--minutes", "--measure", "--as-of", "--into", "--because", "--yes", "--no",
        "--yes-is", "--no-is", "--if-yes", "--if-no", "--try-yes", "--try-no", "--platform", "--date", "--with"
    };

    public Arguments Parse(string flags = "", string values = "") => new(Arguments, flags, values);
    /// Ask for a film that has been claimed and has no local release.
    public int Production(string? value)
    {
        int n=Select(value);
        var (word,why,hint)=Contracts.State(this,n);
        if (word is not ("production" or "releasing"))
            throw Failure.Refuse(why,word=="planned" ? $"gia fork {n}" : hint);
        return n;
    }

    public int Select(string? value)
    {
        if (!int.TryParse(value, out var n) || n < 1) throw Failure.Usage("Give a positive film number");
        Episode = n;
        return n;
    }
}

public sealed class Arguments
{
    readonly Dictionary<string, List<string>> options = new();
    public List<string> Words { get; } = [];
    public int Count => Words.Count;
    public string this[int index] => index < Words.Count ? Words[index] : throw Failure.Usage("Missing argument");
    public string? Get(string key) => options.GetValueOrDefault(key)?.LastOrDefault();
    public string[] All(string key) => options.TryGetValue(key, out var values) ? values.ToArray() : [];
    public bool Has(string key) => options.ContainsKey(key);
    public int Integer(string key, int fallback) => Get(key) is string s
        ? int.TryParse(s, out var n) ? n : throw Failure.Usage($"--{key} needs an integer") : fallback;
    public void Require(int min, int? max = null)
    {
        if (Count < min) throw Failure.Usage("Missing argument");
        if (Count > (max ?? min)) throw Failure.Usage($"Unexpected argument: {Words[max ?? min]}");
    }

    public Arguments(string[] args, string flags, string values)
    {
        var switches = flags.Split(' ', StringSplitOptions.RemoveEmptyEntries).ToHashSet();
        var taking = values.Split(' ', StringSplitOptions.RemoveEmptyEntries).ToHashSet();
        for (var i = 0; i < args.Length; i++)
        {
            var arg = args[i];
            if (arg == "--") { Words.AddRange(args.Skip(i + 1)); break; }
            if (!arg.StartsWith("--")) { Words.Add(arg); continue; }
            var pair = arg[2..].Split('=', 2);
            var key = pair[0];
            string value;
            if (taking.Contains(key)) value = pair.Length == 2 ? pair[1] :
                ++i < args.Length ? args[i] : throw Failure.Usage($"--{key} needs a value");
            else if (switches.Contains(key) && pair.Length == 1) value = "true";
            else throw Failure.Usage($"Unrecognized argument: {arg}");
            if (!options.TryGetValue(key, out var list)) options[key] = list = [];
            list.Add(value);
        }
    }
}
