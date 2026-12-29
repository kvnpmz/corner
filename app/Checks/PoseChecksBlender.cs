using System.Diagnostics;
using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

/// Share one local Blender slot and reserve headroom for other work on the machine.
public static class Blender
{
    public static string Binary(Context ctx)
    {
        const string installed = "/workspace/tools/blender/current/blender";
        string path = ctx.Settings.Text("paths.blender",installed+".real");
        if (path == installed && File.Exists(path+".real")) path += ".real";
        Require(Path.IsPathFullyQualified(path) && File.Exists(path), "paths.blender","supply a Blender executable");
        return path;
    }

    static void Pause(CancellationToken cancel)
    {
        if (cancel.WaitHandle.WaitOne(5000)) cancel.ThrowIfCancellationRequested();
    }

    static FileStream Slot(Context ctx, CancellationToken cancel)
    {
        string path = Files.Inside(ctx.Home,".build","blender.slot");
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        while (true)
        {
            cancel.ThrowIfCancellationRequested();
            try { return new(path, FileMode.OpenOrCreate, FileAccess.ReadWrite, FileShare.None); }
            catch (IOException e) when (e.HResult == 11) { Pause(cancel); }
        }
    }

    static void Headroom(CancellationToken cancel)
    {
        const string mem = "/sys/fs/cgroup/memory.";
        if (!File.Exists(mem+"max") || !long.TryParse(File.ReadAllText(mem+"max"),out long limit)) return;
        int Setting(string name,int fallback) => int.TryParse(Environment.GetEnvironmentVariable(name),out int n) ? n : fallback;
        int percent = Math.Clamp(Setting("BLENDER_MAX_MEM_PCT",90),0,100);
        int maximum = Setting("BLENDER_MEM_WAIT_SECS",90);
        for (int waited = 0;; waited += 5)
        {
            cancel.ThrowIfCancellationRequested();
            long used = long.Parse(File.ReadAllText(mem+"current"));
            long cache = File.ReadLines(mem+"stat").Select(line => line.Split(' '))
                .Where(kv => kv[0] is "inactive_file" or "slab_reclaimable").Sum(kv => long.Parse(kv[1]));
            if (used-cache <= limit*percent/100) return;
            if (waited >= maximum) throw new Failure($"Blender needs more free memory after {waited}s, retry when fewer jobs are running");
            Pause(cancel);
        }
    }

    /// Run the installed program offline, with its settings, caches and scratch files inside GIA.
    public static void Run(Context ctx, string script, IEnumerable<string> args, CancellationToken cancel = default)
    {
        using var slot = Slot(ctx,cancel);
        Headroom(cancel);
        var start = new ProcessStartInfo(Binary(ctx))
        {
            WorkingDirectory = ctx.Root, UseShellExecute = false,
            RedirectStandardOutput = true, RedirectStandardError = true
        };
        foreach (string s in new[] {"-b","-t","4","--factory-startup","--offline-mode","--python-exit-code","1","--python",Files.Inside(ctx.Home,script),"--"}.Concat(args))
            start.ArgumentList.Add(s);
        string scratch = Files.Inside(ctx.Home,".build","tmp","blender-"+Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(scratch);
        try
        {
            var env = start.Environment;
            env["GIA_SLOT"] = Path.GetRelativePath(ctx.Root,ctx.Film);
            env["PYTHONDONTWRITEBYTECODE"] = "1";
            env["TMPDIR"] = env["TMP"] = env["TEMP"] = env["HOME"] = env["XDG_RUNTIME_DIR"] = scratch;
            foreach (string name in new[] {"XDG_CONFIG_HOME","XDG_DATA_HOME","XDG_CACHE_HOME","BLENDER_USER_CONFIG",
                "BLENDER_USER_SCRIPTS","BLENDER_USER_EXTENSIONS","BLENDER_USER_DATAFILES","MESA_SHADER_CACHE_DIR"})
                env[name] = Directory.CreateDirectory(Path.Combine(scratch,name)).FullName;
            using var process = Process.Start(start) ?? throw new Failure("Unable to start Blender");
            var output = process.StandardOutput.ReadToEndAsync();
            var errors = process.StandardError.ReadToEndAsync();
            try { process.WaitForExitAsync(cancel).GetAwaiter().GetResult(); }
            finally
            {
                if (!process.HasExited)
                {
                    process.Kill(true);
                    process.WaitForExit();
                }
                Task.WaitAll(output,errors);
            }
            if (process.ExitCode != 0)
            {
                string reason = (output.Result+"\n"+errors.Result).Trim();
                throw new Failure($"Blender failed ({process.ExitCode}): "+reason[Math.Max(0,reason.Length-2048)..]);
            }
        }
        finally { Directory.Delete(scratch,true); }
    }
}

public static partial class PoseChecks
{
    /// Ask Blender to read only those exact files it has not already checked with this importer.
    public static (JsonNode[] Answers,int Misses) Imported(Context ctx, IReadOnlyList<JsonObject> rows,
        string folder, CancellationToken cancel = default)
    {
        folder = Files.Inside(ctx.Out,"checks",folder);
        Require(Path.GetDirectoryName(folder) == Files.Inside(ctx.Out,"checks"),folder,"put the temporary poses under checks");
        string reader = Files.Inside(ctx.Home,"scripts","import_poses.py");
        var binary = new FileInfo(Blender.Binary(ctx));
        object[] judge = [Kept.Program(reader,binary.FullName),binary.FullName,binary.Length,binary.LastWriteTimeUtc.Ticks];
        IEnumerable<JsonNode> Ask(int[] numbers)
        {
            Blender.Run(ctx,reader,new[] {folder}.Concat(numbers.Select(i => i.ToString())),cancel);
            var found = Files.Load(Files.Inside(folder,"blender.json")).Obj();
            string version = found["version"].Str();
            foreach (var item in found.A("checks"))
            {
                var answer = item.Obj();
                answer["version"] = version;
                yield return answer;
            }
        }
        var items = rows.Select(r => (JsonNode)new JsonArray(r.S("sha256"),r.I("triangles"),r["bounds"]!.DeepClone())).ToArray();
        return Kept.Answers(ctx,"blender",judge,items,Ask);
    }
}
