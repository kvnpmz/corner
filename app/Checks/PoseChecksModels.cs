using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class PoseChecks
{
    static JsonObject[] ExportAll(Play play, (string Key,int Frame)[] poses, string folder, CancellationToken cancel)
    {
        int workers = Capacity.Detect().Workers(useful:poses.Length);
        (Func<int,JsonObject> Build, IDisposable? Owner) Open()
        {
            var worker = new Play(play.Context,play.Show);
            return (i => Export(worker,poses[i].Key,poses[i].Frame,folder),worker);
        }
        using var jobs = new PipelineWorkers<JsonObject>(Enumerable.Range(0,poses.Length).ToArray(),workers,Open,cancel);
        return jobs.Read().ToArray();
    }

    /// Check live models and seek repeatability, sharing one graphics context with the sampled eye check.
    public static JsonObject Models(Play play, string? prior = null, bool reusePicture = false, CancellationToken cancel = default)
    {
        cancel.ThrowIfCancellationRequested();
        var ctx = play.Context;
        string dest = Files.Inside(ctx.Out,"checks","poses");
        string validation = Files.Inside(dest,"validation.json");
        string direction = Files.Inside(ctx.Out,"direction.json");
        bool portable = Parts.Painter(ctx).Portable;
        prior ??= Environment.GetEnvironmentVariable("GIA_REUSE_POSES");
        reusePicture |= Environment.GetEnvironmentVariable("GIA_REUSE_PICTURE") == "1";
        if (!Kept.Fresh && !string.IsNullOrEmpty(prior) && File.Exists(validation) && Files.Sha(validation) == prior)
        {
            var old = Files.Load(validation).Obj();
            if (!reusePicture)
            {
                var track = Subtitles.Load(ctx.Out);
                old["warnings"] = Data.Array(Screening.Early(play,track,frames => Movie.Studio(ctx,play.Show,frames,720,4,cancel:cancel)));
            }
            old["direction"] = Files.Sha(direction);
            Directed.Publish(dest,new Dictionary<string,byte[]> { ["validation.json"] = Directed.Encode(old) });
            return old;
        }

        var poses = Samples(play).SelectMany(p => p.Value.Select(f => (p.Key,f))).ToArray();
        Require(poses.Length > 0,"models","check cast and staging");
        var info = new JsonObject();
        string folder = Files.Inside(ctx.Out,"checks",".poses-"+Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(folder);
        try
        {
            var rows = ExportAll(play,poses,folder,cancel);
            Files.Save(Files.Inside(folder,"source.json"),rows);
            JsonNode[] answers = [];
            IEnumerable<(int Frame,byte[] Image)> Draw(int[] frames)
            {
                using var stage = new Renderer(play,720,4,portable:portable);
                using var stop = CancellationTokenSource.CreateLinkedTokenSource(cancel);
                var blender = Task.Run(() => Imported(ctx,rows,folder,stop.Token),stop.Token);
                try
                {
                    foreach (var (k,value) in Smoke(play,stage)) info[k] = value?.DeepClone();
                    foreach (var picture in Movie.Studio(ctx,play.Show,frames,720,4,cancel:cancel,stage:stage))
                        yield return picture;
                    stage.Scope.Check("drawing the sample");
                    answers = blender.GetAwaiter().GetResult().Answers;
                }
                finally
                {
                    stop.Cancel();
                    if (!blender.IsCompleted)
                    {
                        try { blender.GetAwaiter().GetResult(); }
                        catch (Exception) when (blender.IsCanceled || blender.IsFaulted) {}
                    }
                }
            }
            info["warnings"] = Data.Array(Screening.Early(play,Subtitles.Load(ctx.Out),Draw));
            Require(answers.Length == rows.Length,"models","missing Blender answers");
            var checks = new JsonArray();
            foreach (var (row,item) in rows.Zip(answers))
            {
                var check = item.Obj();
                string name = row.S("name"), sha256 = row.S("sha256");
                int triangles = row.I("triangles");
                Require(check.B("boundsOK") && check.S("sha256") == sha256 && check.I("triangles") == triangles &&
                    Files.Sha(Files.Inside(folder,name)) == sha256,name,"Blender mismatch");
                checks.Add(Object(new { name,triangles,sha256,boundsOK = true }));
            }
            Files.Save(Files.Inside(folder,"blender.json"),new {version = answers[0].Obj()["version"].Str(),checks});
            info["direction"] = Files.Sha(direction);
            info["poses"] = rows.Length;
            var bundle = new Dictionary<string,byte[]>();
            foreach (string file in Directory.EnumerateFiles(folder).Order())
            {
                cancel.ThrowIfCancellationRequested();
                bundle[Path.GetFileName(file)] = File.ReadAllBytes(Files.Inside(folder,file));
            }
            bundle["validation.json"] = Directed.Encode(info);
            Directed.Publish(dest,bundle);
            return info;
        }
        finally { Directory.Delete(folder,true); }
    }
}
