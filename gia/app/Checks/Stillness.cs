using System.Text.Json.Nodes;
using static System.Math;

namespace Gia;

/// Compare the busiest small square of picture independently of subtitles and declared holds.
public static class Stillness
{
    public const int Width = 180, Height = 320, Square = 10, Shortest = 10, Noticeable = 30, Jump = 25;
    public const double Visible = 2;
    const int Columns = Width / Square, Rows = Height / Square;

    public static byte[] Luma(byte[] rgb, int width, int height) => Rehearsal.Luma(rgb, width, height);

    public static double Motion(byte[] previous, byte[] current, bool[] hidden) => Rehearsal.Motion(previous, current, hidden);

    /// Measure exposure on the part of the picture outside the caption boxes.
    public static (double Spread, double Black, double White) Exposure(ReadOnlySpan<byte> scene)
    {
        long sum = 0;
        int black = 0, white = 0;
        foreach (byte value in scene)
        {
            sum += value;
            if (value < 8) black++;
            if (value > 245) white++;
        }
        double length = scene.Length, mean = sum / length;
        double variance = 0;
        foreach (byte value in scene)
        {
            double delta = value - mean;
            variance += delta * delta;
        }
        return (Sqrt(variance / length), black / length, white / length);
    }

    public static bool Suspect(double spread, double black, double white) => spread <= 12 || Max(black, white) > .6;

    static void Validate(byte[] image, bool[]? hidden)
    {
        if (image.Length != Width*Height || hidden != null && hidden.Length != image.Length)
            throw new ArgumentException("Supply a 180 by 320 brightness grid and a matching subtitle mask.");
    }

    public static double[] Change(byte[] a, byte[] b, bool[]? text = null)
    {
        Validate(a, text);
        Validate(b, null);
        var delta = new double[Columns * Rows];
        for (int y = 0; y < Height; y++)
        {
            int row = y / Square * Columns;
            for (int x = 0; x < Width; x++)
            {
                int i = y * Width + x;
                if (text == null || !text[i]) delta[row + x / Square] += Abs(a[i] - b[i]);
            }
        }
        for (int i = 0; i < delta.Length; i++) delta[i] /= Square * Square;
        return delta;
    }

    internal static bool[]? Union(bool[]? a, bool[]? b)
    {
        if (a == null) return b;
        if (b == null) return a;
        if (a.Length != b.Length) throw new ArgumentException("Mismatched subtitle masks.");
        var mask = new bool[a.Length];
        for (int i = 0; i < a.Length; i++) mask[i] = a[i] || b[i];
        return mask;
    }

    public sealed class Runs(IEnumerable<int> cuts)
    {
        readonly HashSet<int> boundaries = [..cuts];
        int? start;
        byte[] first = [];
        bool[]? hidden;
        public List<int[]> Found { get; } = [];

        /// Start again at every cut or visible change from the first frame of the current run.
        public void Add(int f, byte[] y, bool[]? text = null)
        {
            Validate(y, text);
            if (start != null && !boundaries.Contains(f) && Change(first, y, Union(hidden, text)).Max() < Visible) return;
            Close(f);
            (start, first, hidden) = (f, y, text);
        }

        public void Close(int end)
        {
            if (start is int a && end - a >= Shortest) Found.Add([a, end]);
        }
    }

    readonly record struct View(Vec Eye, Vec Ahead, Vec Side, Vec Up, double Scale)
    {
        internal static View Lens(CameraRow row)
        {
            Vec ahead = row.Aim - row.Eye;
            ahead /= ahead.Length;
            Vec side = ahead.Cross(Vec.UnitY);
            side /= side.Length;
            return new(row.Eye, ahead, side, side.Cross(ahead), Height / 2d / Tan(Model.Rad(row.Fov / 2)));
        }

        internal UV At(Vec p)
        {
            var offset = p - Eye;
            double distance = Max(offset.Dot(Ahead), 1e-6);
            return new(offset.Dot(Side) / distance * Scale, -offset.Dot(Up) / distance * Scale);
        }
    }

    public static double CameraChange(byte[] y, double[] before, double[] after, bool[]? text = null)
    {
        static CameraRow Row(double[] v) => new("", new Vec(v.AsSpan(0, 3)), new Vec(v.AsSpan(3, 3)), v[6]);
        return CameraChange(y, Row(before), Row(after), text);
    }

    /// Predict how much visible detail crosses each square as the lens moves between two frames.
    public static double CameraChange(byte[] y, CameraRow before, CameraRow after, bool[]? text = null)
    {
        Validate(y, text);
        var first = View.Lens(before);
        var last = View.Lens(after);
        double reach = (before.Aim - before.Eye).Length * Tan(Model.Rad(before.Fov / 2)) / (Height / 2d);
        double peak = 0;
        for (int row = 0; row < Height; row += Square)
            for (int col = 0; col < Width; col += Square)
            {
                var target = before.Aim + reach * ((col + Square/2 - Width/2) * first.Side - (row + Square/2 - Height/2) * first.Up);
                var move = last.At(target) - first.At(target);
                double sum = 0;
                for (int j = row; j < row + Square; j++)
                    for (int i = col; i < col + Square; i++)
                    {
                        int k = j*Width+i;
                        if (text != null && text[k]) continue;
                        double dx = i == 0 ? y[k+1]-y[k] : i == Width-1 ? y[k]-y[k-1] : (y[k+1]-y[k-1])*.5;
                        double dy = j == 0 ? y[k+Width]-y[k] : j == Height-1 ? y[k]-y[k-Width] : (y[k+Width]-y[k-Width])*.5;
                        sum += Abs(dx * move.U + dy * move.V);
                    }
                peak = Max(peak, sum / (Square*Square));
            }
        return peak;
    }

    public static int[] Moments(int first, int end)
    {
        int count = Min(8, 2 + (end - first) / Noticeable);
        return Enumerable.Range(0, count).Select(i => (int)Batch.At(i, count, first, end-1)).Distinct().ToArray();
    }

    public static double? Lost((byte[] A, byte[] B) scene, (byte[] A, byte[] B) movie, bool[]? text = null)
    {
        var wanted = Change(scene.A, scene.B, text);
        var shown = Change(movie.A, movie.B, text);
        double missing = 0;
        for (int i = 0; i < wanted.Length; i++)
            if (wanted[i] >= 2 * Visible && shown[i] < wanted[i] / 3) missing = Max(missing, wanted[i]);
        return missing > 0 ? missing : null;
    }

    public static (int First, int End)[] Held(JsonObject shot, int a, int b)
    {
        if (shot["hold"] is not JsonObject hold || hold.Count == 0) return [(a,b)];
        var spans = new[] { (a, Min(b,hold.I("start"))), (Max(a,hold.I("end")), b) };
        return spans.Where(pair => pair.Item1 < pair.Item2).ToArray();
    }

    /// Sort still stretches into unexplained holds, expected camera motion and duplicate frames.
    public static (List<int[]> Frozen, List<int> Repeats, JsonArray Unexplained) Quiet(JsonObject board,
        IReadOnlyList<CameraRow> cameras, SubtitleTrack track, IEnumerable<int[]> runs, Func<int,byte[]> luma, IEnumerable<int> duplicates)
    {
        var shots = board.A("shots").Select(Data.Obj).ToArray();
        JsonObject Shot(int f) => shots.First(s => s.I("start") <= f && f < s.I("end"));
        bool Expected(int a, int b) => CameraChange(luma(a), cameras[a], cameras[b], track.Hidden(a, Height, Width)) >= 3 * Visible;
        List<int[]> frozen = [];
        List<int> repeats = [];
        JsonArray unexplained = [];
        foreach (var run in runs)
        {
            var shot = Shot(run[0]);
            foreach (var (a,b) in Held(shot, run[0], run[1]))
            {
                if (b - a < Shortest) continue;
                if (Expected(a, b-1)) frozen.Add([a,b]);
                else if (b - a >= Noticeable) unexplained.Add(Data.Object(new { shot = shot.S("id"), start = a, end = b }));
            }
        }
        foreach (int f in duplicates)
        {
            var shot = Shot(f);
            if (f > shot.I("start") && Held(shot, f, f+1).Length != 0 && Expected(f-1, f)) repeats.Add(f);
        }
        return (frozen, repeats, unexplained);
    }
}
