using System.Diagnostics;
using System.Text;

namespace Gia;

public interface INumbersDesktop
{
    DateTimeOffset Now { get; }
    double Seconds { get; }
    string Downloads { get; }
    bool Available(string command);
    CancellationToken Cancel => default;
    void Launch(string profile,string address);
    string Run(string command,string[] args,string? input=null);
    void Pause(double seconds);
}

/// Use the owner's foreground session and keep dashboard text out of process arguments and logs.
internal sealed class NumbersDesktop(Context ctx) : INumbersDesktop
{
    public DateTimeOffset Now => DateTimeOffset.UtcNow;
    public double Seconds => Telemetry.Seconds;
    public string Downloads => Path.Combine(ReviewFiles.ServiceHome,"Downloads");
    public bool Available(string command) => BatchServices.Available(command);
    public CancellationToken Cancel { get; set; }

    public void Pause(double seconds) => Task.Delay(TimeSpan.FromSeconds(seconds),Cancel).GetAwaiter().GetResult();

    ProcessStartInfo Command(string command,string[] args)
    {
        Cancel.ThrowIfCancellationRequested();
        var info=new ProcessStartInfo(command) {UseShellExecute=false,WorkingDirectory=ctx.Root};
        info.Environment["HOME"]=ReviewFiles.ServiceHome;
        foreach (var key in new[]{"XDG_CACHE_HOME","XDG_DATA_HOME","XDG_CONFIG_HOME","XDG_RUNTIME_DIR"})
            if (Environment.GetEnvironmentVariable("GIA_SERVICE_"+key) is string saved)
            {
                if (saved=="") info.Environment.Remove(key);
                else info.Environment[key]=saved;
            }
        foreach (string arg in args) info.ArgumentList.Add(arg);
        return info;
    }

    public void Launch(string profile,string address)
    {
        var info=Command("firefox",["-P",profile,"--new-window",address]);
        info.RedirectStandardOutput=info.RedirectStandardError=true;
        var firefox=Process.Start(info) ?? throw new CaptureProblem("Firefox did not start.");
        firefox.OutputDataReceived+=(_,_)=>{};
        firefox.ErrorDataReceived+=(_,_)=>{};
        firefox.BeginOutputReadLine();
        firefox.BeginErrorReadLine();
        _=firefox.WaitForExitAsync().ContinueWith(_=>firefox.Dispose(),TaskScheduler.Default);
    }

    public string Run(string command,string[] args,string? input=null)
    {
        if (command is not ("argenctl" or "wtype" or "wl-paste" or "wl-copy" or "wlrctl"))
            throw new CaptureProblem("Unknown desktop helper");
        return Exchange(Command(command,args),command,input,Cancel);
    }

    /// A clipboard owner may retain its parent's pipes after the command itself succeeded.
    internal static string Exchange(ProcessStartInfo info,string command,string? input,CancellationToken cancel)
    {
        info.RedirectStandardInput=input!=null;
        if (input!=null) info.StandardInputEncoding=new UTF8Encoding(false);
        info.RedirectStandardOutput=info.RedirectStandardError=true;
        info.StandardOutputEncoding=new UTF8Encoding(false,true);
        using var tool=Process.Start(info) ?? throw new CaptureProblem("Cannot run "+command);
        using var timeout=CancellationTokenSource.CreateLinkedTokenSource(cancel);
        timeout.CancelAfter(TimeSpan.FromSeconds(input==null ? 20 : 4));
        var stop=timeout.Token;
        try
        {
            var text=tool.StandardOutput.ReadToEndAsync(stop);
            var error=tool.StandardError.BaseStream.CopyToAsync(Stream.Null,stop);
            if (input!=null)
            {
                tool.StandardInput.WriteAsync(input.AsMemory(),stop).GetAwaiter().GetResult();
                tool.StandardInput.Close();
            }
            tool.WaitForExitAsync(stop).GetAwaiter().GetResult();
            if (tool.ExitCode!=0) throw new CaptureProblem($"{command} exited unsuccessfully");
            if (command=="wl-copy")
            {
                timeout.Cancel();
                return "";
            }
            error.GetAwaiter().GetResult();
            return text.GetAwaiter().GetResult();
        }
        catch (OperationCanceledException)
        {
            if (!tool.HasExited) tool.Kill(true);
            cancel.ThrowIfCancellationRequested();
            throw new CaptureProblem("Desktop helper timed out: "+command);
        }
    }
}
