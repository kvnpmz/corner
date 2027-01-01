using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class RenderCut
{
    static JsonObject? PriorClip(string folder,string name,string picture,int frames)
    {
        if (Kept.Fresh) return null;
        try
        {
            string At(string suffix) => Files.Inside(folder,name+suffix);
            var record=Ratchet.Read(At(".reuse.json"));
            SceneReuse.Checksum(record);
            Movie.CheckPipeline(record.O("pipeline"),frames);
            foreach (string suffix in new[]{".mp4",".preview.png",".preview.json"})
                if (!Files.Singular(At(suffix)) || record.O("files").S(suffix)!=Files.Sha(At(suffix))) return null;
            return record.S("picture")==picture ? record : null;
        }
        catch (Exception e) when (Unavailable(e)) { return null; }
    }

    /// Keep preview evidence separate from candidate authority, including both handles in every clip.
    public static Result Clip(Context ctx,Performance show,string name,int first,int end,string visual,string audio,
        Action validate,CancellationToken cancel=default)
    {
        if (!Directions.Identifier(name) || visual.Length!=64) throw Failure.Usage("Choose a named preview with verified inputs");
        Writable(ctx);
        var folder=Files.Inside(ctx.Out,"work/detail");
        string At(string suffix) => Files.Inside(folder,name+suffix);
        string picture=Kept.Digest(new {ctx.Episode,name,first,end,visual,preset=Presets.Preset(ctx,"clip")});
        string mix=Files.Inside(ctx.Out,"audio/mix.wav");
        double start=Telemetry.Seconds;
        var prior=PriorClip(folder,name,picture,end-first);
        string action=prior==null ? "render" : prior.S("audio")==audio ? "reuse" : "remix";
        var pipeline=prior?.O("pipeline");
        cancel.ThrowIfCancellationRequested();
        if (action=="reuse") validate();
        else
        {
            var temp=Directory.CreateDirectory(Files.Inside(folder,"."+Path.GetRandomFileName())).FullName;
            try
            {
                string preview=Path.Combine(temp,"preview.mp4");
                if (prior==null)
                    pipeline=Movie.Encode(ctx,show,preview,360,0,first,end,mix,"clip",burn:Subtitles.Load(ctx.Out),
                        production:true,cancel:cancel).Json();
                else
                {
                    Encode.Remix(ctx,At(".mp4"),preview,end-first,mix,cancel,first);
                    Require(Files.Sha(At(".mp4"))==prior.O("files").S(".mp4"),name,"movie changed during remix");
                }
                var (images,report)=Previews.Sidecars(preview,first,end,show.Plan.Board.A("shots"));
                var bytes=new Dictionary<string,byte[]> { [".preview.png"]=images,[".preview.json"]=report,[".mp4"]=File.ReadAllBytes(preview) };
                var files=bytes.ToDictionary(k=>k.Key,k=>Directed.Digest(k.Value));
                var record=SceneReuse.Seal(Object(new {picture,audio,files,pipeline}),[]);
                bytes[".reuse.json"]=Directed.Encode(record);
                validate();
                Writable(ctx);
                Directed.Publish(folder,bytes.ToDictionary(k=>name+k.Key,k=>k.Value));
            }
            finally { Directory.Delete(temp,true); }
        }
        var result=new Result().Note($"PASS {At(".mp4")} [{first},{end})").Note($"PASS sheet {At(".preview.png")}").Note("Preview • "+action);
        result.Artifacts["movie"]=At(".mp4");
        result.Artifacts["sheet"]=At(".preview.png");
        result.Artifacts["motion"]=At(".preview.json");
        result.Data["pipeline"]=pipeline;
        if (Resources.RunId is string run)
            Telemetry.Note(ctx,run,"picture",new {episode=ctx.Episode,mode="preview",decision=action,seconds=Telemetry.Seconds-start});
        result.Data["decision"]=action;
        result.Data["drawn_frames"]=action=="render" ? end-first : 0;
        return result;
    }
}
