using System.Diagnostics;
using System.Globalization;
using System.Runtime.InteropServices;

namespace Gia;

public static partial class Wave
{
    /// Decode a local track to interleaved floating-point samples.
    public static float[] Decode(string path, int channels = 1, int rate = 48000)
    {
        string source = Path.GetFullPath(path);
        Data.Require(File.Exists(source), path, "restore the missing recording");
        Data.Require(channels is 1 or 2 && rate > 0, path, "use a mono or stereo track and a positive rate");
        var info = ProcessTool.Info("ffmpeg", [
            "-nostdin", "-v", "error", "-xerror", "-threads", "1", "-filter_threads", "1",
            "-protocol_whitelist", "file,pipe", "-i", source, "-map", "0:a:0", "-ac", channels.ToString(CultureInfo.InvariantCulture),
            "-ar", rate.ToString(CultureInfo.InvariantCulture), "-f", "f32le", "-"
        ]);
        using var process = Process.Start(info) ?? throw Failure.Missing("Cannot start FFmpeg");
        try
        {
            process.StandardInput.Close();
            using var buffer = new MemoryStream();
            var output = process.StandardOutput.BaseStream.CopyToAsync(buffer);
            var errors = process.StandardError.ReadToEndAsync();
            if (!process.WaitForExit(120000)) throw Failure.Missing($"Timed out decoding {path}");
            output.GetAwaiter().GetResult();
            string message = errors.GetAwaiter().GetResult().Trim();
            Data.Require(process.ExitCode == 0, path, $"FFmpeg could not decode the track. {message}");
            Data.Require(buffer.Length % (channels * sizeof(float)) == 0, path, "incomplete floating point sample");
            return MemoryMarshal.Cast<byte, float>(buffer.GetBuffer().AsSpan(0, checked((int)buffer.Length))).ToArray();
        }
        finally
        {
            if (!process.HasExited) { process.Kill(true); process.WaitForExit(); }
        }
    }
}
