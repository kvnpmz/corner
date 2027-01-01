using System.Text.Json;
using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

/// Paths for an encoded cut and the evidence belonging only to that cut.
public sealed record Cut(Context Context,string Mode,string Destination,string MoviePath)
{
    public string FileAt(params string[] parts) => Files.Inside(Destination,parts);
    public string Evidence(string name) => Path.GetRelativePath(Context.Root,FileAt(name));

    public static Cut At(Context ctx,string mode)
    {
        string output = ctx.Out;
        var (folder,name) = mode switch
        {
            "workprint" => ("work/early/night","work/early/night/workprint.mp4"),
            "look" => ("work/look","work/look/night.mp4"),
            "candidate" => ("checks",ReleaseFiles.ReviewName(output,ctx.Episode!.Value)),
            _ => throw Failure.Usage("Choose workprint, look or candidate")
        };
        return new(ctx,mode,Files.Inside(output,folder),Files.Inside(output,name));
    }
}

public static partial class RenderCut
{
    static bool Unavailable(Exception e) => e is Failure or IOException or UnauthorizedAccessException or JsonException or InvalidOperationException;

    /// A completed encode can outlive an interrupted review or a lost sidecar.
    public static bool Current(Cut cut,JsonObject source,JsonObject engine,int frames)
    {
        try
        {
            var report = Files.Load(cut.FileAt("render.json")).Obj();
            Movie.CheckPipeline(report.O("pipeline"),frames);
            return report.S("mode") == cut.Mode && report.I("frames") == frames &&
                (cut.Mode != "workprint" || JsonNode.DeepEquals(Files.Load(cut.FileAt("inputs/engine.json")),engine)) &&
                report["direction"].Str() == source["direction"].Str() && report["audio"].Str() == source["mix"].Str() &&
                JsonNode.DeepEquals(report["engine"],engine) && JsonNode.DeepEquals(Files.Load(cut.FileAt("candidate-engine.json")),engine) &&
                report.S("preset") == Presets.Preset(cut.Context,cut.Mode) && report.S("movie") == Files.Sha(cut.MoviePath);
        }
        catch (Exception e) when (Unavailable(e)) { return false; }
    }

    public static bool CheckedPreview(Cut cut)
    {
        try
        {
            var sha = Files.Sha(cut.MoviePath);
            var checks = Files.Load(cut.FileAt("checks/checks.json")).Obj();
            return checks.S("status") == "pass" && checks.S("full_decode") == "pass" && checks.S("sha256") == sha &&
                Files.Load(cut.FileAt("checks/audio-review.json")).Obj().S("sha256") == sha &&
                Files.Load(cut.FileAt("render.json")).Obj().S("movie") == sha;
        }
        catch (Exception e) when (Unavailable(e)) { return false; }
    }

    /// Copy video only from a checked encode with the same picture, engine, preset and burned words.
    public static JsonObject? ReusablePicture(Cut cut,string? key,JsonObject engine,int frames)
    {
        if (string.IsNullOrEmpty(key) || cut.Mode is not ("workprint" or "candidate") ||
            Kept.Fresh) return null;
        try
        {
            var prior = Files.Load(cut.FileAt("render.json")).Obj();
            var source = Object(new { direction = prior.S("direction"), mix = prior.S("audio") });
            if (key != prior.S("pictureKey") || prior.S("subtitles") != Files.Sha(Files.Inside(cut.Context.Out,"candidate.srt")) ||
                !Current(cut,source,engine,frames)) return null;
            if (cut.Mode == "workprint") return CheckedPreview(cut) ? prior : null;
            var index = Files.Load(cut.FileAt("evidence-index.json")).Obj();
            var checks = Files.Load(cut.FileAt("checks.json")).Obj();
            var evidence = index.O("evidence");
            if (index.S("sha256") != prior.S("movie") || !index.A("passed").Strings().Contains("engine-check") ||
                checks.S("status") != "pass" || checks.S("full_decode") != "pass" || checks.S("sha256") != prior.S("movie")) return null;
            foreach (var name in new[] { "render.json", "checks.json" })
                if (evidence.S(cut.Evidence(name),evidence.S(cut.FileAt(name))) != Files.Sha(cut.FileAt(name))) return null;
            return prior;
        }
        catch (Exception e) when (Unavailable(e)) { return null; }
    }

    /// Keep an earlier movie under its own digest, without replacing an existing version.
    public static string Preserve(Context ctx,string movie)
    {
        movie = Files.Inside(ctx.Out,movie);
        string sha = Files.Sha(movie);
        string folder = Files.Inside(ctx.Out,"versions");
        Directory.CreateDirectory(folder);
        string target = Files.Inside(folder,sha+".mp4");
        if (!File.Exists(target))
        {
            string spare = Files.Inside(folder,Path.GetRandomFileName());
            try
            {
                File.Copy(movie,spare);
                Require(Files.Sha(spare) == sha,movie,"movie changed while archiving");
                try { File.Move(spare,target); }
                catch (IOException) when (File.Exists(target)) { }
            }
            finally { File.Delete(spare); }
        }
        Require(Files.Sha(Files.Inside(folder,sha+".mp4")) == sha,movie,"iteration archive conflict");
        return target;
    }
}
