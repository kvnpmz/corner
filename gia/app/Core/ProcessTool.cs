using System.Diagnostics;

namespace Gia;

public readonly record struct ToolOutput(int Code, string Stdout, string Stderr)
{
    public string Require(string name)
    {
        if (Code != 0) throw Failure.Missing($"{name} exited {Code}: {(Stderr.Trim().Length == 0 ? Stdout : Stderr).Trim()}");
        return Stdout.TrimEnd();
    }
}

public static class ProcessTool
{
    public static ProcessStartInfo Info(string tool, IEnumerable<string> args, string? cwd = null)
    {
        var info = new ProcessStartInfo(tool)
        {
            UseShellExecute = false, RedirectStandardError = true, RedirectStandardOutput = true,
            RedirectStandardInput = true, WorkingDirectory = cwd ?? Directory.GetCurrentDirectory()
        };
        foreach (var s in args) info.ArgumentList.Add(s);
        return info;
    }

    public static ToolOutput Run(string tool, IEnumerable<string> args, string? cwd = null, int seconds = 30,
        Action<Stream>? send = null, IReadOnlyDictionary<string, string?>? env = null)
    {
        var info = Info(tool, args, cwd);
        if (env != null) foreach (var (key, value) in env) info.Environment[key] = value;
        using var p = Process.Start(info) ?? throw Failure.Missing($"Cannot start {tool}");
        var output = p.StandardOutput.ReadToEndAsync();
        var errors = p.StandardError.ReadToEndAsync();
        var input = Task.Run(() =>
        {
            using var stream = p.StandardInput.BaseStream;
            send?.Invoke(stream);
        });
        try
        {
            if (!p.WaitForExit(checked(seconds * 1000)))
                throw Failure.Missing($"{tool} timed out after {seconds} seconds");
            try { input.GetAwaiter().GetResult(); } catch (IOException) when (p.ExitCode != 0) { }
            return new(p.ExitCode, output.GetAwaiter().GetResult(), errors.GetAwaiter().GetResult());
        }
        finally
        {
            if (!p.HasExited) { p.Kill(true); p.WaitForExit(); }
        }
    }
}
