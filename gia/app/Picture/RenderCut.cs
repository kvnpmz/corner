using System.Diagnostics;
using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class RenderCut
{
    /// Draw one cue or shot with three frames of handles on each side, its sound and its captions.
    public static Result Preview(Context ctx,string key,CancellationToken cancel=default)
    {
        if (!Directions.Identifier(key)) throw Failure.Usage("Choose a cue or shot ID");
        Writable(ctx);
        Performance show;
        try { show = Directed.Prepared(ctx); }
        catch (Exception ex) when (Unavailable(ex))
        {
            show = Directed.Prepare(ctx,preview:true).Show;
        }
        var binding = Directed.Binding(ctx);
        var shots = show.Plan.Board.A("shots");
        var span = show.Plan.Beats[key] as JsonObject ?? shots.Select(Data.Obj).FirstOrDefault(s => s.S("id") == key);
        Require(span != null,key,"choose a cue or shot ID");
        int first = Math.Max(0,span.I("start")-3), end = Math.Min(show.Plan.Frames,span.I("end")+3);
        var runtime=Verification.Runtime(ctx);
        JsonObject scene=[];
        if (Files.Singular(Contracts.Contract(ctx,ctx.Episode!.Value)))
            scene=SceneReuse.Keys(ctx,Verification.Plan(ctx,Verification.Before),runtime);
        string visual=scene.S("picture",Kept.Digest(new {runtime,direction=binding.S("direction")}));
        return Clip(ctx,show,key,first,end,visual,binding.S("mix"),()=>
        {
            Directed.Load(ctx);
            Require(JsonNode.DeepEquals(binding,Directed.Binding(ctx)),key,"changed during preview, retry");
            Writable(ctx);
        },cancel);
    }

    static string Archive(Cut cut)
    {
        if (cut.Mode == "candidate")
            return File.Exists(cut.MoviePath) ? Preserve(cut.Context,cut.MoviePath) : "";
        if (!File.Exists(cut.MoviePath) && !Directory.Exists(cut.FileAt("inputs"))) return "";
        string previous = cut.Destination + "-previous-" + DateTime.UtcNow.Ticks;
        Directory.Move(cut.Destination,previous);
        return Path.Combine(previous,Path.GetFileName(cut.MoviePath));
    }

    /// Encode a checked performance or resume the matching completed encode.
    public static JsonObject Render(Cut cut,Performance show,Result result,string? key=null,CancellationToken cancel=default)
    {
        var ctx = cut.Context;
        var mode = cut.Mode;
        var source = Directed.Binding(ctx);
        int frames = show.Plan.Frames;
        bool draft = mode == "workprint";
        int width = draft ? 360 : 720, samples = draft ? 0 : 4;
        string path = cut.MoviePath;
        var engine = Hashes(ctx);
        Writable(ctx);
        if (Current(cut,source,engine,frames))
        {
            if (Resources.RunId is string reuseId)
                Telemetry.Note(ctx,reuseId,"picture",new {episode=ctx.Episode,mode,decision="reuse",sha=Files.Sha(path),seconds=0});
            result.Data["decision"]="reuse";
            result.Data["drawn_frames"]=0;
            result.Note($"PASS reuse {mode} {path}");
            return Files.Load(cut.FileAt("render.json")).Obj();
        }
        var prior = ReusablePicture(cut,key,engine,frames);
        bool keep=prior!=null && !draft && prior.S("audio")==source.S("mix");
        string previous = keep ? path : Archive(cut);
        result.Data["decision"]=keep ? "retain" : prior!=null ? "remix" : "render";
        result.Data["drawn_frames"]=prior==null ? frames : 0;
        Directory.CreateDirectory(cut.Destination);
        if (draft) Capture(ctx,cut.FileAt("inputs"),engine);
        var clock = Stopwatch.StartNew();
        string mix = Files.Inside(ctx.Out,"audio/mix.wav");
        string gpu;
        int taps;
        JsonObject pipeline;
        if (prior != null)
        {
            Require(Files.Sha(previous)==prior.S("movie"),mode,"checked video changed during reuse");
            if (!keep) Encode.Remix(ctx,previous,path,frames,mix,cancel);
            gpu = prior.S("gpu");
            taps = prior.I("mapTaps");
            pipeline = prior.O("pipeline");
            result.Note("REUSE checked video " + prior.S("movie"));
        }
        else
        {
            var stats = Movie.Encode(ctx,show,path,width,samples,0,frames,mix,mode,burn:Subtitles.Load(ctx.Out),
                production:true,cancel:cancel);
            gpu = stats.Device;
            taps = stats.Samples == 4 ? 4 : 1;
            pipeline = stats.Json();
        }
        Movie.CheckPipeline(pipeline,frames);
        Directed.Prepared(ctx);
        Require(JsonNode.DeepEquals(engine,Hashes(ctx)) && JsonNode.DeepEquals(source,Directed.Binding(ctx)),
            mode,$"inputs changed during rendering, run gia build {ctx.Episode} prep");
        if (keep) Require(Files.Sha(path)==prior!.S("movie"),mode,"checked video changed during reuse");
        string preset = Presets.Preset(ctx,mode);
        if (mode == "candidate") Presets.Delivery(path,preset);
        var report = Object(new
        {
            movie = Files.Sha(path), width, internalWidth = width, height = width*16/9,
            direction = source.S("direction"), frames, msaa = samples, mode, preset,
            gpu, mapTaps = taps, pictureKey = key, videoFrom = prior?.S("movie"),
            seconds = clock.Elapsed.TotalSeconds, engine, audio = Files.Sha(mix),
            subtitles = Files.Sha(Files.Inside(ctx.Out,"candidate.srt")), pipeline
        });
        Directed.Publish(cut.Destination,new Dictionary<string,byte[]>
        {
            ["candidate-engine.json"] = Directed.Encode(engine), ["render.json"] = Directed.Encode(report)
        });
        if (Resources.RunId is string renderId)
            Telemetry.Note(ctx,renderId,"picture",new {episode=ctx.Episode,mode,decision=result.Data["decision"],
                sha=report.S("movie"),seconds=report.N("seconds")});
        result.Note($"PASS {mode} {path} {frames}");
        return report;
    }

    /// Make an early cut, a full-size look or the review movie with the current mix.
    public static Result Run(Context ctx,string mode,CancellationToken cancel=default)
    {
        var cut = Cut.At(ctx,mode);
        Writable(ctx);
        var show = Directed.Prepared(ctx);
        if (mode == "candidate")
        {
            Repository.Committed(ctx,ctx.Episode!.Value);
            var early = Cut.At(ctx,"workprint");
            if (!CheckedPreview(early) || !File.Exists(early.FileAt("inputs/engine.json")))
                throw Failure.Refuse("Preserve and review an early cut before rendering the candidate");
        }
        Directed.Precheck(ctx,show);
        var result = new Result();
        void Log(string line) { result.Note(line); if (Jobs.Worker) Console.WriteLine(line); }
        (JsonObject? picture,string[]? shots) = mode == "look" ? (null,null) : CutChecks.Plan(ctx,show);
        Log("Verifying standard,episode");
        string? pictureKey=Production.Before(ctx,show,shots,Log,cancel);
        if (Jobs.Worker) Console.WriteLine("PASS clearance and pre-render checks");
        Writable(ctx);
        var report = Render(cut,show,result,pictureKey,cancel);
        if (Jobs.Worker) Console.WriteLine($"PASS {mode} {cut.MoviePath}");
        Production.ReviewCut(cut,show,picture,Log,cancel);
        result.Artifacts["movie"] = cut.MoviePath;
        result.Artifacts["render"] = cut.FileAt("render.json");
        result.Data["pipeline"] = report.O("pipeline");
        result.Data["sha256"] = report.S("movie");
        result.Artifacts["checks"] = cut.FileAt(mode == "candidate" ? "checks.json" : "checks/checks.json");
        return result;
    }
}
