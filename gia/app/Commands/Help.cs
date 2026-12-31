namespace Gia;

public static class Help
{
    public sealed record Listing(string name,string help);
    public sealed record Sample(string cmd,string does);
    const string Wait=" [--wait SECONDS] [--detach] [--dry-run]";

    static string Usage(string name) => "usage: gia "+name+" "+(name switch
    {
        "help"=>"[COMMAND | WORDS ...] [--no-films]",
        "batch" or "index" or "workshop"=>"COMMAND [OPTIONS]",
        "build"=>"N STEP [--until STEP]"+Wait,
        "convert"=>"N [--records]",
        "check"=>"N [--deep] [--replay]"+Wait,
        "direct"=>"actions | N ACTION [SELECTOR] [--timing] [--motion] [--contacts] [--draft] [--wide] [--captions] [--crop RECT] [--lens NAME] [--on NAME] [--at POINT] [--bone NAME] [--try CHANGE]"+Wait,
        "doctor"=>"",
        "evidence"=>"N [--report | --packet | --history | --snapshot LABEL | --archive-iteration LABEL] [--check-audio] [--check-archive] [--check-delivery] [--movie FILE] [--board FILE] [--checks FILE] [--compare FILE] [--dry-run]",
        "explain"=>"changes --episode N | KEY | TEXT | - [--episode N]",
        "fork"=>"N [--from N] [--dry-run]",
        "gate"=>"N --sha SHA",
        "geometry"=>"[--cast NAME] [--path PATH] [--portrait] [--glb]",
        "inspect"=>"FILE [--outline | --summary | --imports | --symbol NAME | --callers NAME | --changed [--base FILE]] | --map [N] [--budget TOKENS] [--page PAGE] [--if-sha PREFIX]",
        "lint"=>"[N] [--strict]",
        "listen"=>"CLIP --local | CLIP ... --ask QUESTION [--choices WORDS] [--fresh] [--ours] [--effort EFFORT] [--wait SECONDS]",
        "look"=>"N [--movie FILE | --fine NUMBER \"REASON\" | --tell | --repair] [--by VIEWER]",
        "metrics"=>"[--episodes RANGE] [--discover N] [--write] [--audit A-B] [--against A-B] [--draft]",
        "numbers"=>"[daily | pull [--platform youtube|instagram|tiktok] | report [--date YYYY-MM-DD] | history | path [--date YYYY-MM-DD] | reindex]",
        "new"=>"N [--dry-run]",
        "prepare"=>"N [--candidate] [--until STEP]"+Wait,
        "prompt"=>"write | plan | save | check | produce | iterate | keep | release | audit [N | A-B] [FILE] [--decision TEXT] [--title TITLE] [--replace SHA] [--dry-run] [--notes WORDS] [--sha SHA]",
        "ratchet"=>"N [--against N] [--record] [--dry-run]",
        "reference"=>"find WORDS | frames N FRAMES | render | accept --style N",
        "release"=>"N [--sha SHA] [--status | --preflight | --withdraw] [--from STEP] [--until STEP] [--scratch DIR] [--dry-run] [--detach]",
        "review"=>"N [--overview | --shot ID | --frames LIST | --frame F | --motion | --changes | --contacts | --jitter | --speech | --line ID | --listen | --sheet] [--wide] [--ask QUESTION] [--events LIST] [--crop RECT] [--page N] [--movie FILE] [--board FILE] [--checks DIR] [--compare FILE] [--dry-run]",
        "library"=>"[N]",
        "storage"=>"[PARTS]",
        "cleanup"=>"[--preview] [N] | stage N ID | restore N ID | delete N ID --sha FULL_SHA256",
        "save"=>"N STEP",
        "status"=>"[N] [--watch SECONDS] [--brief] [--resume]",
        "verify"=>"N [--changed | --full] [--only GROUPS]"+Wait,
        _=>"N"
    })+" [--project ROOT] [--json] [--quiet]";

    public static Result Describe(string name,string? action=null)
    {
        if (!Parts.Commands.TryGetValue(name,out var command)) throw Failure.Usage($"Unknown command {name}");
        string usage=Usage(name);
        var result=new Result().Note($"{name}: {command.Description}").Note(usage);
        int width=Math.Min(48,command.Examples.Select(cmd=>cmd.Length).DefaultIfEmpty().Max());
        var examples=command.Examples.Select(cmd=>new Sample(cmd,Example(cmd,command.Description))).ToArray();
        foreach(var example in examples) result.Note("  "+example.cmd.PadRight(width)+"  "+example.does);
        result.Data["command"]=name;
        result.Data["help"]=command.Description;
        result.Data["usage"]=usage;
        result.Data["examples"]=examples;
        CommandGuide.Add(name,result,action);
        return result;
    }

    static string Example(string cmd,string fallback)
    {
        string[] words=cmd.Split(' ');
        if (CommandGuide.Example(words) is string detail) return detail;
        if (words.Contains("--local")) return "Get the words and their times on this computer";
        if (words.Contains("--records")) return "Restore saved choices and timing for an existing translation";
        if (words.Contains("--draft") && words.Contains("--audit")) return "Compare the two batches and start an audit report";
        if (words.Contains("--audit")) return "Measure a batch from its records";
        if (words.Contains("--episodes")) return "Read the costs of the registered sessions";
        if (words.Contains("--discover")) return "Find the sessions for a film";
        if (words.Contains("--dry-run")) return "Inspect the plan without starting it";
        if (words.Contains("--detach")) return "Start the job and return immediately";
        if (words.Contains("--resume")) return "Recover the next step";
        if (words.Contains("--map")) return "List shared and selected film sources";
        if (words.Contains("--outline")) return "List declarations with line numbers";
        if (words.Contains("--symbol")) return "Show the named source";
        if (words.Contains("--deep")) return "Run the extended checks";
        if (words.Contains("--replay")) return "Reproduce a failed case";
        if (words.Contains("--tell")) return "Show what the viewer found";
        if (words.Contains("--repair")) return "Print instructions for repairing the reported problems";
        if (words.Contains("--from")) return "Choose the source explicitly";
        if (words.Contains("--speech")) return "Check dialogue against the script";
        if (words.Contains("--frame")) return "Inspect one frame";
        if (words.Contains("--json")) return "Read one machine-readable answer";
        return words.Last() switch
        {
            "voices"=>"Make or reuse voice takes",
            "approve"=>"Lock selected takes",
            "prep"=>"Prepare the scene and its soundtrack",
            "workprint"=>"Make the early cut",
            "look"=>"Make a review movie",
            "actions"=>"List scene cues and their choices",
            "compile"=>"Resolve cues and timings",
            "helpers"=>"Read current staging calls",
            "holds"=>"Adapt hand cues for a prop",
            _=>fallback
        };
    }

    public static Result Topic(Context ctx,string topic,bool includeFilms=true)
    {
        if(Parts.Commands.ContainsKey(topic)) return Describe(topic);
        if (topic.Split(' ',StringSplitOptions.RemoveEmptyEntries) is [var name,var action] &&
            Parts.Commands.ContainsKey(name) && CommandGuide.Group(name)) return Describe(name,action);
        var lines=Catalog.LookUp(ctx,topic,includeFilms);
        if(lines.Length==0)
        {
            string what=includeFilms ? "command, guide, shared function or earlier film" : "command, working guide or shared function";
            throw Failure.Usage($"No {what} matches '{topic}'. Run gia help");
        }
        var result=new Result { MaxLines=lines.Length+2 };
        result.Summary.AddRange(lines);
        result.Data["topic"]=topic;
        result.Data["found"]=lines;
        return result;
    }

    /// List commands or search the guides, shared functions and earlier film sources.
    public static Result Run(Context ctx)
    {
        var args=ctx.Parse("no-films");
        string topic=string.Join(' ',args.Words);
        if(topic.Length>0) return Topic(ctx,topic,!args.Has("no-films"));
        var commands=Parts.Commands.OrderBy(c=>c.Key,StringComparer.Ordinal).Select(c=>new Listing(c.Key,c.Value.Description)).ToArray();
        string version=typeof(Help).Assembly.GetName().Version?.ToString(3)??"1.0";
        var result=new Result().Note($"gia {version}, {commands.Length} commands • gia help COMMAND for examples, gia help WORDS to search");
        if(!ctx.Json)
        {
            int cols=(commands.Length+12)/13;
            string[] lines=commands.Select(c=>$"{c.name,-10} {c.help}").ToArray();
            foreach(var row in lines.Chunk(cols)) result.Note(string.Join("  |  ",row));
        }
        result.Data["version"]=version;
        result.Data["commands"]=commands;
        result.Data["output_contract"]="Last line RESULT <ok|fail|refused|error|running> cmd=<name> ep=<N> secs=<t> [log=<path>] [key=value...]";
        result.Data["exit_codes"]=new Dictionary<int,string> { [0]="ok",[1]="check or build failed",[2]="usage",
            [3]="refused by guard",[4]="environment",[5]="running" };
        return result;
    }
}
