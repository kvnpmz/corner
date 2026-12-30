using System.Text.Json.Nodes;
using FS = Gia.Files;
using IO = System.IO.Path;

namespace Gia;

/// One selected cut and the board, reports and references whose bytes must not change during a review.
public sealed class ReviewMovie
{
    public Context Context { get; }
    public int Episode => Context.Episode!.Value;
    public string Path { get; }
    public string Board { get; }
    public string? Checks { get; }
    public string Sha { get; }
    public bool Busy { get; }
    public int Count { get; }
    public double Fps { get; }
    public Dictionary<string,JsonObject> Shots { get; }
    public JsonObject Metrics { get; } = [];
    public JsonObject Data { get; } = [];
    public Dictionary<string,string> Files { get; } = [];
    public List<string> Lines { get; } = [];

    internal static string Inside(string root,string path)
    {
        if (path.Split(IO.DirectorySeparatorChar).Contains("..")) throw Failure.Refuse($"path must stay inside {root} without links");
        string name = FS.Inside(root,path);
        if (!FS.Regular(name)) throw Failure.Refuse("missing or linked file "+name);
        return name;
    }

    public ReviewMovie(Context ctx,Arguments args,bool evidence = false)
    {
        Context = ctx;
        string candidate = Cut.At(ctx,"candidate").MoviePath;
        Path = Inside(ctx.Out,args.Get("movie") is { } chosen ? IO.Combine(ctx.Root,chosen) : candidate);
        Sha = FS.Sha(Path);
        if (Path == candidate && !evidence)
        {
            var job = Jobs.Last(ctx,Episode);
            Busy = job != null && job.S("state") == "running" && job.O("stages").ContainsKey("movie");
        }
        if (Path == candidate && !Busy)
        {
            string sidecar = Inside(ctx.Out,"candidate.sha256");
            var fields = File.ReadAllText(sidecar).Trim().Split((char[]?)null,2,StringSplitOptions.RemoveEmptyEntries);
            if (fields.Length == 0 || !string.Equals(fields[0],Sha,StringComparison.OrdinalIgnoreCase) ||
                fields.Length > 1 && fields[1] != "candidate.mp4" && fields[1] != Rel(Path))
                throw Failure.Refuse("candidate sidecar does not match movie");
        }
        Board = Inside(ctx.Root,args.Get("board") ?? FS.Inside(ctx.Out,"shots.json"));
        var board = FS.Load(Board).Obj();
        Shots = Previews.Shots(board);
        Count = board.I("frames");
        Fps = board.N("fps",30);
        string folder = IO.GetDirectoryName(Path)!;
        string? compare = args.Get("compare") ?? (args.Has("changes") ? "previous" : null);
        string[] paths = args.Get("checks") is { } requested ? [IO.Combine(ctx.Root,requested)] :
            [IO.Combine(IO.ChangeExtension(Path,null),"checks.json"),IO.Combine(folder,"checks","checks.json"),
             IO.Combine(folder,"checks.json"),Path == candidate ? ReviewFiles.Check(ctx,"checks.json") : IO.Combine(folder,"checks.json")];
        bool failedPreview = false;
        foreach (string name in paths)
        {
            if (!File.Exists(name)) continue;
            var path = Inside(ctx.Out,name);
            if (FS.Load(path) is not JsonObject data || data.S("sha256") != Sha) continue;
            bool decoded = data.S("full_decode") == "pass" && data.I("frames") == Count && data.I("shots") == Shots.Count;
            if (!evidence && !args.Has("checks") && compare == null && Path == Cut.At(ctx,"workprint").MoviePath &&
                (args.Has("frame") || args.Has("frames")) && data.S("status") == "fail" && decoded)
            {
                failedPreview = true;
                break;
            }
            if (!decoded || data.S("status") != "pass" || data["failures"] is not JsonArray { Count:0 })
                throw Failure.Refuse("engine checks failed or disagree with the board");
            (Checks,Metrics) = (path,data);
            break;
        }
        if (Checks == null && !Busy && (args.Has("checks") || Path == candidate || evidence))
            throw Failure.Refuse("need passing checks.json for this movie SHA, run gia check or supply --checks");
        Files["movie"] = Rel(Path);
        Files["board"] = Rel(Board);
        Data["sha256"] = Sha;
        Data["frames"] = Count;
        Data["shots"] = Shots.Count;
        Data["board_sha256"] = FS.Sha(Board);
        Lines.Add($"{Rel(Path)}  {Sha[..12]}  {Count} frames  {Shots.Count} shots");
        if (Checks != null)
        {
            Files["checks"] = Rel(Checks);
            Data["checks_sha256"] = FS.Sha(Checks);
            Lines.Add("Recorded full decode passed • "+Rel(Checks));
        }
        else if (failedPreview)
        {
            Lines.Add("FAILED workprint • diagnostic frames only");
            Data["failed_preview"] = true;
        }
        else Lines.Add(Busy ? "This movie is still being checked • good for looking, not for a verdict" :
            "Unverified preview • using supplied board for frame numbers");
        if (compare != null) Compare(compare,args.Has("dry-run"));
    }

    public string Rel(string path) => IO.GetRelativePath(Context.Root,path);

    public string Destination(string directory,string name)
    {
        Contracts.Guard(Context,Episode);
        if (ReviewFiles.Released(Context) || File.Exists(Context.PathTo("masters",$"part{Episode}.mp4")))
            throw Failure.Refuse("release inputs present, read-only review only");
        return FS.Inside(Context.Out,directory,name);
    }

    public void Unchanged()
    {
        foreach (string key in new[] {"movie","checks","board","previous","speech_report"})
            if (Data[key == "movie" ? "sha256" : key+"_sha256"] is { } hash &&
                FS.Sha(Inside(Context.Root,Files[key])) != hash.Str())
                throw Failure.Refuse($"{key} changed during review, retry");
    }

    void Compare(string target,bool dry)
    {
        string old = target == "previous" ? Previews.Earlier(Context.Out,Sha,Path)
                ?? throw Failure.Usage("no distinct archived movie, specify --compare MOVIE") :
            Inside(Context.Out,IO.Combine(Context.Root,target));
        Files["previous"] = Rel(old);
        string previous = FS.Sha(old);
        Data["previous_sha256"] = previous;
        Lines.Add("Compare "+Rel(old));
        if (dry) return;
        var delta = Previews.Changes(Path,Sha,old,previous,Shots,Count,FS.Inside(Context.Out,"cache","review"));
        Unchanged();
        Data["comparison"] = delta;
        var names = delta.A("changed_shots").Strings();
        string ids = names.Length == 0 ? "none" : string.Join(", ",names);
        if (ids.Length > 200)
        {
            int stop = ids.LastIndexOf(", ",199,StringComparison.Ordinal);
            ids = ids[..(stop < 0 ? 200 : stop)]+" … (all in --json)";
        }
        Lines.Add($"{delta.I("changed_frames")} changed frames, {delta.I("removed_tail")} removed at end, "+
                  (delta.B("audio_changed") ? "audio changed" : "audio unchanged"));
        Lines.Add($"Changed shots ({names.Length}) {ids}");
    }

    public Result Result()
    {
        var result = new Result {Episode = Episode};
        result.Summary.AddRange(Lines);
        foreach (var (key,value) in Files) result.Artifacts[key] = value;
        foreach (var (key,value) in Data) result.Data[key] = value;
        return result;
    }
}
