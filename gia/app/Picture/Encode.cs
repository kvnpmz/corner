using System.Diagnostics;
using System.Globalization;
using System.Text;

namespace Gia;

/// Stream RGB pictures to FFmpeg, verify the count, then replace the requested movie.
public static class Encode
{
    static readonly string[] Audio = ["-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart"];

    static string[] Input(int width, int height) =>
        ["-loglevel", "error", "-nostdin", "-n", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", $"{width}x{height}", "-framerate", "30", "-protocol_whitelist", "pipe", "-i", "pipe:0"];

    static string[] Picture(string preset) =>
        ["-vf", "scale=out_color_matrix=bt709,format=yuv420p", "-color_primaries", "bt709",
         "-color_trc", "bt709", "-colorspace", "bt709", "-c:v", "libx264", "-preset", preset, "-crf", "15",
         ..(preset == "fast" ? new[] { "-aq-strength", "0.6" } : [])];

    static string Seconds(int frames) => (frames / 30.0).ToString("R", CultureInfo.InvariantCulture);

    static string Source(Context ctx, string path)
    {
        string file = ctx.PathTo(path);
        if (!File.Exists(file)) throw Failure.Missing($"Missing movie input {file}");
        return file;
    }

    /// Use one local process with redirected pipes and close it on cancellation or source failure.
    internal static byte[] Invoke(string tool, string[] args, CancellationToken cancel, Action<Stream>? send = null, Action<string>? stderr = null)
    {
        cancel.ThrowIfCancellationRequested();
        using var process = Process.Start(ProcessTool.Info(tool, args)) ?? throw Failure.Missing($"Cannot start {tool}");
        using var output = new MemoryStream();
        var read = process.StandardOutput.BaseStream.CopyToAsync(output);
        var errors = process.StandardError.ReadToEndAsync();
        using var interrupted = cancel.Register(() => Stop(process));
        try
        {
            IOException? broken = null;
            try
            {
                using var input = process.StandardInput.BaseStream;
                send?.Invoke(input);
            }
            catch (IOException ex) { broken = ex; }
            if (!process.WaitForExit(120000)) throw Failure.Missing($"{tool} timed out");
            read.GetAwaiter().GetResult();
            string raw = errors.GetAwaiter().GetResult();
            stderr?.Invoke(raw);
            string error = raw.Trim();
            cancel.ThrowIfCancellationRequested();
            if (process.ExitCode != 0)
                throw new Failure($"{tool} exited {process.ExitCode}: {error[..Math.Min(2048, error.Length)]}");
            if (broken != null) throw new Failure($"Broken {tool} pipe: {broken.Message}");
            return output.ToArray();
        }
        finally
        {
            Stop(process);
            process.WaitForExit();
            Task.WhenAll(read, errors).GetAwaiter().GetResult();
        }

        static void Stop(Process p)
        {
            try { if (!p.HasExited) p.Kill(entireProcessTree: true); }
            catch (InvalidOperationException) { }
        }
    }

    static void Publish(Context ctx, string path, Func<string, int> write, CancellationToken cancel)
    {
        string folder = Path.GetDirectoryName(path)!;
        Directory.CreateDirectory(folder);
        string temp = Files.Inside(folder, "." + Path.GetRandomFileName() + ".partial.mp4");
        try
        {
            int expected = write(temp);
            var count = Invoke("ffprobe", ["-v", "error", "-select_streams", "v:0", "-show_entries",
                "stream=nb_frames", "-of", "csv=p=0", "-protocol_whitelist", "file", temp], cancel);
            if (!int.TryParse(Encoding.UTF8.GetString(count), NumberStyles.Integer, CultureInfo.InvariantCulture,
                              out int received) || received != expected)
                throw new Failure($"Incomplete movie. Expected {expected} pictures, got {received}.");
            cancel.ThrowIfCancellationRequested();
            Presets.Check(ctx, path, null);
            File.Move(temp, path, true);
        }
        finally
        {
            if (File.Exists(temp)) File.Delete(temp);
        }
    }

    internal static void Video(Context ctx, Func<int, byte[]> render, string path, int width, int first, int end,
                               string mix, string preset, CancellationToken cancel)
    {
        if (first < 0 || end <= first) throw new Failure($"Invalid movie range [{first},{end})");
        int height = checked(width * 16) / 9;
        if (width <= 0 || (width | height) % 2 != 0) throw new Failure("Expected positive, even movie dimensions.");
        int bytes = checked(width * height * 3);
        mix = Source(ctx, mix);
        Publish(ctx, path, temp =>
        {
            Invoke("ffmpeg", [..Input(width, height), "-ss", Seconds(first), "-protocol_whitelist", "file",
                   "-i", mix, "-t", Seconds(end - first), ..Picture(preset), ..Audio, temp], cancel, pipe =>
            {
                for (int frame = first; frame < end; frame++)
                {
                    cancel.ThrowIfCancellationRequested();
                    var rgb = render(frame);
                    if (rgb.Length != bytes) throw new Failure($"Wrong size at frame {frame}");
                    pipe.Write(rgb);
                }
            });
            return end - first;
        }, cancel);
    }

    /// Copy the checked video packets and encode only the replacement master.
    public static void Remix(Context ctx, string previous, string path, int frames, string mix, CancellationToken cancel = default, int first = 0)
    {
        if (frames <= 0) throw new Failure("A movie needs at least one frame.");
        path = Presets.Check(ctx, path, null);
        previous = Source(ctx, previous);
        mix = Source(ctx, mix);
        Publish(ctx, path, temp =>
        {
            Invoke("ffmpeg", ["-loglevel", "error", "-nostdin", "-n", "-protocol_whitelist", "file", "-i", previous,
                    "-ss", Seconds(first), "-protocol_whitelist", "file", "-i", mix, "-map", "0:v:0", "-map", "1:a:0",
                    "-t", Seconds(frames), "-c:v", "copy", ..Audio, temp], cancel);
            return frames;
        }, cancel);
    }

    /// Encode a silent delivery-sized reel with the candidate's colour conversion.
    public static void Sample(Context ctx, IEnumerable<byte[]> images, string path, CancellationToken cancel = default)
    {
        path = Presets.Check(ctx, path, "clip");
        Publish(ctx, path, temp =>
        {
            int count = 0;
            Invoke("ffmpeg", [..Input(720, 1280), ..Picture("fast"), temp], cancel, pipe =>
            {
                foreach (var image in images)
                {
                    cancel.ThrowIfCancellationRequested();
                    if (image.Length != 720 * 1280 * 3) throw new Failure("Expected a delivery-size RGB sample.");
                    pipe.Write(image);
                    count++;
                }
                if (count == 0) throw new Failure("Supply at least one picture sample.");
            });
            return count;
        }, cancel);
    }
}
