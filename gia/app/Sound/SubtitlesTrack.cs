using System.Text.Json.Nodes;
using static Gia.Subtitles;

namespace Gia;

public readonly record struct SubtitleBox(int Left, int Top, int Right, int Bottom)
{
    public int[] Bounds => [Left, Top, Right, Bottom];
}

public sealed record SubtitleCue(string Text, string Shot, int Start, int End, SubtitleBox Box);

public static partial class Subtitles
{
    public static SubtitleBox Settled(string text, int bottom)
    {
        var (w, h) = Extent(text);
        return new((Width - w) / 2, bottom - h, (Width + w) / 2, bottom);
    }

    public static bool Touches(SubtitleBox a, SubtitleBox b, int reach = 0) =>
        a.Left - reach < b.Right && b.Left < a.Right + reach && a.Top - reach < b.Bottom && b.Top < a.Bottom + reach;

    public static SubtitleTrack Load(string folder) =>
        new(Read(File.ReadAllText(Path.Combine(folder, "candidate.srt"))), Files.Load(Path.Combine(folder, "shots.json")).Obj().A("shots"));
}

/// Captions positioned on the shot where each begins, including simultaneous speakers.
public sealed partial class SubtitleTrack
{
    readonly JsonObject[] shots;
    public IReadOnlyList<SubtitleCue> Cues { get; }

    public SubtitleTrack(JsonArray cues, JsonArray shots)
    {
        this.shots = shots.Select(Data.Obj).ToArray();
        List<SubtitleCue> placed = [];
        foreach (var cue in cues.Select(Data.Obj).OrderBy(c => c.I("start")).ThenBy(c => c.I("end")))
        {
            string text = cue.S("text");
            int start = cue.I("start");
            var shot = this.shots.FirstOrDefault(s => s.I("start") <= start && start < s.I("end"));
            Data.Require(shot != null, $"'{text}'", "this subtitle starts after the film, run gia build N prep");
            var box = Settled(text, shot.I("subtitles", Low));
            foreach (var prior in placed.Where(c => c.End > start).Select(c => c.Box).OrderByDescending(b => b.Bottom))
            {
                if (!Touches(box, prior)) continue;
                int h = box.Bottom - box.Top;
                box = Settled(text, prior.Top - h >= SafeTop ? prior.Top : prior.Bottom + h);
            }
            placed.Add(new(text, shot.S("id"), start, cue.I("end"), box));
        }
        Cues = placed;
    }

    public SubtitleCue[] At(int frame) => Cues.Where(c => c.Start <= frame && frame < c.End).ToArray();

    /// Burn the active captions onto a fresh copy of the RGB picture, leaving the source untouched.
    public byte[] Burn(byte[] rgb, int width, int frame)
    {
        var active = At(frame);
        if (active.Length == 0) return rgb;
        var image = (byte[])rgb.Clone();
        Draw(image, width, active);
        return image;
    }

    /// Composite the active captions into an owned raw video buffer.
    public void BurnInto(Span<byte> rgb, int width, int frame) => Draw(rgb, width, At(frame));

    static void Draw(Span<byte> rgb, int width, SubtitleCue[] active)
    {
        if (active.Length == 0) return;
        Data.Require(width > 0 && Width % width == 0, $"{width} pixels", "subtitles need a width that divides 720");
        Data.Require(rgb.Length % (width * 3) == 0, "subtitles", "supply complete rows of RGB pixels");
        int height = rgb.Length / (3 * width), shrink = Width / width;
        foreach (var cue in active)
        {
            var plate = Plate(cue.Text, shrink);
            int left = (int)Math.Floor((cue.Box.Left - Margin) / (double)shrink);
            int top = (int)Math.Floor((cue.Box.Top - Margin) / (double)shrink);
            int first = Math.Max(0, -left), last = Math.Min(plate.Width, width - left);
            for (int y = Math.Max(0, -top); y < Math.Min(plate.Height, height - top); y++)
                for (int x = first; x < last; x++)
                {
                    int source = y * plate.Width + x;
                    int a = plate.Opacity[source];
                    if (a == 0) continue;
                    int to = 3 * ((top + y) * width + left + x);
                    for (int c = 0; c < 3; c++)
                        rgb[to + c] = (byte)((rgb[to + c] * (255 - a) + plate.Colour[3 * source + c] * a + 127) / 255);
                }
        }
    }

    public bool Covers(int frame, SubtitleBox box) => At(frame).Any(c => Touches(c.Box, box, Margin));

    /// Mark the pixels that show subtitles in a reduced copy of the movie.
    public bool[] Hidden(int frame, int height, int width)
    {
        var mask = new bool[checked(height * width)];
        double reach = Margin * height / (double)Height;
        double Scaled(int n) => n * height / (double)Height;
        foreach (var cue in At(frame))
        {
            int left = Math.Max(0, (int)(Scaled(cue.Box.Left) - reach));
            int right = Math.Min(width, (int)Math.Ceiling(Scaled(cue.Box.Right) + reach));
            int top = Math.Max(0, (int)(Scaled(cue.Box.Top) - reach));
            int bottom = Math.Min(height, (int)Math.Ceiling(Scaled(cue.Box.Bottom) + reach));
            if (right <= left) continue;
            for (int y = top; y < bottom; y++) Array.Fill(mask, true, y * width + left, right - left);
        }
        return mask;
    }

    /// Measure the brightness difference between solid letter pixels and their outline on a full-size frame.
    public static double Contrast(ReadOnlySpan<byte> rgb, SubtitleCue cue)
    {
        Data.Require(rgb.Length == Width * Height * 3, "subtitles", "screen a 720 by 1280 RGB picture");
        int left = cue.Box.Left - Margin, top = cue.Box.Top - Margin;
        int w = cue.Box.Right - cue.Box.Left + 2 * Margin;
        var (letters, outline) = Cores(cue.Text);
        double Mean(ReadOnlySpan<byte> image, int[] samples)
        {
            long sum = 0;
            foreach (int sample in samples)
            {
                int y = top + sample / w, x = left + sample % w;
                if ((uint)x >= Width || (uint)y >= Height) continue;
                int i = 3 * (y * Width + x);
                sum += (19595 * image[i] + 38470 * image[i + 1] + 7471 * image[i + 2] + 32768) >> 16;
            }
            return sum / (double)samples.Length;
        }
        return Mean(rgb, letters) - Mean(rgb, outline);
    }

    public const double Written = 120, Clear = 60;

    /// Check that every active caption is visible and adjacent frames are clear when no caption takes its place.
    public void Lettering(int frame, ReadOnlySpan<byte> rgb, IDictionary<int, double> report)
    {
        var active = At(frame);
        for (int i = 0; i < Cues.Count; i++)
        {
            var c = Cues[i];
            if (frame < c.Start - 1 || frame > c.End) continue;
            double contrast = Contrast(rgb, c);
            if (frame >= c.Start && frame < c.End)
            {
                Data.Require(contrast >= Written, $"frame {frame}", $"the movie does not show the subtitle '{c.Text}'");
                report[i] = Math.Min(contrast, report.TryGetValue(i, out double prior) ? prior : 255);
            }
            else if (!active.Any(other => Touches(c.Box, other.Box)))
                Data.Require(contrast <= Clear, $"frame {frame}", $"the subtitle '{c.Text}' is still in the movie");
        }
    }
}
