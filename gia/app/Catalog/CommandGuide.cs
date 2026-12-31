namespace Gia;

/// Show how to use a command group without opening a project or starting a job.
public static class CommandGuide
{
    sealed record Entry(string Syntax,string Description,string? Note=null)
    {
        public string Verb => Syntax.Split(' ',2)[0];
    }

    static readonly Entry[] Batch =
    [
        new("status [BATCH]","Show how fresh the numbers are and where work stopped"),
        new("learn","Match the films to posts and write both pages of advice"),
        new("film N","Read the story, observations and results for one film"),
        new("stories","Read one line about each story so far"),
        new("posts [--all]","Review uncertain matches or list them all"),
        new("confirm N SITE POST [--other-edit] [--because TEXT]","Record the owner’s choice of post",
            "SITE is youtube, tiktok or instagram. POST is an ID or address. For a different edit, only views count."),
        new("reject N SITE POST","Record the owner’s decision to exclude a post"),
        new("link N SITE POST --because TEXT [--other-edit]","Record an agent’s match with a reason",
            "An agent cannot overrule the owner. Use confirm or reject only for the owner’s decisions."),
        new("ask [YES [NO]] [--traits] [--measure NAME]","Compare groups or list useful traits",
            "Try gia batch ask \"goon_first <= 5\". The measures are stay, finish, reach, share, save, follow and watch."),
        new("question KEY --ask TEXT --yes RULE --no RULE --yes-is TEXT --no-is TEXT --if-yes TEXT --if-no TEXT --try-yes TEXT --try-no TEXT [--measure NAME]",
            "Keep a new question to judge on every run"),
        new("replay --as-of TIME --into FOLDER","Rebuild the advice using only evidence known then",
            "Use a date and time like 2026-12-27T18:00, and a new folder inside this project, outside the learning files."),
        new("refresh [--wait MINUTES] [--collect]","Check the age of the numbers or wait for a new reading",
            "Only the owner uses --collect on the signed-in desktop. It needs Firefox, geckodriver and the signed-in profile."),
        new("describe [N ...] [--missing]","Ask separate chats to describe finished films",
            "Give film numbers or --missing. This starts outside chats and shares review material."),
        new("prepare PARTS [--lanes P/V/E]","Prepare a brief and an empty plan for the owner’s numbers",
            "Give a range or a list of numbers. Use --lanes only for a requested split of proven, variation and experiment."),
        new("ten PARTS [--request TEXT] [--dry-run]","Plan ten films and start a bounded run to review",
            "Use --dry-run for read-only checks without reservations or chats."),
        new("history latest|BATCH|N","Read release, story and studio changes"),
        new("open latest|BATCH|N","Find the local index and separate review and release playlists"),
        new("reference","Verify the released cast, voice takes and look"),
        new("story N script|workprint|review","Check current story evidence and listen locally"),
        new("check BATCH","Check the plan and write a separate page for each film"),
        new("recover BATCH ATTEMPT --sha SHA256 [--line FIRST-LAST]","Check the latest producer file locally without starting production",
            "For a legacy transcript only, select exact inclusive lines. Include their original line endings in the digest."),
        new("run BATCH","Start or resume the film chats in the background",
            "This starts outside chats. The brief and plan stay fixed after work starts."),
        new("watch BATCH [--minutes MINUTES]","Wait for a change, normally for up to nine minutes"),
        new("stop BATCH [--now]","Pause new starts, or end the working chats with --now"),
        new("drop BATCH","Give up a stopped batch and list its free numbers"),
        new("report BATCH","Show the review movies, hashes, decisions and problems"),
        new("produce N [write|plan|build|all] [PAGE]","Make one film in separate chats",
            "Leave off the step to run all three. A direction page, when given, comes from a checked plan."),
        new("revise N NOTES [--fresh]","Start a review session with the owner’s notes",
            "For a finished ten-film batch, --fresh takes JSON keyed by part with sha256, notes and recurring. It starts a new film window under the current guides, within the original batch budget.")
    ];

    static readonly Entry[] Workshop =
    [
        new("map [N | --check]","Write or check the shared map, or display a copy including one film",
            "Without a number or flag this writes REPO_MAP.txt. --check never replaces the map."),
        new("cycle N [--with FOLDER] [--current-sound]","Build both cuts in a temporary project and check reuse",
            "Use a GIA film with chosen takes. --with tries alternate files. --current-sound uses today's trim on Parts 18 to 25.")
    ];

    static readonly Entry[] Index =
    [
        new("status","Count the films, shots and spoken lines in the index"),
        new("refill","Rebuild the film search index and the private tables from saved files",
            "Checks the released masters and the saved video numbers. It works offline."),
        new("find WORDS ... [--episode N] [--local]","Find words in dialogue, shot descriptions, cards and scripts"),
        new("film N [--local]","Read the film card and locate the original files",
            "Use --json for the script, shots and timed lines. Use --local for a GIA release with the same number."),
        new("frames N FRAMES [--local]","See verified frames from a released film",
            "Give up to sixteen frame numbers, starting at zero and separated by commas.")
    ];

    static readonly Entry[] Numbers =
    [
        new("daily","Fill missing channels for today on the signed-in desktop",
            "Running gia numbers alone does the same. Headless Firefox collects in the background."),
        new("pull [--platform youtube|instagram|tiktok]","Collect all channels again, or retry one on the desktop",
            "This uses a temporary copy of your signed-in Firefox profile. Only the owner should run it."),
        new("report [--date YYYY-MM-DD]","Read the latest or a dated review offline"),
        new("history","List attempts and coverage offline"),
        new("path [--date YYYY-MM-DD]","Print the latest or a dated folder offline"),
        new("reindex","Rebuild the local database from saved files offline")
    ];

    static Entry[]? Entries(string name) => name switch
    {
        "batch" => Batch,
        "index" => Index,
        "workshop" => Workshop,
        "numbers" => Numbers,
        _ => null
    };

    public static string? Example(string[] words) => words is ["gia",var group,var action,..]
        ? Entries(group)?.FirstOrDefault(e=>e.Verb==action)?.Description : null;

    public static bool Group(string name) => Entries(name) != null;

    public static void Add(string name,Result result,string? action)
    {
        if (Entries(name) is not { } options) return;
        if (action!=null)
        {
            var what=options.FirstOrDefault(e=>e.Verb==action)
                ?? throw Failure.Usage($"Unknown {name} command {action}. Run gia help {name}");
            string usage=$"usage: gia {name} {what.Syntax} [--project ROOT] [--json] [--quiet]";
            result.Summary.Clear();
            result.Note(what.Description).Note(usage);
            if (what.Note!=null) result.Note(what.Note);
            var examples=Parts.Commands[name].Examples.Where(line=>line.Split(' ').ElementAtOrDefault(2)==action)
                .Select(line=>new Help.Sample(line,what.Description)).ToArray();
            foreach (var example in examples) result.Note("  "+example.cmd);
            result.Data["subcommand"]=action;
            result.Data["usage"]=usage;
            result.Data["help"]=what.Description;
            result.Data["examples"]=examples;
            if (what.Note!=null) result.Data["note"]=what.Note;
            return;
        }
        var list=options.Select(e=>new Help.Listing(e.Verb,e.Description)).ToArray();
        result.Note($"Use gia help {name} COMMAND for its arguments.");
        foreach (var option in list) result.Note($"  {option.name,-11} {option.help}");
        result.Data["subcommands"]=list;
        result.MaxLines=result.Summary.Count+1;
    }
}
