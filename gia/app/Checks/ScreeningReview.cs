using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Screening
{
    sealed class Pictures : IDisposable
    {
        readonly Queue<Task> jobs = new();

        public Task<T> Start<T>(Func<T> make)
        {
            if (jobs.Count >= Writers) jobs.Dequeue().GetAwaiter().GetResult();
            var job = Task.Run(make);
            jobs.Enqueue(job);
            return job;
        }

        public void Write(Action save) => Start(() => { save(); return true; });

        public void Complete()
        {
            Task.WhenAll(jobs).GetAwaiter().GetResult();
            jobs.Clear();
        }

        public void Dispose()
        {
            foreach (var task in jobs)
                try { task.GetAwaiter().GetResult(); }
                catch (Exception) when (task.IsFaulted || task.IsCanceled) {}
        }
    }

    /// Read the full encoded movie once, comparing live renders, mouths, eyes, subtitles and the checked early cut.
    public static JsonObject Review(Play play,string movie,float[] audio,CancellationToken cancel = default)
    {
        var ctx = play.Context;
        string dest = Files.Inside(ctx.Out,"checks");
        string sha = Files.Sha(movie);
        var render = Files.Load(Files.Inside(dest,"render.json")).Obj();
        var checks = Files.Load(Files.Inside(dest,"checks.json")).Obj();
        Require(render.S("movie") == sha && checks.S("sha256") == sha && checks.S("status") == "pass" &&
            checks.S("full_decode") == "pass" && checks.I("frames") == play.Frames && render.I("msaa") == 4 &&
            render.I("width") == 720 && render.I("internalWidth") == 720 && render.S("preset") == Presets.Preset(ctx,"candidate"),
            movie,"restore a checked full-size render");
        var (draft,length,compared) = Workprint(play);
        int fast = checks.O("noncut_extrema_frame_value").A("motion")[1].Arr()[0].Int();
        var edges = play.Shots.SelectMany(s => new[] {s.I("start"),s.I("end")-1}).ToHashSet();
        int[][] still = [..Ranges(checks),..Repeated(checks).Select(f => new[] {f-1,f+1})];
        var probes = still.SelectMany(range => Stillness.Moments(range[0],range[1])).ToHashSet();
        HashSet<int> refs = [0,play.Frames-1,fast,..play.Shots.Select(s => s.I("start")),
            ..play.Checks.A("match").Select(Data.Int),..probes];
        var hidden = play.Checks.O("hidden");
        var principals = play.Checks.O("principal");
        var ids = play.Shots.Select(s => s.S("id")).ToHashSet();
        Require(hidden.Keys().Concat(principals.Keys()).All(ids.Contains) && hidden.All(p => !string.IsNullOrWhiteSpace(p.Value.Str())),
            "shots","identify hidden faces and give reasons");

        var traces = play.Show.Plan.Events.Select(Data.Obj).ToDictionary(e => e.S("id"),_ => new List<Trace>());
        var track = Subtitles.Load(ctx.Out);
        Dictionary<int,double> letters = [];
        HashSet<string> behind = [];
        Dictionary<int,JsonObject> matched = [];
        Dictionary<string,List<EyeSample>> samples = [];
        Dictionary<int,byte[]> seen = [], fresh = [];
        Dictionary<string,string> watched = [];
        List<Patch> mouths = [], pairs = [], comparison = [], sequence = [];
        var rms = Rms(audio,play.Frames);
        string detail = Files.Inside(ctx.Out,"work","detail");
        Directory.CreateDirectory(detail);
        var face = Faces(play);
        var speech = new Mouths(play,track,face);
        var sights = Sightlines(play,face);
        using var stage = new Renderer(play,720,4,portable:Parts.Painter(ctx).Portable);
        using var writers = new Pictures();
        var before = writers.Start(() =>
        {
            List<Patch> images = [];
            foreach (var (f,image) in Previews.Decode(draft,360,length).Index())
            {
                cancel.ThrowIfCancellationRequested();
                if (compared.Contains(f)) images.Add(Beside(image,360));
            }
            return images;
        });
        foreach (var (f,image) in Previews.Decode(movie,720,play.Frames).Index())
        {
            cancel.ThrowIfCancellationRequested();
            var shot = play.Cut[f];
            var lens = play.Show.Cameras[f];
            string key = shot.S("id");
            if (f == shot.I("start")) sequence = [];
            sequence.Add(Reduce(image));
            if (f == shot.I("end")-1)
            {
                var filmstrip = sequence;
                writers.Write(() => Panel(filmstrip,dest,$"sequence-{key}.jpg",144,256));
            }
            if (compared.Contains(f)) comparison.Add(Beside(image,720));
            if (refs.Contains(f) || edges.Contains(f) || Math.Abs(f-fast) <= 1)
                writers.Write(() => WritePicture(detail,$"full_{f:D4}.png",Sheets.Plain(image,720,1280).Png));
            track.Lettering(f,image,letters);
            if (refs.Contains(f))
            {
                var live = stage.Render(play.Prepare(f));
                if (probes.Contains(f))
                {
                    seen[f] = Stillness.Luma(image,720,1280);
                    fresh[f] = Stillness.Luma(live,720,1280);
                }
                matched[f] = Matched(f,image,track.Burn(live,720,f));
            }
            if (hidden.ContainsKey(key)) continue;
            var cast = shot.A("visible").Strings();
            string? who = principals[key]?.Str() ?? (cast.Length == 1 ? cast[0] : null);
            if (!string.IsNullOrEmpty(who))
            {
                Require(cast.Contains(who),key,"principal not visible");
                watched[key] = who;
                var main = face(who,f);
                if (Eyes.Sockets(lens,main).Any(box => track.Covers(f,box))) behind.Add(key);
                else
                {
                    var (patch,row) = Eyes.Measure(image,lens,main,f);
                    if (!samples.TryGetValue(key,out var group)) samples[key] = group = [];
                    group.Add(row);
                    if (f%4 == 0 || refs.Contains(f)) pairs.Add(new(patch,160,44));
                }
            }
            foreach (var (line,box,talk) in speech.At(f))
            {
                var (crop,dark) = Mouth(image,box);
                mouths.Add(crop);
                traces[line].Add(new(f,talk,rms[f],dark));
            }
        }
        Require(refs.SetEquals(matched.Keys),"matched","missing reference frames");
        Require(letters.Count == track.Cues.Count,"subtitles","missing in the movie");
        var stood = Moving(f => play.Cut[f].S("id"),track,still,seen,fresh);
        var earlier = before.GetAwaiter().GetResult();
        Require(earlier.Count == comparison.Count,"workprint","missing comparison frame");
        var pictures = earlier.Zip(comparison).SelectMany(p => new[] {p.First,p.Second}).ToArray();
        Panel(pictures,dest,"workprint-look.jpg",270,480,4);
        Panel(mouths,dest,"mouths.jpg",132,68);
        Panel(pairs,dest,"eye-pairs.png",160,46,6);
        writers.Complete();
        stage.Scope.Check("screening the finished movie");
        var reports = new JsonObject
        {
            ["performance"] = SpeechReport(play,speech,traces),
            ["eyes"] = EyesReport(play,samples,behind,watched),
            ["subtitles"] = Object(new { cues = track.Cues.Select((c,i) => new
                {start = c.Start,end = c.End,text = c.Text,box = c.Box.Bounds,contrast = Math.Round(letters[i],1)}) }),
            ["matched"] = Object(new {frames = matched,fastest = fast,edges = edges.Order(),still = stood}),
            ["sightlines"] = Object(new {samples = sights,unit = "degrees"})
        };
        if (Eyes.Custom(play,"review"))
        {
            var plan = play.Show.Plan;
            var answer = play.Staging.Call("house.drawing","story","review",plan.Board,plan.Beats,plan.Events,movie,reports);
            if (answer.IsString()) throw new Failure($"checks.review: {answer.Str()}");
            if (answer != null) Require(answer.Bool(),"checks.review","review failed");
        }
        cancel.ThrowIfCancellationRequested();
        Require(Files.Sha(movie) == sha,movie,"movie changed during review");
        foreach (var (_,report) in reports) report.Obj()["sha256"] = sha;
        Directed.Publish(dest,reports.ToDictionary(p => p.Key+".json",p => Directed.Encode(p.Value!)));
        return reports;
    }
}
