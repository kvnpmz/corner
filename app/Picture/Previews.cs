using System.Diagnostics;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace Gia;

/// Select frames in edit coordinates and read them in top-down RGB order.
public static partial class Previews
{
    public static (int Width, int Height) Dimensions(string path)
    {
        var probe = ProcessTool.Run("ffprobe", ["-v", "error", "-protocol_whitelist", "file,pipe",
            "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", Path.GetFullPath(path)], seconds: 15);
        var size = probe.Stdout.Trim().Split('x');
        if (probe.Code != 0 || size.Length != 2 || !int.TryParse(size[0], out int w) || !int.TryParse(size[1], out int h)
            || w <= 0 || h <= 0 || (long)w*h > 64_000_000)
            throw Failure.Refuse($"no picture in {Path.GetFileName(path)}");
        return (w,h);
    }

    private static IEnumerable<byte[]> Frames(string path, IEnumerable<string> options, int width, int height, int count,
                                             int threads, int filters)
    {
        if (width <= 0 || height <= 0 || (long)width*height > 64_000_000 || count < 0)
            throw new Failure("Choose valid frame dimensions and a nonnegative count");
        int bytes = checked(width * height * 3);
        string[] args = ["-v", "error", "-nostdin", "-xerror", "-threads", threads.ToString(), "-filter_threads", filters.ToString(),
            "-protocol_whitelist", "file,pipe", "-i", Path.GetFullPath(path), "-map", "0:v:0", ..options,
            "-fps_mode", "passthrough", "-pix_fmt", "rgb24", "-threads", "1", "-f", "rawvideo", "-"];
        using var process = Process.Start(ProcessTool.Info("ffmpeg", args)) ?? throw Failure.Missing("Cannot start ffmpeg");
        process.StandardInput.Close();
        var error = process.StandardError.ReadToEndAsync();
        try
        {
            var input = process.StandardOutput.BaseStream;
            for (int f = 0; f < count; f++)
            {
                var frame = GC.AllocateUninitializedArray<byte>(bytes);
                try { input.ReadExactly(frame); }
                catch (EndOfStreamException) { throw new Failure($"cannot decode frame {f} of {Path.GetFileName(path)}"); }
                yield return frame;
            }
            if (input.ReadByte() != -1 || !process.WaitForExit(15_000))
                throw new Failure($"{Path.GetFileName(path)}: extra frames or decode error");
            if (process.ExitCode != 0)
            {
                string text = error.GetAwaiter().GetResult().Trim();
                throw new Failure("ffmpeg: " + text[Math.Max(0, text.Length - 250)..]);
            }
        }
        finally
        {
            if (!process.HasExited) { process.Kill(true); process.WaitForExit(); }
        }
    }

    /// Read an exact-length encoded sample, rejecting extra or missing frames.
    public static IEnumerable<byte[]> Decode(string path, int width, int count) =>
        Frames(path, ["-vf", $"scale={width}:{width*16/9}"], width, width*16/9, count, 3, 2);

    internal static IEnumerable<byte[]> Prefix(string path, int width, int height, int count) =>
        Frames(path, ["-frames:v", count.ToString()], width, height, count, 1, 1);

    public static byte[][] Pictures(string path, IReadOnlyList<int> frames, int width, int height,
                                    int offset = 0, (int X, int Y, int W, int H)? crop = null)
    {
        if (frames.Count == 0) return [];
        if (frames[0] < offset || frames.Zip(frames.Skip(1)).Any(t => t.First >= t.Second))
            throw Failure.Usage("choose unique frames in increasing edit order");
        var filters = new List<string> { "select=" + string.Join('+', frames.Select(f => $"eq(n\\,{f-offset})")) };
        if (crop is { } box) filters.Add($"crop={box.W}:{box.H}:{box.X}:{box.Y}:exact=1");
        filters.Add($"scale={width}:{height}:flags=lanczos+accurate_rnd+full_chroma_int");
        try
        {
            return [..Frames(path, ["-vf", string.Join(',', filters), "-frames:v", frames.Count.ToString()],
                width, height, frames.Count, 2, 1)];
        }
        catch (Failure e) when (e.Message.StartsWith("cannot decode frame", StringComparison.Ordinal))
        {
            throw Failure.Refuse("could not extract selected frames");
        }
    }

    public static (byte[] Sheet, byte[] Report) Sidecars(string path, int first, int end, JsonArray shots) =>
        Sidecars(path, first, end, shots.Select(Data.Obj));

    /// Label twelve evenly spaced pictures and record reversal scores relative to the complete edit.
    public static (byte[] Sheet, byte[] Report) Sidecars(string path, int first, int end, IEnumerable<JsonObject> shots)
    {
        if (first < 0 || first >= end) throw Failure.Usage("choose a nonempty preview range");
        int[] selected = [..Enumerable.Range(0, 12).Select(i => first + (int)Math.Round((end-first-1)*i/11d)).Distinct()];
        var (width,height) = Dimensions(path);
        var cells = Selections.Layout(selected.Length, width, height);
        var pictures = Pictures(path, selected, cells.Width, cells.Height, first);
        var page = Sheets.Page(pictures, Array.ConvertAll(selected, f => f.ToString()), width, height);
        var motion = PreviewMotion.Scan(path, shots, first, end);
        var report = new { sha256 = Files.Sha(path), first, end, selected, motion };
        return (page.Png, Encoding.UTF8.GetBytes(JsonSerializer.Serialize(report, Files.Pretty) + "\n"));
    }
}
