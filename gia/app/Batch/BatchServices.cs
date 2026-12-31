using System.ComponentModel;
using System.Diagnostics;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace Gia;

/// Start GIA in the same project, keeping live clients and detached batch workers separate.
internal sealed class BatchServices(BatchStore store)
{
    internal Context Context => store.Context;
    string Gateway => Context.Settings.Text("batch.gateway");
    public IBatchChat Chat
    {
        get
        {
            string name=Context.Settings.Text("batch.runner","goose");
            return Parts.ChatRunners.TryGetValue(name,out var chat) ? chat : throw Failure.Usage($"Unknown chat runner {name}");
        }
    }

    public static bool Available(string program)
    {
        var folders=(Environment.GetEnvironmentVariable("PATH") ?? "").Split(Path.PathSeparator);
        return folders.Select(dir=>Path.Combine(dir,program)).Any(AvailableAt);
    }

    public static bool AvailableAt(string path) => File.Exists(path) &&
        (!OperatingSystem.IsLinux() || (File.GetUnixFileMode(path)&
            (UnixFileMode.UserExecute|UnixFileMode.GroupExecute|UnixFileMode.OtherExecute))!=0);

    public static void ServiceContext(Context ctx,ProcessStartInfo info)
    {
        bool isolated=ctx.Settings.Text("batch.gateway")!="";
        info.Environment["HOME"]=isolated ? ctx.Root : ReviewFiles.ServiceHome;
        foreach (var key in new[]{"XDG_CACHE_HOME","XDG_DATA_HOME","XDG_CONFIG_HOME","XDG_RUNTIME_DIR"})
        {
            string? saved=isolated ? null : Environment.GetEnvironmentVariable("GIA_SERVICE_"+key);
            if (!string.IsNullOrEmpty(saved)) info.Environment[key]=saved;
            else info.Environment.Remove(key);
        }
        if (isolated)
        {
            info.Environment["GIA_SERVICE_HOME"]=ctx.Root;
            foreach (var name in info.Environment.Keys.Where(k=>k.StartsWith("GIA_SERVICE_XDG_")).ToArray()) info.Environment.Remove(name);
        }
    }

    string[] App(string[] args,bool films=true)
    {
        string[] target;
        if (films && Gateway!="")
        {
            string path=Files.Inside(Context.Home,Path.GetFullPath(Gateway,Context.Root));
            if (BatchStore.Existing(path)==null) throw Failure.Missing("No film command at "+path);
            target=[path];
        }
        else
        {
            string file=typeof(Program).Assembly.Location;
            string host=Path.ChangeExtension(file,null);
            target=File.Exists(host) ? [host] : ["dotnet",file];
        }
        return [..target,"--project",Context.Root,..args];
    }

    public ToolOutput Run(params string[] args)
    {
        var command=App(args);
        return ProcessTool.Run(command[0],command.Skip(1),Context.Root,7200,
            env:new Dictionary<string,string?> {["GIA_ROOT"]=Context.Home});
    }

    public JsonObject Reply(params string[] args) => ReadReply(Run([..args,"--json"]),args);

    internal static JsonObject ReadReply(ToolOutput answer,params string[] args)
    {
        foreach (var line in answer.Stdout.Split('\n').Reverse().Where(l=>l.TrimStart().StartsWith('{')))
        {
            try
            {
                if (JsonNode.Parse(line) is not JsonObject result) continue;
                result["exit"]=answer.Code;
                return result;
            }
            catch (JsonException) {}
        }
        throw new Failure($"gia {string.Join(" ",args.Take(2))} gave no answer. Check the command in the project folder.");
    }

    public bool CanCollect => new NumbersDesktop(Context).Ready();

    public ToolOutput Collect()
    {
        if (!CanCollect)
            throw new Failure("Background collection needs Firefox, geckodriver and the owner’s signed-in profile. "+
                $"Tell them: \"{BatchFresh.Request}\"");
        var command=App(["numbers"]);
        var info=ProcessTool.Info(command[0],command.Skip(1),Context.Root);
        ServiceContext(Context,info);
        info.Environment["GIA_ROOT"]=Context.Home;
        return Execute(info,0);
    }

    public Process Detached(string[] args,string? log=null,int? seconds=null,string? splitBatch=null)
    {
        if (log!=null)
        {
            log=store.PathAt(log);
            if (BatchStore.Existing(log)==null) store.Write(log,"");
        }
        var info=new ProcessStartInfo("/usr/bin/setsid") { UseShellExecute=false,WorkingDirectory=Context.Root };
        foreach (string word in new[]{"/bin/sh","-c","exec \"$@\" </dev/null >>\"$0\" 2>&1",log ?? "/dev/null"}
            .Concat(App(["batch",..args],false))) info.ArgumentList.Add(word);
        info.Environment["GIA_ROOT"]=Context.Home;
        info.Environment["SHOWRUNNER_ROOT"]=Context.Root;
        info.Environment["SHOWRUNNER_LEARNING"]=store.Learning;
        if (splitBatch!=null) info.Environment["GIA_SPLIT_BATCH"]=splitBatch;
        else info.Environment.Remove("GIA_SPLIT_BATCH");
        if (seconds!=null) info.Environment["HANDS_OFF_BUILD_SECONDS"]=seconds.Value.ToString();
        return Process.Start(info) ?? throw new Failure("Could not start a background batch.");
    }

    static Process Start(ProcessStartInfo info)
    {
        try { return Process.Start(info) ?? throw new Failure("Could not start a client."); }
        catch (Win32Exception e) { throw new Failure($"Cannot start {Path.GetFileName(info.FileName)}: {e.Message}"); }
    }

    static int Wait(Process child,double seconds)
    {
        if (seconds<=0 || seconds>int.MaxValue/1000.0) child.WaitForExit();
        else if (!child.WaitForExit(TimeSpan.FromSeconds(seconds)))
        {
            child.Kill(true);
            child.WaitForExit();
            return 124;
        }
        return child.ExitCode;
    }

    public int Logged(ProcessStartInfo info,double seconds,string path,string errors,string initialError="")
    {
        using var output=store.NewLog(path);
        using var error=store.NewLog(errors);
        if (initialError.Length>0) error.Write(System.Text.Encoding.UTF8.GetBytes(initialError));
        using var child=Start(info);
        child.StandardInput.Close();
        using var timeout=new CancellationTokenSource();
        Task all=Task.WhenAll(child.StandardOutput.BaseStream.CopyToAsync(output,timeout.Token),
            child.StandardError.BaseStream.CopyToAsync(error,timeout.Token));
        int code=Wait(child,seconds);
        timeout.CancelAfter(TimeSpan.FromSeconds(3));
        try { all.GetAwaiter().GetResult(); }
        catch (OperationCanceledException) when (timeout.IsCancellationRequested) {}
        return code;
    }

    public static ToolOutput Execute(ProcessStartInfo info,double seconds)
    {
        using var child=Start(info);
        child.StandardInput.Close();
        using var timeout=new CancellationTokenSource();
        var output=child.StandardOutput.ReadToEndAsync(timeout.Token);
        var errors=child.StandardError.ReadToEndAsync(timeout.Token);
        int code=Wait(child,seconds);
        timeout.CancelAfter(TimeSpan.FromSeconds(3));
        try { return new(code,output.GetAwaiter().GetResult(),errors.GetAwaiter().GetResult()); }
        catch (OperationCanceledException) when (timeout.IsCancellationRequested)
        {
            return new(code,output.IsCompletedSuccessfully ? output.Result : "",errors.IsCompletedSuccessfully ? errors.Result : "");
        }
    }
}
