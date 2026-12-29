using System.Text.Json;
using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Jobs
{
    public static readonly string[] Kinds=["build","check","verify","direct","prepare"];
    public static string PathFor(Context ctx,int n) => Files.Inside(Locks.Folder(ctx),$"part{n}.job.json");
    public static string Cli(Context ctx,int n,params string[] path) => ctx.PathTo("films",n.ToString(),"out","checks","cli",Path.Combine(path));
    public static string Record(Context ctx,int n) => Cli(ctx,n,"job.json");
    public static string Events(Context ctx,int n) => Cli(ctx,n,"events.jsonl");

    public static JsonObject? Read(string path)
    {
        try { return Files.Singular(path) ? Files.Load(path) as JsonObject : null; }
        catch (Exception e) when (e is IOException or UnauthorizedAccessException or Failure or JsonException) { return null; }
    }

    public static string Join(IEnumerable<string> words) => string.Join(" ",words.Select(s=>
        s.Length>0 && s.All(c=>char.IsAsciiLetterOrDigit(c) || "_@%+=:,./-".Contains(c)) ? s :
        "'"+s.Replace("'","'\"'\"'")+"'"));

    public static string[] ArgumentsFor(string kind,string mode,IReadOnlyList<string>? command=null)
    {
        if (!Kinds.Contains(kind)) throw Failure.Usage("Unknown job type "+kind);
        if (command is {Count:>=2} && command[0]==kind) return command.Skip(2).ToArray();
        if (kind=="check") return mode is "deep" or "replay" ? ["--"+mode] : [];
        if (kind=="verify")
        {
            if (mode=="full") return ["--full"];
            bool changed=mode.StartsWith("changed:",StringComparison.Ordinal);
            string groups=(changed ? mode[8..] : mode).Replace('+',',');
            var args=new List<string>();
            if (changed) args.Add("--changed");
            if (groups!="standard,episode,release") args.AddRange(["--only",groups]);
            return args.ToArray();
        }
        return mode.Split(' ',StringSplitOptions.RemoveEmptyEntries);
    }

    public static string Resume(string kind,int n,string mode,IReadOnlyList<string>? command=null) =>
        Join(["gia",kind,n.ToString(),..ArgumentsFor(kind,mode,command)]);

    public static JsonObject Identity(Context ctx,string kind,int n,string mode,string[] command) =>
        Object(new { kind,episode=n,contract=Contracts.Identity(n).S("contract"),cwd=ctx.Root,args=ArgumentsFor(kind,mode,command),command });

    public static bool Matches(JsonObject job,Context ctx,string kind,int n,string mode,string[] command) =>
        job.S("mode")==mode && JsonNode.DeepEquals(job["identity"],Identity(ctx,kind,n,mode,command)) &&
        JsonNode.DeepEquals(job["command"],Data.Array(command));

    public static string[] Overtaken(Context ctx,int n,JsonObject job)
    {
        string folder=ctx.PathTo("films",n.ToString());
        if (!Directory.Exists(folder)) return [];
        double began=job["work_started"]?.Num() ?? job.N("started");
        return Directory.EnumerateFiles(folder).Where(path=>Path.GetExtension(path) is ".lua" or ".glsl" ||
            Path.GetFileName(path)=="script.md").Where(path=>(File.GetLastWriteTimeUtc(path)-DateTime.UnixEpoch).TotalSeconds>began)
            .Select(path=>Path.GetFileName(path)).Order(StringComparer.Ordinal).ToArray();
    }

    /// Read a film's own last job even after a restart, checking the kernel lock to detect an interrupted one.
    public static JsonObject? Last(Context ctx,int n)
    {
        var job=Read(PathFor(ctx,n)) ?? Read(Record(ctx,n));
        if (job!=null && (job.I("episode")!=n || !Kinds.Contains(job.S("kind")) || job.S("cwd",ctx.Root)!=ctx.Root)) job=null;
        bool held=Locks.Held(ctx,Locks.FilmKey(n),out var holder);
        int? pid=int.TryParse(holder,out int number) ? number : null;
        if (held && !(job!=null && (job.S("status")=="running" || job["pid"]?.Int()==pid)))
            return Object(new {state="running",kind="release",mode="",pid,secs=(double?)null,log=(string?)null,
                command=$"gia release {n} --status"});
        if (job==null) return null;
        bool done=job.S("status")=="done";
        int? code=job["exit_code"]?.Int();
        string state=held && !done ? "running" : !done ? "cut off" : code==0 ? "finished" : job.B("stopped") ? "stopped" : "failed";
        double started=job.N("started");
        string kind=job.S("kind"), mode=job.S("mode");
        var resources=job.O("resources");
        string? waiting=null;
        if (state=="running" && resources.S("id") is { Length:32 } id)
            foreach (var row in Telemetry.Collect(ctx,id).Select(Data.Obj))
                if (row.S("stage")=="recognition") waiting=row["waiting"]?.Str();
        return Object(new
        {
            resources,nested_wait=waiting,state,kind,mode,pid=job["pid"],exit=code,
            secs=state=="running" ? (int)Math.Max(Telemetry.Now-started,0) : job["secs"]?.Num(),
            at=job["ended"]?.Num() ?? started,log=job["log"],started,stages=job.O("stages"),
            waiting_for=state=="running" ? job["waiting_for"] : null,
            command=Resume(kind,n,mode,job["command"]?.Strings())
        });
    }

    public static string Age(double then)
    {
        double seconds=Math.Max(0,Telemetry.Now-then);
        return seconds<120 ? $"{(int)seconds}s ago" : seconds<7200 ? $"{(int)(seconds/60)}m ago" : $"{(int)(seconds/3600)}h ago";
    }

    public static string Describe(JsonObject job)
    {
        string name=job.S("command").Replace("gia ","");
        if (job.S("kind")=="release") return $"a release is running (pid {job["pid"]?.ToString() ?? "?"})";
        return job.S("state") switch
        {
            "running" when job.S("waiting_for")!="" => $"{name} is {job.S("waiting_for")}",
            "running" => $"{name} has been running for {job.N("secs"):G}s",
            "cut off" => $"{name} was cut off, it began {Age(job.N("at"))} and nothing is running now",
            string state => $"{name} {(state=="stopped" ? "was stopped" : state)} {Age(job.N("at"))}"
        };
    }
}
