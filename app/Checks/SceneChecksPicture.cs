using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public sealed partial class SceneChecks
{
    public const int Stray = 4;

    /// Solid frames fail at once. Other exposure risks need a second look at the decoded movie.
    public static string? Exposure(SubtitleTrack track, int frame, byte[] rgb)
    {
        int width = (int)Math.Round(Math.Sqrt(rgb.Length*3d/16)), height = width*16/9;
        Require(width > 0 && (long)width*height*3 == rgb.Length,frame.ToString(),"use a full portrait frame");
        var y = Stillness.Luma(rgb,width,height);
        var hidden = track.Hidden(frame,Stillness.Height,Stillness.Width);
        int count = 0;
        for (int i = 0; i < y.Length; i++) if (!hidden[i]) y[count++] = y[i];
        Require(count > 0,frame.ToString(),"subtitles leave no picture to measure");
        var (spread,black,white) = Stillness.Exposure(y.AsSpan(0,count));
        if (!Stillness.Suspect(spread,black,white)) return null;
        for (int i = 3; i < rgb.Length; i++)
            if (rgb[i] != rgb[i%3])
                return FormattableString.Invariant($"spread={spread:F1} black={black*100:F1}% white={white*100:F1}%");
        throw new Failure($"{frame}: solid frame fails decoded exposure even with allow_solid, keep visible detail or cut earlier");
    }

    public static PictureFrame Geometry(Play play, int frame) => Geometry(play.Prepare(frame));

    public static PictureFrame Geometry(PictureFrame picture)
    {
        foreach (var layer in picture.Layers)
            if (layer.Mesh != null)
                foreach (var (name,batch) in layer.Mesh)
                    if (!batch.All(float.IsFinite)) throw new Failure($"{picture.Frame}: nonfinite geometry in {name}");
        return picture;
    }

    /// Revisit the queued images in reverse order. A few rasterized edge pixels may differ.
    public static void CompareReadbacks(int first, int end, IReadOnlyList<(int Frame,byte[] Image)> queued, Func<int,byte[]> render)
    {
        Require(end > first && queued.Select(row => row.Frame).SequenceEqual(Enumerable.Range(first,end-first)),
            first.ToString(),"missing or reordered readbacks");
        for (int index = queued.Count-1; index >= 0; index--)
        {
            var (f,image) = queued[index];
            byte[] original = render(f);
            Require(image.Length == original.Length && image.Length % 3 == 0,f.ToString(),"inconsistent render dimensions");
            int stray = 0, peak = 0;
            long sum = 0, stable = 0;
            for (int i = 0; i < image.Length; i += 3)
            {
                int r = Math.Abs(image[i]-original[i]), g = Math.Abs(image[i+1]-original[i+1]), b = Math.Abs(image[i+2]-original[i+2]);
                int error = Math.Max(r,Math.Max(g,b));
                peak = Math.Max(peak,error);
                sum += r+g+b;
                if (error > 8) stray++;
                else stable += r+g+b;
            }
            if (stray > Stray || !(stable/(double)(image.Length-stray*3) <= .001))
                throw new Failure($"{f}: out-of-order RGB differences pixels={stray} max={peak} mean={sum/(double)image.Length:G5}");
        }
    }

    public static void CheckReadback(Play play, Renderer scope, int first)
    {
        Require((uint)first < play.Frames,first.ToString(),"choose a frame in this cut");
        int end = Math.Min(first+Movie.Buffers+1,play.Frames);
        var frames = Enumerable.Range(first,end-first).ToArray();
        var stats = new MovieStats { Width=scope.Width,Height=scope.Height,Readbacks=Math.Min(Movie.Buffers,frames.Length) };
        var scenes = frames.Select(f => Pipeline.Build(f,() => Geometry(play,f),
            p => p.Layers.Where(layer => layer.Mesh != null).SelectMany(layer => layer.Mesh!.Values),portable:!scope.Native));
        var queued = Pipeline.Pictures(scenes,frames,scope.Queue,scope.Receive,stats).ToArray();
        CompareReadbacks(first,end,queued,f => scope.Render(play.Prepare(f)));
        scope.Scope.Check("readback");
    }

    /// Sample random frames as well as every cut, cue start, peak and final frame.
    public void Frames(ProbeCases checks, Play play, Func<string,int,double[]> row)
    {
        using var lua = new FilmLua(ctx.Film,ctx.House);
        var hooks = new FilmHooks(lua,original);
        var animation = play.Show.Animation;
        var crew = LuaSet.CameraCrew(ctx,lua,original,animation,hooks);
        var cameras = Directions.CameraFrames(original,hooks,(key,f) =>
        {
            var (at,turn,_) = crew.Spot(key,f);
            return (at,turn);
        });
        var required = new SortedSet<int>();
        foreach (var beat in original.Beats.Select(pair => pair.Value.Obj()))
            required.UnionWith([beat.I("start"),beat.I("peak"),beat.I("end")-1]);
        foreach (var shot in play.Shots) required.UnionWith([shot.I("start"),shot.I("end")-1]);
        checks.Frames("direct.frame",0,play.Frames-1,f =>
        {
            var lens = play.Show.Cameras[f];
            Require(cameras[f] == lens && lens.Shot == play.Cut[f].S("id"),f.ToString(),"camera or shot drift");
            foreach (var (key,track) in animation.Actors)
            {
                var expected = (double[])track[f].Clone();
                if (animation.Silent[key][f] != 0) expected[animation.Slots["jaw"]] = animation.Silent[key][f];
                Require(row(key,f).AsSpan().SequenceEqual(expected),key,$"wrong rig input at frame {f}");
            }
        },required:required);
    }

    /// Confirm the real edit still owns the cameras, curves, recorded speech and mastered sound.
    public void Playback(ProbeCases checks, Play play, Renderer? scope)
    {
        Timeline.Anchors(original);
        var live = play.Show.Plan;
        Require(JsonNode.DeepEquals(original.Board,live.Board) && JsonNode.DeepEquals(events,live.Events) &&
            JsonNode.DeepEquals(original.Beats,live.Beats),"play","stale shots, takes or gesture timing");
        var animation = play.Show.Animation;
        var names = original.Setup.Actors.Keys().ToHashSet();
        Require(names.SetEquals(art.Keys) && names.SetEquals(animation.Actors.Keys) && names.SetEquals(animation.Silent.Keys),
            "play","inconsistent cast");
        var (_,speaking) = Mouths(events,play.Frames);
        foreach (var (key,track) in art) CheckMouth(key,animation,track,speaking[key]);
        CheckMix(Files.Inside(ctx.Out,"audio","mix.wav"),play.Frames);
        string receipt = Files.Inside(ctx.Out,"prepared.json");
        if (File.Exists(receipt))
            Require(JsonNode.DeepEquals(Files.Load(receipt),Directed.Binding(ctx)),receipt,
                $"mix or direction changed, run gia build {ctx.Episode} prep");
        Frames(checks,play,animation.Row);
        if (checks.Deep || checks.Saved.ContainsKey("direct.readback"))
        {
            int before = checks.Count;
            checks.Frames("direct.readback",0,Math.Max(0,play.Frames-4),
                first => CheckReadback(play,scope ?? throw new Failure("Open the stage for readback checks"),first),1);
            Readbacks = checks.Count-before;
        }
    }
}
