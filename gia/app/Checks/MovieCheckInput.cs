using System.Text.Json.Nodes;

namespace Gia;

/// Read one edit and keep the decoded evidence inside this film's output folder.
internal sealed class MovieCheckInput
{
    internal Context Context { get; }
    internal string Path { get; }
    internal string Name { get; }
    internal bool Draft { get; }
    internal string Folder { get; }
    internal JsonObject Board { get; }
    internal int Count { get; }
    internal JsonObject[] Shots { get; }
    internal JsonObject[] Events { get; }
    internal HashSet<int> Cuts { get; }
    internal SubtitleTrack Track { get; }
    internal Dictionary<string,double[][]> Art { get; }
    internal Dictionary<string,double[][]> Actors { get; }
    internal string[] Columns { get; }
    internal CameraRow[] Cameras { get; }
    internal Action<string> Log { get; }
    internal CancellationToken Cancel { get; }

    internal MovieCheckInput(Context ctx,string path,bool draft,string folder,Action<string>? log,CancellationToken cancel)
    {
        Context = ctx;
        Path = Ratchet.Local(ctx.PathTo(path));
        Name = System.IO.Path.GetRelativePath(ctx.Root,Path);
        Draft = draft;
        Folder = folder;
        Log = log ?? (_ => { });
        Cancel = cancel;
        cancel.ThrowIfCancellationRequested();
        Board = Source("shots.json").Obj();
        Count = Board["frames"].Int();
        Shots = Board["shots"].Arr().Select(Data.Obj).ToArray();
        if (Count <= 0 || Shots.Length == 0 || Shots.Any(s => s["lines"] is not JsonArray ||
            s["speakers"] is not JsonArray || s["visible"] is not JsonArray))
            throw new Failure("Expected shared shot schema. Use the original episode tools for legacy films.");
        Cuts = [..Shots.Select(s => s["start"].Int())];
        Events = Source("performance.json").Arr().Select(Data.Obj).ToArray();
        string sidecar = Ratchet.Local(Files.Inside(ctx.Out,"candidate.srt"));
        Track = new(Subtitles.Read(File.ReadAllText(sidecar)),Board.A("shots"));
        var animation = Source("animation.json").Obj();
        Columns = animation["columns"].Strings();
        Actors = Curves(animation["actors"].Obj(),"");
        Art = Curves(Source("articulation.json").Obj()," articulation");
        var cameras = Source("cameras.json").Obj().A("frames");
        if (cameras.Count != Count) throw new Failure("Incomplete cameras");
        Cameras = cameras.Select(v =>
        {
            var row = v.Arr();
            if (row.Count != 8) throw new Failure("Invalid lens or aim");
            return CameraRow.Read(row);
        }).ToArray();

        JsonNode Source(string name) => Files.Load(Ratchet.Local(Files.Inside(ctx.Out,name)));

        Dictionary<string,double[][]> Curves(JsonObject source,string suffix)
        {
            var curves = new Dictionary<string,double[][]>();
            foreach (var (name,data) in source)
            {
                cancel.ThrowIfCancellationRequested();
                var rows = data.Arr().Select(Data.Doubles).ToArray();
                if (rows.Length != Count || rows[0].Length == 0 || rows.Any(row => row.Length != rows[0].Length))
                    throw new Failure($"Missing, incomplete or invalid {name}{suffix} curves");
                curves.Add(name,rows);
            }
            return curves;
        }
    }

    internal string Output(string name) => Files.Inside(Folder,name);

    internal static string Destination(Context ctx,string? destination)
    {
        string folder = Files.Inside(ctx.Out,destination ?? "checks");
        Directory.CreateDirectory(folder);
        return folder;
    }
}
