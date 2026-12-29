using System.Text.Json.Nodes;

namespace Gia;

public static partial class MovieCheck
{
    static string See(int episode,string frames,string? draft) =>
        $"See gia review {episode} --frames {frames} --sheet" + (draft == null ? "" : $" --movie {draft}");

    static string Range(int first,int end) => $"{first}:{end}:{Math.Max(1,(end-first+11)/12)}";

    /// Give the filmmaker the frames on both sides of an unexpected jump or the range of a failed hold.
    public static string Pictured(int episode,int count,string key,JsonArray found,string? draft=null)
    {
        string why = key switch
        {
            "suspect_exposure" => "the picture is almost flat, or mostly crushed to black or white",
            "unexpected_duplicates" => "the camera is directed to move and the picture repeats the frame before",
            "near_freeze_ranges" => "the camera is directed to move and the picture never changes",
            "large_changes" => "the picture jumps inside a shot",
            _ => throw new Failure($"Unknown picture measurement {key}")
        };
        int[][] runs;
        string look;
        if (key == "near_freeze_ranges")
        {
            runs = found.Select(row => row.Arr().Select(Data.Int).ToArray()).ToArray();
            look = Range(runs[0][0],runs[0][1]);
        }
        else
        {
            int[] frames = found.Select(Data.Int).ToArray();
            var mask = new bool[count+1];
            foreach (int f in frames) mask[f] = true;
            runs = Spans(mask);
            look = key == "suspect_exposure" ? Range(runs[0][0],runs[0][1]) :
                string.Join(',',frames.Take(6).SelectMany(f => new[] { f-1,f }).Where(f => f >= 0).Distinct().Order());
        }
        string shown = string.Join(", ",runs.Take(4).Select(r => r[1]-r[0] > 1 ? $"{r[0]} to {r[1]-1}" : $"{r[0]}"));
        string more = runs.Length > 4 ? $" and {runs.Length-4} more places" : "";
        return $"{why}, frames {shown}{more}. {See(episode,look,draft)}";
    }

    internal static JsonObject Picture(MovieCheckInput input,ReviewScan scan,string[] hashes)
    {
        int[] frames = [..Enumerable.Range(0,input.Count)];
        int[] body = [..frames.Where(f => !input.Cuts.Contains(f))];
        var data = scan.Values;
        int[] duplicates = [..frames.Where(f => f > 0 && hashes[f-1] == hashes[f])];
        var (frozen,repeats,unexplained) = Stillness.Quiet(input.Board,input.Cameras,input.Track,scan.Still,scan.Luma,duplicates);
        foreach (var row in unexplained.Select(Data.Obj))
        {
            int a = row.I("start"), b = row.I("end");
            string see = See(input.Context.Episode!.Value,Range(a,b),input.Draft ? input.Name : null);
            input.Log($"WARN {row.S("shot")} stands still for {(b-a)/(double)Sound.Fps:F1} s, frames {a} to {b}. " +
                      $"If that is meant, give the shot a \"hold\" reason. {see}");
        }
        return Data.Object(new
        {
            luma_measurement = "180x320 RGB downsample, Rec.709 coefficients, every frame, subtitles left out",
            duplicate_test = "Adjacent Murmur3 hashes of full decoded YUV frames",
            noncut_extrema_frame_value = scan.Extrema(input.Cuts),
            min_std_any_frame = data.Min(v => v[1]),darkest = frames.MinBy(f => data[f][0]),brightest = frames.MaxBy(f => data[f][0]),
            suspect_exposure = frames.Where(f => Stillness.Suspect(data[f][1],data[f][3],data[f][4])),
            large_changes = body.Where(f => data[f][2] > Stillness.Jump),
            intentional_holds = input.Shots.Where(s => s["hold"] is JsonObject { Count: > 0 })
                .Select(s => s.O("hold").Merge(new() { ["shot"] = s.S("id") })),
            duplicate_frames = duplicates, unexpected_duplicates = repeats,
            zero_motion_noncut_frames = body.Count(f => data[f][2] == 0),still_ranges = scan.Still,
            undeclared_stills = unexplained,near_freeze_ranges = frozen
        });
    }
}
