using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Eyes
{
    /// Read each shot through the delivery codec. Keep only one shot's source images at a time.
    public static JsonArray Samples(Play play, SubtitleTrack track,
        IReadOnlyDictionary<int,(string Shot,string Actor)> owner,
        Func<int[],IEnumerable<(int Frame,byte[] Image)>> draw, bool flaggedOnly = false)
    {
        var results = new Dictionary<string,JsonObject>();
        var rows = new Dictionary<string,List<EyeSample>>();
        var frames = new List<int>();
        string? Problem(string key, List<EyeSample> samples)
        {
            try
            {
                Stats(play,new Dictionary<string,List<EyeSample>> { [key] = samples },false);
                return null;
            }
            catch (Failure e)
            {
                string reason = e.Message.StartsWith(key+": ",StringComparison.Ordinal) ? e.Message[(key.Length+2)..] : e.Message;
                return reason == "" ? "check eye colour" : reason;
            }
        }
        IEnumerable<byte[]> Pictures()
        {
            int[] wanted = [..owner.Keys];
            using var source = draw(wanted).GetEnumerator();
            for (int i = 0; i < wanted.Length;)
            {
                var (shot,actor) = owner[wanted[i]];
                var raw = new List<EyeSample>();
                var group = new List<(int Frame,byte[] Image)>();
                while (i < wanted.Length && owner[wanted[i]] == (shot,actor))
                {
                    int f = wanted[i++];
                    Require(source.MoveNext(),"eyes",$"missing frame {f}");
                    var (number,rgb) = source.Current;
                    Require(number == f,"eyes",$"received frame {number}, expected {f}");
                    raw.Add(Measure(rgb,play.Show.Cameras[f],Face(play,actor,f),f).Sample);
                    group.Add((f,rgb));
                }
                var reason = Problem(shot,raw);
                if (flaggedOnly && reason == null) continue;
                results[shot] = new JsonObject { ["shot"] = shot, ["actor"] = actor, ["raw"] = reason,
                    ["frames"] = new JsonArray(), ["covered"] = new JsonArray() };
                rows[shot] = [];
                foreach (var (frame,image) in group)
                {
                    frames.Add(frame);
                    yield return track.Burn(image,720,frame);
                }
            }
            Require(!source.MoveNext(),"eyes","unexpected extra frame");
        }
        using var pictures = Pictures().GetEnumerator();
        if (!pictures.MoveNext()) return [];
        IEnumerable<byte[]> All()
        {
            do { yield return pictures.Current; } while (pictures.MoveNext());
        }
        var ctx = play.Context;
        string path = ctx.PathTo(".build","tmp","eyes-"+Guid.NewGuid().ToString("N")+".mp4");
        try
        {
            Encode.Sample(ctx,All(),path);
            int i = 0;
            foreach (var image in Previews.Decode(path,720,frames.Count))
            {
                int f = frames[i++];
                var (key,actor) = owner[f];
                var lens = play.Show.Cameras[f];
                var face = Face(play,actor,f);
                if (Sockets(lens,face).Any(box => track.Covers(f,box)))
                {
                    results[key].A("covered").Add(f);
                    continue;
                }
                results[key].A("frames").Add(f);
                rows[key].Add(Measure(image,lens,face,f).Sample);
            }
        }
        finally { File.Delete(path); }
        var report = new JsonArray();
        foreach (var (key,result) in results)
        {
            var samples = rows[key];
            string? warning = Problem(key,samples);
            if (result.A("covered").Count > 0 && samples.Count < 6)
                warning ??= "fewer than six sampled frames clear of subtitles";
            result["warning"] = warning;
            result["redPerEye"] = samples.Count == 0 ? null :
                new JsonArray(Quantile(samples.Select(s => (double)s.Left)),Quantile(samples.Select(s => (double)s.Right)));
            report.Add(result);
        }
        return report;
    }

    public static JsonObject Recheck(Context ctx, string spec)
    {
        var (show,current) = Rehearsal.Scene(ctx);
        using var play = new Play(ctx,show);
        var track = new SubtitleTrack(show.Captions,show.Plan.Board.A("shots"));
        var shots = play.Shots.ToDictionary(shot => shot.S("id"));
        var hidden = Keys(play.Checks,"hidden");
        var owner = new Dictionary<int,(string Shot,string Actor)>();
        foreach (string key in spec.Split(',').Distinct())
        {
            if (!shots.TryGetValue(key,out var shot) || hidden.Contains(key))
                throw Failure.Usage($"{key}: choose a visible shot ID");
            var (actor,frames) = Opened(play,shot);
            if (actor == null) throw Failure.Usage($"{key}: name the principal actor in checks.principal");
            foreach (int f in frames) owner[f] = (key,actor);
        }
        var rows = Samples(play,track,owner,frames => Movie.Studio(ctx,show,frames,720,4));
        return new JsonObject { ["current"] = current, ["rows"] = rows };
    }
}
