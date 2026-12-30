using CsCheck;
using System.Text.Json.Nodes;

namespace Gia;

public static partial class VideoCheck
{
    /// Compare the edit and sample clock used by the renderer with the prepared performance.
    public static void Match(JsonObject live,JsonArray events,JsonObject prepared,JsonArray recorded)
    {
        ValidateBoard(live,events);
        ValidateBoard(prepared,recorded);
        var n = live.I("frames");
        static IEnumerable<(string,int,int)> Spans(JsonObject board) =>
            board.A("shots").Select(Data.Obj).Select(s => (s.S("id"),s.I("start"),s.I("end")));
        Guard(n == prepared.I("frames") && Spans(live).SequenceEqual(Spans(prepared)),
            "renderer disagrees with prepared edit");
        int fps = live.I("fps",30), rate = live.I("rate",48000);
        Guard(prepared.I("fps",30) == fps,"renderer disagrees with prepared fps");
        Guard(prepared.I("rate",48000) == rate,"renderer disagrees with prepared rate");
        IEnumerable<(string,string,int,int,int?,int)> Timings(JsonArray rows) =>
            rows.Select(Data.Obj).Select(e => (e.S("id"),e.S("speaker"),e.I("start"),e.I("end"),
                e["samples"]?.Int(),e.I("startSample",Window(e.I("start"),fps,rate,true).Low)));
        Guard(Timings(events).SequenceEqual(Timings(recorded)),"renderer disagrees with prepared performances");
    }

    static void EditProperties(JsonObject board,JsonArray events,Func<JsonArray,JsonObject> compose,
        ProbeCases checks,SceneChecks timeline,CancellationToken cancel)
    {
        Guard(JsonNode.DeepEquals(compose(events),board),"stale shots.json, prepare the edit again");
        if (events.Count < 2) return;
        var sample = Gen.Select(Gen.Int[1,events.Count-1],Gen.Int[0,5])
            .Select(pair => (JsonNode)Data.Object(new { index=pair.Item1,delay=pair.Item2 }));
        checks.Property("edit.gap",sample,value =>
        {
            cancel.ThrowIfCancellationRequested();
            var shifted = events.DeepClone().AsArray();
            int index = value["index"].Int(), delta = value["delay"].Int();
            Guard(index >= 1 && index < shifted.Count && delta is >= 0 and <= 5,"gap case outside edit");
            for (int i=index; i<shifted.Count; i++) Retime(shifted[i].Obj(),delta,board.I("fps",30),board.I("rate",48000));
            timeline.Gap(compose,shifted);
        });
    }

    static void SceneProperties(Play play,ProbeCases checks)
    {
        int n = play.Frames;
        Guard(play.Cut.Length == n,$"cut length={play.Cut.Length} expected={n}");
        foreach (var s in play.Shots)
            for (int f=s.I("start"); f<s.I("end"); f++)
                Guard(play.Cut[f].S("id") == s.S("id"),$"cut disagrees with shot={s.S("id")} frame={f}");
        var lenses = play.Show.Cameras;
        Guard(lenses.Length == n,"incomplete lenses");
        for (int f=0; f<n; f++)
        {
            var lens = lenses[f];
            Guard(lens.Eye.IsFinite && lens.Aim.IsFinite && lens.Fov is > 0 and < 180 &&
                (lens.Eye-lens.Aim).Length > 1e-6,$"invalid camera frame={f}");
        }
        var curves = play.Show.Animation;
        foreach (var (who,track) in curves.Actors)
            Guard(track.Length == n && track.All(row => row.Length == curves.Columns.Length && row.All(double.IsFinite)),
                $"actor={who} invalid curves");
        checks.Frames("scene.frame",0,n-1,f =>
        {
            Guard((uint)f < n && lenses[f].Shot == play.Cut[f].S("id"),$"invalid shot frame={f}");
            foreach (var (who,track) in curves.Actors)
            {
                var values = curves.Row(who,f);
                for (int i=0; i<values.Length; i++)
                {
                    double expected = i == curves.Slots["jaw"] && curves.Silent[who][f] != 0 ? curves.Silent[who][f] : track[f][i];
                    Guard(Math.Abs(values[i]-expected) <= 1e-6,$"actor={who} changed control={curves.Columns[i]} frame={f}");
                }
            }
        });
    }

    /// Measure Pillow's integer grayscale spread and identify pictures with a single colour.
    public static (bool Solid,double Spread) Contrast(byte[] rgb)
    {
        Guard(rgb.Length > 0 && rgb.Length%3 == 0,"expected RGB pixels");
        long sum=0, squares=0;
        bool solid = true;
        for (int i=0; i<rgb.Length; i+=3)
        {
            int r = rgb[i], g = rgb[i+1], b = rgb[i+2];
            int luma = (19595*r+38470*g+7471*b+32768)>>16;
            sum += luma;
            squares += luma*luma;
            solid &= r == rgb[0] && g == rgb[1] && b == rgb[2];
        }
        double count = rgb.Length/3;
        return (solid,Math.Sqrt(Math.Max(0,(squares-sum*(double)sum/count)/count)));
    }

    static string RenderProbes(VideoOptions options,Play play,VideoRules rules,ProbeCases checks,Renderer scope,CancellationToken cancel)
    {
        var frames = new SortedSet<int>();
        if (!checks.Replay)
        {
            frames.UnionWith(options.Frames ?? []);
            foreach (var s in play.Shots)
            {
                int a = s.I("start"), b = s.I("end");
                frames.UnionWith([a,b-1]);
                if (checks.Deep) frames.Add((a+b)/2);
            }
            frames.UnionWith(rules.Frames());
        }
        if (checks.Saved["render"] is { } saved)
            frames.Add(checks.Boundary.GetValueOrDefault("render",saved.Int()));
        var rendered = new HashSet<int>();
        var review = new SortedSet<int>();
        var risks = new SortedDictionary<int,string>();
        var track = Subtitles.Load(play.Context.Out);
        void Legal(int f) => Guard((uint)f < play.Frames,$"invalid probe frame={f} frames={play.Frames}");
        foreach (int f in frames) Legal(f);
        void Probe(int frame)
        {
            cancel.ThrowIfCancellationRequested();
            Legal(frame);
            string shot = play.Cut[frame].S("id");
            try
            {
                var rgb = scope.Render(SceneChecks.Geometry(play,frame));
                scope.Scope.Check("render");
                Guard(rgb.Length == Width*Height*3,$"image size={rgb.Length}");
                string? risk = SceneChecks.Exposure(track,frame,rgb);
                if (risk != null) risks[frame] = $"{shot} frame={frame} {risk}";
                var (solid,spread) = Contrast(rgb);
                if (solid) Guard(rules.AllowSolid(frame),$"solid frame rgb=({rgb[0]}, {rgb[1]}, {rgb[2]})");
                else if (spread <= 12) review.Add(frame);
                rules.Picture(frame,Width,Height,rgb);
                rendered.Add(frame);
            }
            catch (Exception e) when (e is not OperationCanceledException)
            {
                throw new Failure($"shot={shot} frame={frame} {e.GetType().Name} {e.Message}");
            }
        }
        checks.Frames("render.frame",0,play.Frames-1,Probe,6);
        foreach (int f in frames.Except(rendered))
        {
            try { Probe(f); }
            catch (Exception e) when (e is not OperationCanceledException)
            {
                if (f != checks.Boundary.GetValueOrDefault("render",-1)) checks.Save("render",f);
                throw;
            }
        }
        string summary = $"frames={rendered.Count}";
        if (review.Count > 0) summary += $" low_contrast={review.Count} inspect={string.Join(",",review.Take(8))}";
        if (risks.Count > 0) summary += " suspect_exposure " + string.Join(", ",risks.Values.Take(8));
        return summary;
    }

    static (string Summary,string[] Device) Preflight(Context ctx,VideoOptions options,string folder,CancellationToken cancel)
    {
        var checks = new ProbeCases(Files.Inside(folder,"failures.json"),options.Deep,options.Replay);
        var show = Directed.Load(ctx);
        var timeline = new SceneChecks(ctx,show);
        timeline.Generated(checks,options.Timing);
        var plan = show.Plan;
        JsonObject Compose(JsonArray shifted) =>
            Directions.Resolve(plan.Setup.Scene,shifted,plan.Setup.House,plan.Columns).Board;
        JsonObject saved = Files.Load(Files.Inside(ctx.Out,"shots.json")).Obj();
        JsonArray events = Files.Load(Files.Inside(ctx.Out,"performance.json")).Arr();
        Match(plan.Board,plan.Events,saved,events);
        EditProperties(saved,events,Compose,checks,timeline,cancel);
        cancel.ThrowIfCancellationRequested();
        using var play = new Play(ctx,show);
        using var scope = new Renderer(play,Width,0,portable:Parts.Painter(ctx).Portable);
        scope.Scope.Check("setup");
        checks.FitFrames(play.Frames);
        if (!checks.Deep && !checks.Replay) PoseChecks.RandomAccess(play,scope);
        SceneProperties(play,checks);
        var rules = new VideoRules(play);
        int added = rules.Register(checks,Compose);
        string frames = RenderProbes(options,play,rules,checks,scope,cancel);
        timeline.Playback(checks,play,scope);
        checks.Complete();
        string result = (options.Replay ? "replay " : "")+$"shots={play.Shots.Length} examples={checks.Count} {frames}";
        foreach (var (name,f) in checks.Boundary) result += $" saved-{name}={checks.Saved[name]}->{f}";
        if (added > 0) result += $" constraints={added}";
        return (result+timeline.Summary(),scope.Scope.Graphics);
    }

    /// Run scene probes and remember a pass only when the inputs still have their original hashes.
    public static string Run(Context ctx,VideoOptions options,CancellationToken cancel=default)
    {
        if (options.Replay && options.Deep) throw Failure.Usage("Choose either --replay or --deep");
        string folder = Folder(ctx);
        string passed = Files.Inside(folder,options.Deep ? "pass-deep.json" : "pass.json");
        try
        {
            cancel.ThrowIfCancellationRequested();
            var extra = Dependencies(ctx);
            string key = Fingerprint(ctx,options,extra);
            if (Cached(options,passed,key) is { } hit) return "cached "+hit;
            if (File.Exists(passed)) File.Delete(passed);
            var (summary,device) = Preflight(ctx,options,folder,cancel);
            cancel.ThrowIfCancellationRequested();
            if (!options.Replay)
            {
                Guard(Fingerprint(ctx,options,Dependencies(ctx)) == key,"inputs changed during preflight, retry");
                if ((options.VerifyInputs || Environment.GetEnvironmentVariable("GIA_VERIFY_INPUTS") == "1") &&
                    File.Exists(Files.Inside(ctx.Film,"checks.lua")))
                    Files.Save(Files.Inside(ctx.Out,"checks","video-"+(options.Deep ? "deep" : "normal")+"-inputs.json"),extra);
                Remember(passed,key,extra,device,summary);
            }
            return summary;
        }
        catch
        {
            if (File.Exists(passed)) File.Delete(passed);
            throw;
        }
    }
}
