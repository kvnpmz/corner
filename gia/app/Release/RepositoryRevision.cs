using System.Text.Json.Nodes;

namespace Gia;

public static partial class Repository
{
    static readonly HashSet<string> Generated =
        ["out/cues.json","out/voices.json","out/performance.json","out/shots.json","out/cameras.json","out/animation.json","out/articulation.json",
         "out/candidate.srt","out/direction.json","out/prepared.json"];

    static readonly HashSet<string> Records =
        ["out/approved.json","out/take-decisions.json","out/saved-times.json","out/contract.json","out/installation.json",
         "out/checks/night/options.json","out/briefs/draft.md","media/manifest.json"];

    static string[] Names(Context ctx,params string[] args) =>
        Git(ctx,args).Split('\0',StringSplitOptions.RemoveEmptyEntries);

    static bool Authored(string name)
    {
        if (name.StartsWith("out/",StringComparison.Ordinal) || name.StartsWith("media/",StringComparison.Ordinal))
            return Records.Contains(name) || Generated.Contains(name);
        return !name.Split('/').Contains("__pycache__") && Path.GetExtension(name) is not (".mp4" or ".pyc");
    }

    static bool FromFilm(string name,string film) =>
        name.StartsWith(film+"/",StringComparison.Ordinal) && Authored(name[(film.Length+1)..]);

    static string[] NewSources(Context ctx,string film) =>
        PrivateEdits(ctx) ? Names(ctx,"ls-files","-zo","--exclude-standard","--",film) :
        [..Names(ctx,"ls-files","-zo","--exclude-standard","--",film)
            .Concat(Generated.Concat(Records).Select(s => film+"/"+s).Where(s => File.Exists(ctx.PathTo(s)))
                .Except(Names(ctx,"ls-files","-z","--",film))).Distinct(StringComparer.Ordinal)];

    /// Commit only paths belonging to the selected film, protecting work staged for any other purpose.
    public static string Commit(Context ctx,int n,bool outputs)
    {
        string film = $"films/{n}";
        Insist(Names(ctx,"diff","--cached","--name-only","-z","HEAD","--",film).Length == 0,
            $"resolve staged changes in {film} before preparing");
        if (PrivateEdits(ctx))
        {
            Insist(Names(ctx,"ls-files","-z","--",film+"/out",film+"/media").Length==0,
                $"Keep {film}/out and {film}/media outside Git before preparing");
            if (outputs) return RecordPrivateEdit(ctx,n);
        }
        var unseen = NewSources(ctx,film);
        var paths = unseen.Union(Names(ctx,"ls-files","-zm","--",film))
            .Where(s=>!PrivateEdits(ctx) || SourceFile(s[(film.Length+1)..]))
            .Where(s => FromFilm(s,film) && Generated.Contains(s[(film.Length+1)..]) == outputs)
            .Order(StringComparer.Ordinal).ToArray();
        foreach (string name in paths)
        {
            string path = ctx.PathTo(name);
            Insist(!Path.Exists(path) || Files.Regular(path),"unexpected directory or special file "+name);
        }
        string label = outputs ? "conform" : "sources";
        if (paths.Length != 0)
        {
            var added = unseen.Intersect(paths).ToArray();
            if (added.Length > 0) Git(ctx,["add",..PrivateEdits(ctx) ? Array.Empty<string>() : new[]{"-f"},"-N","--",..added]);
            Git(ctx,["commit","--only","-qm",$"Record Part {n} {label}","--",..paths]);
        }
        return $"PASS {label} {paths.Length} changes at {Git(ctx,"rev-parse","HEAD")}";
    }

    static void Settled(IEnumerable<string> changed,int n,string? approved)
    {
        var names = changed.Distinct().Order(StringComparer.Ordinal).ToArray();
        if (names.Length == 0) return;
        static string List(string[] group) => string.Join(", ",group.Take(3)) +
            (group.Length > 3 ? $" and {group.Length-3} more" : "");
        if (approved != null)
            throw Failure.Refuse($"changed since the approval: {List(names)}. Stop and report it, the approval covers only the sources of the approved movie");
        var own = names.Where(s => s.StartsWith($"films/{n}/",StringComparison.Ordinal)).ToArray();
        var shared = names.Except(own).ToArray();
        var steps = new List<string>();
        if (shared.Length != 0)
            steps.Add($"shared files have uncommitted changes: {List(shared)}. Somebody may still be working on them. Do not commit or revert them unless they are yours, wait or tell the owner");
        if (own.Length != 0) steps.Add($"run gia prepare {n}, which commits {List(own)}");
        throw Failure.Refuse(string.Join(". ",steps));
    }

    static readonly string[] SharedScope=["app","native","shaders","scripts","house","library"];

    public static void RequireSharedBaseline(Context ctx)
    {
        var changes=Names(ctx,["diff","--name-only","--no-renames","-z","HEAD","--",..SharedScope])
            .Concat(Names(ctx,["ls-files","-zo","--exclude-standard","--",..SharedScope]))
            .Where(name=>!Inputs.Telling(name)).Distinct().Order().ToArray();
        if (changes.Length>0) throw Failure.Refuse("Release preflight would reject uncommitted shared inputs. Resolve with the maintainer before spending: "+string.Join(", ",changes));
    }

    /// Bind a release to the exact tracked inputs and the same shared software that prepared the film.
    public static string Revision(Context ctx,int n,string? approved=null)
    {
        Insist(ctx.Episode == n,"select the film before inspecting its sources");
        string head = Git(ctx,"rev-parse","--verify","HEAD"), source = approved ?? head;
        if (approved != null)
            Insist(ObjectId(approved) && Run(ctx,["merge-base","--is-ancestor",approved,head]).Code == 0,
                "the approved commit is not an ancestor of this checkout");
        string film = $"films/{n}";
        string[] scope = [..SharedScope,film];
        bool Count(string name) => !Inputs.Telling(name) && name != film+"/card.md" && name != film+"/notes.md" &&
            (!name.StartsWith(film+"/",StringComparison.Ordinal) || FromFilm(name,film));
        var tracked = Names(ctx,["ls-tree","-rz","--name-only",source,"--",..scope]).ToHashSet();
        string[] required = ["script.md","out/contract.json","out/installation.json","out/candidate.srt",
            "out/direction.json","out/prepared.json"];
        if (PrivateEdits(ctx))
        {
            CheckPrivateEdit(ctx,n,source,approved);
            required=["script.md"];
        }
        Settled(Names(ctx,["diff","--name-only","--no-renames","-z",source,"--",..scope]).Where(Count)
            .Concat(Names(ctx,["ls-files","-zo","--exclude-standard","--",..scope]).Where(Count))
            .Concat(Names(ctx,"diff","--cached","--name-only","-z","--",film))
            .Concat(required.Select(s => film+"/"+s).Where(s => !tracked.Contains(s))),n,approved);
        var receipt = Ratchet.Read(Files.Inside(ctx.Out,"direction.json"));
        var sources = Inputs.Sources(ctx);
        var inputs = receipt.O("inputs");
        var recovery = receipt.O("recovery");
        var differences = sources.Keys.Except(inputs.Keys()).Union(inputs.Keys().Except(sources.Keys)).ToList();
        var tooling = new JsonObject();
        foreach (var (key,path) in sources)
        {
            string name = Path.GetRelativePath(ctx.Root,path);
            if (!inputs.ContainsKey(key)) continue;
            var meta = recovery.O(key);
            string hash = inputs.S(key);
            if (Inputs.Tool(key)) tooling[key] = hash;
            if (meta.S("storage") == "git" && !tracked.Contains(name)) differences.Add(name);
            if (meta.S("sha256") != hash || !Files.Regular(path) || Files.Sha(path) != hash) differences.Add(name);
        }
        if (!JsonNode.DeepEquals(tooling,receipt["tooling"])) differences.Add("shared tooling");
        if (differences.Count > 0 && approved == null)
            throw Failure.Refuse($"{string.Join(", ",differences.Distinct().Take(3))} changed since the last preparation, run gia prepare {n}");
        Settled(differences,n,approved);
        return source;
    }

    public static void Committed(Context ctx,int n) => Revision(ctx,n);
}
