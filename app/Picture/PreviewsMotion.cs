using System.Globalization;
using System.Text.Json.Nodes;

namespace Gia;

/// Screen-space reversals are advice to inspect a movement. Velocity starts again at each cut.
public static partial class PreviewMotion
{
    private const int Width = 270;
    private const float Pixels = 720f/Width;

    public static byte[] Grey(byte[] rgb, int width, int height)
    {
        if (width < 1 || height < 1 || (long)width*height*3 != rgb.Length)
            throw new Failure("Expected an RGB frame");
        int h = (int)Math.Round(height*(double)Width/width);
        if (h <= 8) throw new Failure("frame too short for motion analysis");
        if (h > 64_000_000/Width) throw new Failure("frame too tall for motion analysis");
        var values = GC.AllocateUninitializedArray<float>(width*height);
        for (int i = 0, j = 0; i < values.Length; i++, j += 3)
            values[i] = (rgb[j]*9798+rgb[j+1]*19235+rgb[j+2]*3735+16384)>>15;
        var resized = Art.Size(new PaintMap(width,height,values,1), Width,h);
        return Array.ConvertAll(resized.Data, value => (byte)MathF.Round(value));
    }

    private static int Window(double fps) => fps is >= 1 and <= 240
        ? Math.Max(3,(int)Math.Round(fps/2)) : throw new Failure("invalid shot clock for motion analysis");

    public static JsonArray Scan(string path, IEnumerable<JsonObject> shots, int first, int end, double fps = 30)
    {
        int window = Window(fps);
        var (w,h) = Previews.Dimensions(path);
        using var frames = Previews.Prefix(path,w,h,end-first).Select(frame => Grey(frame,w,h)).GetEnumerator();
        var result = new JsonArray();
        foreach (var shot in shots)
        {
            int a = Math.Max(first,shot.I("start")), b = Math.Min(end,shot.I("end"));
            if (a < b) result.Add(Measure(frames,shot.S("id"),a,b,window));
        }
        return result;
    }

    public static JsonObject Shot(IEnumerable<byte[]> images, string name, int first, int end, double fps = 30)
    {
        using var frames = images.GetEnumerator();
        return Measure(frames,name,first,end,Window(fps));
    }

    private static JsonObject Measure(IEnumerator<byte[]> frames, string name, int first, int end, int window)
    {
        byte[] Next() => frames.MoveNext() ? frames.Current : throw new Failure($"cannot decode motion for {name}");
        var start = Next();
        int height = start.Length/Width;
        if (height <= 8 || end <= first) throw new Failure("frame too short for motion analysis");
        var prev = new Plane(Width,height,start);
        var coarse = height > Side*2 ? prev.Half() : null;
        var grid = new List<(int X,int Y)>();
        for (int y = 8; y < height; y += 16)
            for (int x = 8; x < Width; x += 16) grid.Add((x,y));
        var last = new Shift[grid.Count];
        var speeds = new float[grid.Count];
        var counts = new int[grid.Count];
        var sorted = new int[grid.Count];
        var recent = new bool[window,grid.Count];
        int peak = 0, frame = first;
        int[]? xy = null;
        double travel = 0;
        for (int f = first+1; f < end; f++)
        {
            var next = new Plane(Width,height,Next());
            var small = coarse == null ? null : next.Half();
            int slot = (f-first-1)%window;
            for (int i = 0; i < grid.Count; i++)
            {
                var (x,y) = grid[i];
                Shift estimate = coarse == null ? default : Track(coarse,small!,x/2,y/2,default,false);
                Shift shift = Track(prev,next,x,y,new(estimate.X*2,estimate.Y*2),true);
                var velocity = new Shift(shift.X*Pixels,shift.Y*Pixels);
                float speed = speeds[i] = velocity.Speed, prior = last[i].Speed;
                bool reverse = velocity.Dot(last[i]) < -.6f*speed*prior && MathF.Min(speed,prior) >= 2;
                if (recent[slot,i] != reverse)
                {
                    recent[slot,i] = reverse;
                    counts[i] += reverse ? 1 : -1;
                }
                last[i] = velocity;
            }
            Array.Sort(speeds);
            double rank = (speeds.Length-1)*.9;
            int k = (int)rank;
            travel += speeds[k]+(speeds[k+1]-speeds[k])*(rank-k);
            counts.CopyTo(sorted,0);
            Array.Sort(sorted);
            int score = sorted[(int)((counts.Length-1)*.95)];
            if (score > peak)
            {
                var (x,y) = grid[Array.IndexOf(counts,sorted[^1])];
                (peak,frame) = (score,f-1);
                xy = [(int)MathF.Round(x*Pixels),(int)MathF.Round(y*Pixels)];
            }
            (prev,coarse) = (next,small);
        }
        return Data.Object(new
        {
            shot = name, start = first, end, mean_p90_px = Math.Round(travel/Math.Max(1,end-first-1),2),
            peak_reversals = peak, window_frames = window, peak_frame = frame, xy,
            inspect = peak >= Math.Max(4,Math.Round(.4*window))
        });
    }

    public static string Describe(JsonObject row)
    {
        string position = row.B("inspect") ? " at ["+string.Join(", ",row.A("xy").Select(Data.Int))+"] • inspect" : "";
        string mean = row.N("mean_p90_px").ToString("0.0#",CultureInfo.InvariantCulture);
        return $"{row.S("shot")} • mean p90 {mean} px/frame • p95 {row.I("peak_reversals")} reversals/{row.I("window_frames")}f near {row.I("peak_frame")}{position}";
    }
}
