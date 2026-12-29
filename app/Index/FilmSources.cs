using System.Text;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

/// Locate the original releases and completed local films independently of the working folders.
internal sealed record FilmSources(int Part,bool Local,string Movie,string Card,string? Script,string? Shots,string? Performance)
{
    public string Series => Local ? "local" : "history";

    static string? First(params string[] paths)
    {
        foreach (string path in paths)
        {
            if (!Path.Exists(path)) continue;
            if (!Files.Singular(path)) throw Failure.Refuse($"Expected a regular file at {path}");
            return path;
        }
        return null;
    }

    static FilmSources Sources(Context ctx,int n,bool local)
    {
        string movie=local ? ReleaseFiles.Master(ctx,n) : Contracts.Original(ctx,n);
        string card=Path.ChangeExtension(movie,".md");
        if (!Files.Regular(movie) || !Files.Singular(card))
            throw Failure.Refuse($"Missing movie or card for Part {n}");
        if (local)
            return new(n,true,movie,card,First(ReleaseFiles.Part(ctx,n,"script.md")),
                First(ReleaseFiles.Work(ctx,n,"shots.json")),First(ReleaseFiles.Work(ctx,n,"performance.json")));
        string root=ctx.Settings.Text("paths.archive");
        string? Archive(string file)
        {
            if (root=="") return null;
            string name="part"+n;
            return First(Files.Inside(root,name,file),Files.Inside(root,name,name,file));
        }
        string? script=Archive("SCRIPT.md") ?? Archive("storyboard/STORYBOARD.md");
        if (n==2 && script==null && root!="") script=First(Files.Inside(root,"early/storyboard/STORYBOARD.md"));
        return new(n,false,movie,card,script,Archive("shots.json"),Archive("performance.json"));
    }

    public static IEnumerable<FilmSources> All(Context ctx)
    {
        if (ctx.Settings.Text("paths.corner")!="")
            for (int n=1;n<=56;n++)
                if (File.Exists(Contracts.Original(ctx,n))) yield return Sources(ctx,n,false);
        foreach (int n in Contracts.Delivered(ctx)) yield return Sources(ctx,n,true);
    }

    public static FilmSources Select(Context ctx,int n,bool local)
    {
        if (!local && n<=56 && ctx.Settings.Text("paths.corner")!="" && File.Exists(Contracts.Original(ctx,n)))
            return Sources(ctx,n,false);
        if (!File.Exists(ReleaseFiles.Master(ctx,n))) throw Failure.Refuse($"No released film for Part {n}");
        return Sources(ctx,n,true);
    }

    /// Track the text and release evidence by content. Movie bytes are verified again for every sheet.
    public static (FilmSources[] Sources,string Digest) Capture(Context ctx)
    {
        var films=All(ctx).ToArray();
        var state=new StringBuilder();
        void Add(string? path)
        {
            if (path==null) state.Append("-\n");
            else state.Append(path.Length).Append(':').Append(path).Append('\t').Append(Files.Sha(path)).Append('\n');
        }
        if (films.Any(f=>!f.Local)) Add(First(Files.Inside(ctx.Settings.Text("paths.corner"),"history/index.json")));
        foreach (var film in films)
        {
            var item=new FileInfo(film.Movie);
            state.Append(film.Series).Append(' ').Append(film.Part).Append(' ').Append(item.FullName.Length).Append(':')
                .Append(item.FullName).Append('\t').Append(item.Length).Append(' ').Append(item.LastWriteTimeUtc.Ticks).Append('\n');
            Add(film.Card);
            Add(First(Path.ChangeExtension(film.Movie,".checks.json")));
            Add(film.Script);
            Add(film.Shots);
            Add(film.Performance);
            if (!film.Local) continue;
            Add(First(ReleaseFiles.Finished(ctx,film.Part)));
            Add(First(ReleaseFiles.Journal(ctx,film.Part)));
        }
        return (films,Files.Digest(state.ToString()));
    }

    public (string Layout,string Sha) Verify(Context ctx)
    {
        if (Local) Durable.Complete(ctx,Part);
        return Reference.Verified(ctx,Part,Movie);
    }

    int FrameCount()
    {
        var read=ProcessTool.Run("ffprobe",["-v","error","-protocol_whitelist","file,pipe","-select_streams","v:0",
            "-show_entries","stream=nb_frames","-of","csv=p=0",Movie],seconds:15);
        return read.Code==0 && int.TryParse(read.Stdout.Trim(),out int count) && count>0 ? count :
            throw Failure.Refuse($"Cannot read the movie length for Part {Part}");
    }

    static string Words(JsonNode? node) => node is JsonArray a ? string.Join(" ",a.Select(Words)) : node?.ToString() ?? "";

    /// Read the original captions and action without executing a film source.
    public JsonObject Document(Context ctx)
    {
        var (layout,sha)=Verify(ctx);
        int frames=FrameCount();
        string card=Contracts.Text(Card);
        string heading=card.Split('\n',2)[0].TrimStart('#',' ').Trim();
        var part=Regex.Match(heading,@"\bPart (\d+)\b");
        if (!part.Success || part.Groups[1].Value!=Part.ToString()) throw Failure.Refuse($"Wrong card for Part {Part}");
        string title=heading.Split('•').Last().Trim();
        title=Regex.Replace(title,@"^Part \d+:\s*","");
        var shots=new JsonArray();
        int next=0;
        if (Shots!=null)
        {
            var board=Files.Load(Shots).Obj();
            foreach (var row in board.A("shots").Select(Data.Obj))
            {
                int start=row.I("start",next);
                int end=row.I("end",start+row.I("frames"));
                if (start!=next || end<=start || end>frames) throw Failure.Refuse($"Broken shot list in Part {Part}");
                shots.Add(Data.Object(new { id=Words(row["id"]),start,end,set=Words(row["set"]??row["location"]),action=Words(row["action"]) }));
                next=end;
            }
            if (next!=frames || board.I("frames",frames)!=frames) throw Failure.Refuse($"Part {Part} has the wrong shot count or length");
        }
        var lines=new JsonArray();
        if (Performance!=null)
            foreach (var row in Files.Load(Performance).Arr().Select(Data.Obj))
            {
                int start=row.I("start",-1),end=row.I("end",-1);
                if (start<0 || end<=start || end>frames) throw Failure.Refuse($"Broken speech timing in Part {Part}");
                lines.Add(Data.Object(new { id=Words(row["id"]),start,end,speaker=row.S("speaker"),
                    text=row.S("text",row.S("line")),words=row["words"] }));
            }
        return Data.Object(new { part=Part,source=Series,title,frames,sha256=sha,layout,
            files=new { movie=Movie,card=Card,script=Script,performance=Performance,shots=Shots },
            card,script=Script==null ? null : Contracts.Text(Script),shots,lines });
    }
}
