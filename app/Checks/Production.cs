using System.Text;
using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Production
{
    /// Run the film's own story checks and verify that the performed hands and feet reach their marks.
    public static void Story(Play play,ISet<string>? scheduled=null)
    {
        play.Staging.Story(scheduled);
        var missed = play.Crew.Check(actual:play.Pose);
        Require(missed.Count == 0,"hands and feet",string.Join("; ",missed));
    }

    /// Check the locked performance, approved words, subtitle clock and all six sound files together.
    public static JsonObject Gates(Play play, Action<string>? log=null,ISet<string>? scheduled=null)
    {
        var ctx = play.Context;
        var show = play.Show;
        var plan = show.Plan;
        Directions.CheckLength(play.Frames);
        Require(play.Cut.Length == play.Frames,"edit","cut count disagrees with the film length");
        using var lua = new FilmLua(ctx.Film,ctx.House);
        var events = Directed.Dialogue(ctx,lua,plan.Setup.Scene,show.Voices);
        Require(JsonNode.DeepEquals(events,plan.Events),"events","reconform locked takes");
        var report = Subtitles.Check(Files.Inside(ctx.Out,"candidate.srt"),events,play.Frames);
        var layers = Mixer.Verify(Files.Inside(ctx.Out,"audio"),plan,lua);
        Mixer.Isolated(events,layers,play.Checks);
        Story(play,scheduled);
        Directed.Publish(Files.Inside(ctx.Out,"checks"),new Dictionary<string,byte[]>
        {
            ["captions.json"] = Directed.Encode(report)
        });
        log?.Invoke("PASS subtitles, dialogue, float32 stems, exact premix and PCM24 " + report.I("cues"));
        return report;
    }

    /// Require an encode of this version of the edit and this exact mix.
    public static string Candidate(Context ctx,string? movie=null)
    {
        var show = Directed.Prepared(ctx);
        var cut = Cut.At(ctx,"candidate");
        var report = Files.Load(cut.FileAt("render.json")).Obj();
        Movie.CheckPipeline(report.O("pipeline"),show.Plan.Frames);
        var source = Directed.Binding(ctx);
        string digest = Files.Sha(cut.MoviePath);
        Require(report.S("direction") == source.S("direction") && report.S("audio") == source.S("mix") &&
            report.S("movie") == digest && (movie == null || Files.Sha(movie) == digest),"candidate","render again");
        return digest;
    }

    public static readonly string[] Reviews = ["checks","audio-review","matched","performance","eyes","sightlines","subtitles"];

    /// Issue the checksum only when every final report describes the same movie.
    public static string Sidecar(Context ctx)
    {
        RenderCut.Writable(ctx);
        var cut = Cut.At(ctx,"candidate");
        string digest = Candidate(ctx);
        foreach (var name in Reviews)
        {
            var report = Ratchet.Read(cut.FileAt(name+".json"));
            Require(report.S("sha256") == digest,name,"stale review");
            if (name == "checks")
                Require(report.S("status") == "pass" && report.S("full_decode") == "pass",name,"movie did not pass");
        }
        string nameInProject = Path.GetRelativePath(ctx.Root,cut.MoviePath);
        var line = Encoding.UTF8.GetBytes($"{digest}  {nameInProject}\n");
        RenderCut.Writable(ctx);
        Directed.Publish(ctx.Out,new Dictionary<string,byte[]> { ["candidate.sha256"] = line });
        var stored = Files.Inside(ctx.Out,"candidate.sha256");
        Require(File.ReadAllBytes(stored).AsSpan().SequenceEqual(line) && Files.Sha(cut.MoviePath) == digest,
            "candidate","checksum mismatch");
        return stored;
    }

    /// Hear the full decoded track and the individual lines with the configured local listener.
    public static (JsonObject Report,float[] Decoded) Listen(Context ctx,Performance show,string movie,string destination,
        bool fresh=false,Action<string>? log=null,IListener? supplied=null)
    {
        using var lua = new FilmLua(ctx.Film,ctx.House);
        using var owned = supplied == null ? Parts.Listener(ctx) : null;
        var recognition = new Recognition(supplied ?? owned!,Files.Inside(ctx.Out,"cache"));
        var result = Mixer.Review(ctx,show.Plan,lua,movie,recognition,fresh || Kept.Fresh,destination);
        string[] inspect = result.Report.A("inspect").Strings();
        log?.Invoke($"PASS decoded speech {result.Report.A("lines").Count} lines" +
            (inspect.Length == 0 ? "" : ", inspect " + string.Join(", ",inspect)));
        return result;
    }

    /// Feed the same decoded samples to the listener and to the visual performance comparisons.
    public static JsonObject Screen(Play play,string movie,Action<string>? log=null,CancellationToken cancel=default,IListener? listener=null)
    {
        var ctx = play.Context;
        string digest = Candidate(ctx,movie);
        cancel.ThrowIfCancellationRequested();
        var (_,decoded) = Listen(ctx,play.Show,movie,Files.Inside(ctx.Out,"checks"),log:log,supplied:listener);
        var report = Screening.Review(play,movie,decoded,cancel);
        Require(Candidate(ctx,movie) == digest,movie,"changed during screening");
        return report;
    }

    public static Result Check(Context ctx,string mode,string? path=null,CancellationToken cancel=default)
    {
        var result = new Result();
        void Note(string text) => result.Note(text);
        if (mode == "sidecar")
        {
            result.Artifacts["sidecar"] = Sidecar(ctx);
            return result.Note("PASS candidate.sha256");
        }
        var show = Directed.Prepared(ctx);
        using var play = new Play(ctx,show);
        string movie = path != null ? Files.Inside(ctx.Out,ctx.PathTo(path)) : Cut.At(ctx,"candidate").MoviePath;
        switch (mode)
        {
            case "gates":
                result.Data["clearance"] = Clearance.Run(play,null,Kept.Fresh,Note,cancel);
                result.Data["captions"] = Gates(play,Note);
                break;
            case "models":
                var models = PoseChecks.Models(play,cancel:cancel);
                result.Data["models"] = models;
                foreach (var warning in models.A("warnings").Strings()) Note("WARN "+warning);
                Note($"PASS Blender checked {models.I("poses")} poses");
                break;
            case "listen" or "dialogue":
                string folder = mode == "listen" ? Path.GetDirectoryName(movie)! : ctx.Out;
                var (report,_) = Listen(ctx,show,movie,Files.Inside(folder,"checks"),log:Note);
                result.Data["audio"] = report;
                break;
            case "screen":
                result.Data["screening"] = Screen(play,movie,Note,cancel);
                Note("PASS screening");
                break;
            default: throw Failure.Usage("Choose a production check");
        }
        Directed.Prepared(ctx);
        return result;
    }
}
