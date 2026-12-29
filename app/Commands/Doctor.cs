using System.Xml.Linq;

namespace Gia;

public static class Doctor
{
    public sealed record Capability(string name, bool ok, bool needed, string detail);

    /// Exercise the native readback, Lua sandbox, headless light shader, encoder and the command contract.
    public static Result Run(Context ctx)
    {
        ctx.Parse().Require(0);
        var result = new Result { MaxLines = 40 };
        var checks = new List<Capability>();
        var dir = ctx.PathTo(".build", "doctor");
        Directory.CreateDirectory(dir);
        void Probe(string name, Func<string> check, bool required = true)
        {
            try { checks.Add(new(name, true, required, check())); }
            catch (Exception ex)
            {
                if (Environment.GetEnvironmentVariable("GIA_DEBUG") != null && required) throw;
                checks.Add(new(name, false, required, ex.Message));
                if (required)
                {
                    result.Code = 4;
                    result.Errors.Add($"{name}: {ex.Message}");
                }
            }
        }
        Probe("runtime", () => System.Runtime.InteropServices.RuntimeInformation.FrameworkDescription);
        Probe("native", () =>
        {
            Span<byte> rgb = stackalloc byte[6];
            int min = Packed.Rgb24(1, 2, [0, 0, 0, 255, 140, 90, 3, 255], rgb);
            if (min != 0 || !rgb.SequenceEqual(new byte[] { 140, 90, 3, 0, 0, 0 })) throw new Failure("Zig readback changed the pixels");
            return "Zig flipped RGBA and measured luminance";
        });
        Probe("lua", () => FilmLua.Probe(ctx.Home) + " • sealed house file and repeated seed");
        Probe("numbers", Numbers.Check);
        foreach (var (key, voice) in Parts.Voices)
            Probe(key, () => voice is ExternalVoice external ? external.Check(ctx) : voice.Version);
        Probe("listener", () =>
        {
            using var ears = Parts.Listener(ctx);
            string device = ears is Nano nano ? " • " + nano.DeviceName : "";
            result.Data["listener"] = new { name = ctx.Settings.Text("listener.name","nano"), backend = ears.Backend, device = ears is Nano n ? n.DeviceName : ears.Backend };
            return $"{ctx.Settings.Text("listener.name","nano")} • {ears.Backend}{device}";
        });
        TriangleFrame? image = null;
        Probe("render", () =>
        {
            image = Triangle.Draw(ctx.Home);
            return $"{image.Renderer} • light.glsl raised red by {image.LightGain}/255";
        });
        Probe("movies", () =>
        {
            if (image == null) throw Failure.Missing("The shader returned no picture");
            var movie = Path.Combine(dir, "triangle.mp4");
            Encode(image, movie);
            result.Artifacts["movie"] = movie;
            return $"FFmpeg wrote 30 frames at 30 fps • {Path.GetRelativePath(ctx.Root, movie)}";
        });
        Probe("scenario", () => Scenario(ctx.Home, dir));
        Probe("commits", () => "git at " + ProcessTool.Run("git", ["rev-parse", "--short", "HEAD"], ctx.Root).Require("git"), false);
        Probe("disk", () => $"{new DriveInfo(ctx.Root).AvailableFreeSpace / 1073741824d:F1} GiB free", false);
        foreach (var check in checks)
            result.Note($"{check.name} {(check.ok ? "ok" : check.needed ? "MISSING" : "no")} • {check.detail}");
        var parts = Parts.Strategies();
        foreach (var (key, choices) in parts) result.Note($"{key} • {string.Join(", ", choices)}");
        result.Data["capabilities"] = checks;
        result.Data["resources"] = Capacity.Plan(ctx.Settings);
        result.Data["strategies"] = parts;
        return result;
    }

    static void Encode(TriangleFrame image, string movie)
    {
        var rgb = new byte[image.Width * image.Height * 3];
        Packed.Rgb24(image.Width, image.Height, image.Rgba, rgb);
        var temp = movie + "." + Guid.NewGuid().ToString("N") + ".mp4";
        try
        {
            ProcessTool.Run("ffmpeg", ["-v", "error", "-nostdin", "-f", "rawvideo", "-pix_fmt", "rgb24",
                "-s", $"{image.Width}x{image.Height}", "-r", "30", "-i", "pipe:0", "-an", "-c:v", "libx264",
                "-threads", "2", "-pix_fmt", "yuv420p", "-movflags", "+faststart", temp], send: stream =>
                {
                    for (var i = 0; i < 30; i++) stream.Write(rgb);
                }).Require("ffmpeg");
            var frames = ProcessTool.Run("ffprobe", ["-v", "error", "-count_frames", "-select_streams", "v:0",
                "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", temp]).Require("ffprobe");
            if (frames != "30") throw new Failure($"Expected 30 frames, decoded {frames}");
            File.Move(temp, movie, true);
        }
        finally { File.Delete(temp); }
    }

    static string Scenario(string root, string dir)
    {
        var assembly = Path.Combine(root, ".build/bin/Gia.Tests/Release/net10.0/Gia.Tests.dll");
        if (!File.Exists(assembly)) throw Failure.Missing("Build the test project with gia bootstrap");
        var report = $"doctor-{Guid.NewGuid():N}.trx";
        var path = Path.Combine(dir, report);
        try
        {
            ProcessTool.Run("dotnet", ["vstest", assembly, "--TestCaseFilter:Category=O02", "--ResultsDirectory:" + dir,
                "--Logger:trx;LogFileName=" + report], root, 60).Require("Scenario O02");
            var outcomes = XDocument.Load(path).Descendants().Where(n => n.Name.LocalName == "UnitTestResult").ToArray();
            if (outcomes.Length != 1 || outcomes[0].Attribute("outcome")?.Value != "Passed")
                throw new Failure("O02 did not execute and pass exactly once");
            return "O02 • bounded command results in one JSON object";
        }
        finally { File.Delete(path); }
    }
}
