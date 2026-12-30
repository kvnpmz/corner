using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Screening
{
    public const double Strange = 12;

    /// Pick exact repeats outside long still runs, spaced evenly when there are more than 24.
    public static int[] Repeated(JsonObject checks, int most = 24)
    {
        int[][] still = Ranges(checks);
        int[] loose = checks.A("duplicate_frames").Select(Data.Int).Where(f => !still.Any(r => r[0] < f && f < r[1])).ToArray();
        return loose.Length <= most ? loose : Enumerable.Range(0,most).Select(i => loose[(int)Batch.At(i,most,0,loose.Length-1)]).ToArray();
    }

    static int[][] Ranges(JsonObject checks) => checks.A("still_ranges").Select(row => row.Arr().Select(Data.Int).ToArray()).ToArray();

    /// Compare a still stretch with fresh renders, even when the director declared a hold.
    public static JsonArray Moving(Func<int,string> shot, SubtitleTrack track, IEnumerable<int[]> still,
        IReadOnlyDictionary<int,byte[]> seen, IReadOnlyDictionary<int,byte[]> fresh)
    {
        var result = new JsonArray();
        foreach (int[] range in still)
        {
            int a = range[0], b = range[1];
            int[] frames = Stillness.Moments(a,b);
            var first = track.Hidden(a,Stillness.Height,Stillness.Width);
            double peak = 0;
            foreach (int f in frames.Skip(1))
            {
                var text = track.Hidden(f,Stillness.Height,Stillness.Width);
                for (int i = 0; i < text.Length; i++) text[i] |= first[i];
                double? missed = Stillness.Lost((fresh[a],fresh[f]),(seen[a],seen[f]),text);
                Require(missed == null,$"frames {a} to {f}",$"the scene moves in shot {shot(a)} and the movie stands still, render it again");
                peak = Math.Max(peak,Stillness.Change(fresh[a],fresh[f],text).Max());
            }
            result.Add(Object(new { shot = shot(a),start = a,end = b,compared = frames,sceneChange = Math.Round(peak,2) }));
        }
        return result;
    }

    /// Refuse a local mark that a scene with its subtitles did not draw.
    public static double Drawn(int f, byte[] image, byte[] live)
    {
        var change = Stillness.Change(Stillness.Luma(image,720,1280),Stillness.Luma(live,720,1280));
        double worst = change.Max();
        if (worst < Strange) return worst;
        int square = System.Array.IndexOf(change,worst);
        int columns = Stillness.Width / Stillness.Square;
        throw new Failure($"frame {f}: the movie shows something near x {square%columns*40+20}, y {square/columns*40+20} that the scene does not draw");
    }

    /// Use a one-byte histogram to measure the same linear percentile as the RGB array.
    public static JsonObject Matched(int frame, byte[] image, byte[] live)
    {
        Require(image.Length == 720*1280*3 && image.Length == live.Length,$"frame {frame}","supply two full-size pictures");
        Span<int> histogram = stackalloc int[256];
        histogram.Clear();
        long sum = 0;
        for (int i = 0; i < image.Length; i++)
        {
            int d = Math.Abs(image[i]-live[i]);
            histogram[d]++;
            sum += d;
        }
        int k = 0, cumulative = histogram[0];
        double rank = (image.Length-1)*.99;
        while (cumulative <= (int)rank) cumulative += histogram[++k];
        int low = k;
        while (cumulative <= (int)Math.Ceiling(rank)) cumulative += histogram[++k];
        double p99 = low + (k-low)*(rank-(int)rank);
        double meanRGB = sum/(double)image.Length;
        double local = Math.Round(Drawn(frame,image,live),2);
        Require(meanRGB < 5,$"frame {frame}","live reference differs from encode");
        return Object(new {meanRGB,p99,local});
    }

    /// Verify the early cut before selecting up to eight positions on the common timeline.
    public static (string Movie,int Length,HashSet<int> Compared) Workprint(Play play)
    {
        var early = Cut.At(play.Context,"workprint");
        var data = Files.Load(early.FileAt("checks/checks.json")).Obj();
        Require(data.S("sha256") == Files.Sha(early.MoviePath) && data.S("status") == "pass" &&
            data.S("full_decode") == "pass" && data.I("frames") > 0,early.MoviePath,"restore checked early cut");
        int length = data.I("frames"), n = Math.Min(play.Frames,length);
        return (early.MoviePath,length,Enumerable.Range(0,8).Select(i => (int)Batch.At(i,8,0,n-1)).ToHashSet());
    }
}
