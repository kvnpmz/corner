using System.Globalization;
using System.Text.Json.Nodes;

namespace Gia;

/// Frame selectors shared by live rehearsals and encoded movies.
public static class Selections
{
    public const int Most = 16;
    public const int Gap = 2;
    public static readonly (int Width, int Height) Box = (720, 1280);
    public static readonly (int Width, int Height) Wide = (1440, 2560);

    public static Dictionary<string, (int Start, int End)> Names(ScenePlan plan)
    {
        var result = plan.Board.A("shots").Select(Data.Obj)
            .ToDictionary(s => s.S("id"), s => (s.I("start"), s.I("end")), StringComparer.Ordinal);
        foreach (var (key, beat) in plan.Beats) result.TryAdd(key, (beat.Obj().I("start"), beat.Obj().I("end")));
        return result;
    }

    /// Split the selector by commas, sampling the first, middle and last frame of each named span.
    public static int[] Choose(string spec, int count, IReadOnlyDictionary<string, (int Start, int End)>? named = null)
    {
        var chosen = new SortedSet<int>();
        foreach (string part in spec.Split(',', StringSplitOptions.TrimEntries))
        {
            if (named != null && named.TryGetValue(part, out var span))
            {
                chosen.Add(span.Start);
                chosen.Add((int)(((long)span.Start + span.End) / 2));
                chosen.Add(span.End - 1);
                continue;
            }
            var parts = part.Split(':');
            var numbers = new int[parts.Length];
            for (int i = 0; i < parts.Length; i++)
            {
                if (int.TryParse(parts[i], CultureInfo.InvariantCulture, out numbers[i])) continue;
                string ids = named?.Count > 0 ? " or an ID such as " + string.Join(", ", named.Keys.Take(6)) : "";
                throw Failure.Usage($"'{part}': expected a frame, START:END[:STEP]{ids}");
            }
            if (numbers.Length == 1)
            {
                chosen.Add(numbers[0]);
                continue;
            }
            int step = numbers.Length == 3 ? numbers[2] : 1;
            if (numbers.Length > 3 || numbers[0] < 0 || numbers[0] >= numbers[1] || numbers[1] > count || step <= 0)
                throw Failure.Usage("expected START:END[:STEP] within the film, positive step");
            for (long frame = numbers[0]; frame < numbers[1]; frame += step) chosen.Add((int)frame);
        }
        if (chosen.Min < 0 || chosen.Max >= count) throw Failure.Usage($"frame outside 0..{count-1}");
        return [..chosen];
    }

    public static (int X, int Y, int W, int H) Region(string spec, int width, int height)
    {
        var parts = spec.Split(',');
        if (parts.Length != 4 || !int.TryParse(parts[0], out int x) || !int.TryParse(parts[1], out int y)
            || !int.TryParse(parts[2], out int w) || !int.TryParse(parts[3], out int h))
            throw Failure.Usage("expected --crop X,Y,W,H in whole pixels");
        if (x < 0 || y < 0 || w < 1 || h < 1 || x > width-w || y > height-h)
            throw Failure.Usage($"the crop must lie inside the {width}x{height} picture");
        return (x, y, w, h);
    }

    /// Fit the largest possible cells, keeping each group on one row and breaking ties in favour of more columns.
    public static (int Columns, int Width, int Height) Layout(int count, int width, int height, bool wide = false, int group = 1)
    {
        if (count < 1 || group < 1 || group > count || width < 1 || height < 1)
            throw Failure.Usage("choose a positive picture size and at least one group of pictures");
        var (across, down) = wide ? Wide : Box;
        int columns = 0;
        double best = 0;
        for (int n = group; n <= count; n += group)
        {
            int rows = (count - 1) / n + 1;
            double scale = Math.Min((double)across / n / width, (double)down / rows / height);
            scale = Math.Min(scale, (width, height) == Box ? 1 : 2);
            if (Math.Round(scale, 6) < Math.Round(best, 6)) continue;
            columns = n;
            best = scale;
        }
        return (columns, Math.Max(1, (int)(width * best)), Math.Max(1, (int)(height * best)));
    }

    /// Sample every caption over each shot and both sides of the adjacent cuts.
    public static int[] CaptionFrames(ScenePlan plan, string spec, SubtitleTrack track)
    {
        var shots = plan.Board.A("shots").Select(Data.Obj).ToDictionary(s => s.S("id"));
        var selected = new SortedSet<int>();
        foreach (var key in spec.Split(','))
        {
            if (!shots.TryGetValue(key, out var shot)) throw Failure.Usage($"{key}: --captions needs shot IDs");
            int start = shot.I("start"), end = shot.I("end");
            selected.UnionWith([Math.Max(0, start - 1), start, end - 1, Math.Min(plan.Frames - 1, end)]);
            foreach (var cue in track.Cues)
            {
                int a = Math.Max(cue.Start, start), b = Math.Min(cue.End, end);
                if (a < b) selected.UnionWith([a, (a+b)/2, b-1]);
            }
        }
        return [..selected];
    }
}
