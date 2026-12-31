using System.Xml.Linq;

namespace Gia;

public static class Doctor
{
    public sealed record Capability(string name, bool ok, bool needed, string detail);

    public static void CheckNull(string path="/dev/null")
    {
        if (!Files.NullDevice(path)) throw Failure.Missing($"{path} must be the 1:3 character device. Have the host restore it, without redirecting anything there.");
    }

    static bool Installed(string name)
    {
        if (name.Length==0) return false;
        string[] dirs=Path.IsPathRooted(name) ? [""] : (Environment.GetEnvironmentVariable("PATH") ?? "").Split(Path.PathSeparator);
        return dirs.Select(dir=>Path.Combine(dir,name)).Any(path=>File.Exists(path) && (!OperatingSystem.IsLinux() ||
            (File.GetUnixFileMode(path)&(UnixFileMode.UserExecute|UnixFileMode.GroupExecute|UnixFileMode.OtherExecute))!=0));
    }

    /// Exercise the native readback, Lua sandbox, headless light shader, encoder and the command contract.
    public static Result Run(Context ctx)
    {
        ctx.Parse().Require(0);
        CheckNull();
        var result = new Result { MaxLines = 15 };
        var checks = new List<Capability>();
        var dir = Files.Inside(ctx.Home,".build","doctor");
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
        var voices=new List<string>();
        foreach (var (key,voice) in Parts.Voices)
        {
            Probe(key,()=>key == "pocket"
                ? Voicebank.CheckPocket(ctx)
                : voice is ExternalVoice external ? external.Check(ctx) : voice.Version,false);
            if (checks[^1].ok) voices.Add(checks[^1].detail);
        }
        Probe("voices",()=>voices.Count>0 ? string.Join(", ",voices) : throw Failure.Missing("No voice tool is installed, so new lines cannot be recorded"),false);
        Probe("poses",()=>Installed(ctx.Settings.Text("paths.blender")) ? "Blender is installed" :
            throw Failure.Missing("Blender is missing, so the pose check cannot run"),false);
        Probe("listening",()=>Installed(ctx.Settings.Text("listen.codex","codex")) ? "Codex CLI is installed, sign-in unchecked" :
            throw Failure.Missing("The optional listening service needs the Codex CLI"),false);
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
        Probe("commits",()=>Repository.Present(ctx) ?
            "git at "+Repository.Git(ctx,"rev-parse","--short","HEAD") : throw Failure.Missing("git does not work here, no project repository"),false);
        Probe("disk",()=>
        {
            long free=new DriveInfo(ctx.Root).AvailableFreeSpace;
            return free>5L<<30 ? $"{free/1073741824d:F1} GiB free" : throw Failure.Missing($"Only {Jobs.Size(free)} free, a film needs several GiB");
        },false);
        var active=Contracts.Live(ctx).Select(n=>(n,job:Jobs.Last(ctx,n))).Where(row=>row.job?.S("state") is "running" or "cut off")
            .Select(row=>row.job!.Merge(Data.Object(new {episode=row.n}))).ToArray();
        foreach (var check in checks.Where(c=>!Parts.Voices.ContainsKey(c.name)))
        {
            if (check.ok && check.name is "native" or "lua" or "numbers" or "scenario") continue;
            result.Note($"{check.name} {(check.ok ? "ok" : check.needed ? "MISSING" : "no")} • {check.detail}");
        }
        var pieces=checks.Where(c=>c.ok && c.name is "native" or "lua" or "numbers" or "scenario").Select(c=>c.detail);
        result.Note("Proof • "+string.Join(" • ",pieces));
        if (active.Length==0) result.Note("jobs none running");
        else result.Note("jobs • "+string.Join(" • ",active.Take(4).Select(job=>$"Part {job.I("episode")} {Jobs.Describe(job)}")));
        var parts = Parts.Strategies();
        result.Note(string.Join(" • ",parts.Where(p=>p.Key is not ("checks" or "commands")).Select(p=>p.Key+" "+string.Join(", ",p.Value))));
        result.Note("checks • "+string.Join(", ",parts["checks"]));
        result.Note("commands • "+string.Join(", ",parts["commands"]));
        result.Data["jobs"]=active;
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
