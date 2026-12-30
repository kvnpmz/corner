using System.Text.Json.Nodes;

namespace Gia;

public static partial class Rehearsal
{
    public const int Jump = 25;

    /// Convert one rendered frame to the 180 by 320 Rec.709 measurement grid.
    public static byte[] Luma(byte[] rgb, int width, int height)
    {
        var grid = Sheets.Resize(rgb, width, height, 180, 320, true);
        var y = GC.AllocateUninitializedArray<byte>(180*320);
        for (int i = 0, j = 0; i < y.Length; i++, j += 3)
            y[i] = (byte)(.2126f*grid[j] + .7152f*grid[j+1] + .0722f*grid[j+2] + .5f);
        return y;
    }

    public static double Motion(byte[] previous, byte[] current, bool[] hidden)
    {
        if (previous.Length != current.Length || previous.Length != hidden.Length)
            throw new Failure("Expected matching grids and a caption mask");
        int visible = 0;
        long total = 0;
        for (int i = 0; i < previous.Length; i++)
        {
            if (hidden[i]) continue;
            visible++;
            total += Math.Abs(previous[i] - current[i]);
        }
        return (double)total / visible;
    }

    public static (int First, int End) MotionRange(string spec, int frames, IReadOnlyList<JsonObject> shots)
    {
        int a, b;
        var shot = shots.FirstOrDefault(s => s.S("id") == spec);
        if (shot != null) (a,b) = (shot.I("start"), shot.I("end"));
        else
        {
            var bounds = spec.Split(':');
            if (bounds.Length != 2 || bounds.Any(v => v.Any(c => !char.IsAsciiDigit(c)))
                || !int.TryParse(bounds[0], out a) || !int.TryParse(bounds[1], out b))
                throw Failure.Usage("--motion takes one shot ID or START:END");
        }
        if (a < 0 || b > frames || b-a is < 2 or > 240 || !shots.Any(s => s.I("start") <= a && b <= s.I("end")))
            throw Failure.Usage("choose 2 to 240 consecutive pictures within one shot");
        return (a,b);
    }

    /// Keep six evenly spaced frames and the adjacent pair with the greatest visible change.
    public static (Dictionary<int,byte[]> Strip, JsonObject Row) MotionSample(int first, int end,
        IEnumerable<(int Frame, byte[] Image)> images, int width, int height, Func<int,bool[]> hidden)
    {
        var keep = Enumerable.Range(0, 6).Select(i => first + (int)Math.Round((end-first-1)*i/5d)).ToHashSet();
        Dictionary<int,byte[]> strip = [];
        double peak = -1;
        int at = -1, expected = first;
        byte[]? last = null, prior = null, before = null, after = null;
        bool[]? covered = null;
        foreach (var (f,image) in images)
        {
            if (f != expected++ || f >= end) throw new Failure("Motion needs consecutive frames");
            var y = Luma(image, width, height);
            var mask = hidden(f);
            if (last != null)
            {
                for (int i = 0; i < mask.Length; i++) covered![i] |= mask[i];
                double delta = Motion(last, y, covered!);
                if (delta > peak) (peak,at,before,after) = (delta,f,prior,image);
            }
            if (keep.Contains(f)) strip[f] = image;
            (last,prior,covered) = (y,image,mask);
        }
        if (expected != end || at < 0) throw new Failure("Missing a pair of visible frames for motion");
        strip[at-1] = before!;
        strip[at] = after!;
        return (strip, Data.Object(new { first, end, pair = new[] { at-1,at }, change = peak, limit = Jump, inspect = peak > Jump }));
    }
}
