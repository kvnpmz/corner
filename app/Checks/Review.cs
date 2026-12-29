using System.Globalization;
using System.Text;
using System.Text.Json.Nodes;

namespace Gia;

internal sealed record ReviewScan(byte[][] Images,double[][] Values,List<int[]> Still)
{
    internal byte[] Luma(int f) => Stillness.Luma(Images[f],Stillness.Width,Stillness.Height);

    internal JsonObject Extrema(HashSet<int> cuts)
    {
        int[] frames = [..Enumerable.Range(0,Images.Length).Where(f => !cuts.Contains(f))];
        var map = new JsonObject();
        string[] names = ["mean","contrast","motion","near_black","near_white"];
        for (int col = 0; col < names.Length; col++)
        {
            var pairs = new JsonArray();
            if (frames.Length > 0)
            {
                int low = frames.MinBy(f => Values[f][col]), high = frames.MaxBy(f => Values[f][col]);
                pairs.Add(new JsonArray(low,Values[low][col]));
                pairs.Add(new JsonArray(high,Values[high][col]));
            }
            map[names[col]] = pairs;
        }
        return map;
    }
}

/// Prepare a visual index of the actual encoded picture on the original edit clock.
public static partial class Review
{
    public static string[] Native(Context ctx,string path,IEnumerable<int> frames,string? destination=null,CancellationToken cancel=default)
    {
        string movie = Ratchet.Local(ctx.PathTo(path));
        string folder = MovieCheckInput.Destination(ctx,destination);
        int count = Ratchet.Read(Files.Inside(ctx.Out,"shots.json"))["frames"].Int();
        var results = new List<string>();
        foreach (int frame in frames.Distinct().Order())
        {
            if (frame < 0 || frame >= count) throw new Failure($"Frame {frame} lies outside [0, {count})");
            string file = Files.Inside(folder,$"full_{frame:0000}.png");
            string time = (frame/(double)Sound.Fps).ToString("F9",CultureInfo.InvariantCulture);
            byte[] image = Encode.Invoke("ffmpeg",["-nostdin","-v","error","-xerror","-threads","2","-filter_threads","1",
                "-ss",time,"-protocol_whitelist","file","-i",movie,"-map","0:v:0","-frames:v","1","-abort_on","empty_output",
                "-threads","1","-c:v","png","-f","image2pipe","-"],cancel);
            Directed.Publish(folder,new Dictionary<string,byte[]> { [Path.GetFileName(file)] = image });
            results.Add(file);
        }
        return results.ToArray();
    }

    public static JsonObject Pages(Context ctx,string path,string? destination=null,Action<string>? log=null,CancellationToken cancel=default)
    {
        var input = new MovieCheckInput(ctx,path,false,MovieCheckInput.Destination(ctx,destination),log,cancel);
        return Pages(input,Scan(input));
    }

    /// Exclude captions on both sides of a movement and on every exposure sample.
    internal static ReviewScan Scan(MovieCheckInput input)
    {
        const int w = Stillness.Width, h = Stillness.Height;
        var rows = new double[input.Count][];
        var images = new byte[input.Count][];
        var csv = new StringBuilder("# frame,mean,contrast,motion,near_black,near_white\n");
        var runs = new Stillness.Runs(input.Cuts);
        byte[]? previous = null;
        bool[]? covered = null;
        var scene = new byte[w*h];
        int f = 0;
        foreach (var rgb in Previews.Decode(input.Path,w,input.Count))
        {
            input.Cancel.ThrowIfCancellationRequested();
            images[f] = rgb;
            byte[] y = Stillness.Luma(rgb,w,h);
            bool[] text = input.Track.Hidden(f,h,w);
            runs.Add(f,y,text);
            double motion = previous == null ? 0 : Stillness.Motion(previous,y,Stillness.Union(text,covered)!);
            int n = 0, sum = 0;
            for (int i = 0; i < y.Length; i++)
                if (!text[i]) sum += scene[n++] = y[i];
            if (n == 0) throw new Failure($"Subtitles cover all of frame {f}");
            var (spread,black,white) = Stillness.Exposure(scene.AsSpan(0,n));
            rows[f] = [sum/(double)n,spread,motion,black,white];
            csv.Append(f);
            foreach (double v in rows[f]) csv.Append(',').Append(v.ToString("F6",CultureInfo.InvariantCulture));
            csv.Append('\n');
            previous = y;
            covered = text;
            f++;
        }
        runs.Close(input.Count);
        Files.Write(input.Output("master.csv"),csv.ToString());
        return new(images,rows,runs.Found);
    }
}
