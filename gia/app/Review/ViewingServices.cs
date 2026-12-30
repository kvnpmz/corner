using System.ComponentModel;
using System.Diagnostics;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace Gia;

public delegate ToolOutput ViewerLaunch(ProcessStartInfo info,string sent,CancellationToken cancel);
public sealed record ViewerAnswer(JsonObject Data,int Read,int Wrote);
public sealed record Viewer(string Name,Func<ViewerRequest,ViewerAnswer> Ask);
public sealed record ViewerRequest(string Program,string Model,string Text,byte[][] Images,JsonObject Schema,string Folder,
                                   Func<string[],string,ToolOutput> Run);

internal sealed class NoAnswer(string message) : Exception(message);

/// Give a viewer one page and numbered pictures, in a fresh working directory, with no film context.
public sealed class ViewingServices(ViewerLaunch? launch=null,TextWriter? notice=null,int share=Viewing.Share,string? home=null)
{
    internal int Share { get; } = share;

    static JsonObject Form(object fields)
    {
        var properties=Data.Object(fields);
        return Data.Object(new {type="object",additionalProperties=false,required=properties.Keys(),properties});
    }

    static JsonObject Schema(bool closer)
    {
        var text=new {type="string"};
        var number=new {type="integer"};
        var seen=Data.Object(new {picture=number,seen=text});
        if (closer) seen["fault"]=Data.Object(new {type="boolean"});
        var pictures=new {type="array",items=Form(seen)};
        if (closer) return Form(new {pictures});
        var fault=Form(new {pictures=new {type="array",items=number},who=text,part=text,wrong=text,should=text,
            level=new {type="string",@enum=new[] {"broken","rough"}}});
        return Form(new {pictures,faults=new {type="array",items=fault}});
    }

    static ToolOutput Run(ProcessStartInfo info,string sent,CancellationToken cancel)
    {
        cancel.ThrowIfCancellationRequested();
        using var process=Process.Start(info) ?? throw new NoAnswer("the program did not start");
        var output=process.StandardOutput.ReadToEndAsync(cancel);
        var errors=process.StandardError.ReadToEndAsync(cancel);
        async Task Send()
        {
            try
            {
                using var input=process.StandardInput;
                await input.WriteAsync(sent.AsMemory(),cancel);
            }
            catch (IOException) {}
        }
        try
        {
            Task.WhenAll(Send(),output,errors,process.WaitForExitAsync(cancel)).WaitAsync(cancel).GetAwaiter().GetResult();
            return new(process.ExitCode,output.Result,errors.Result);
        }
        finally
        {
            if (!process.HasExited) { process.Kill(true); process.WaitForExit(); }
        }
    }

    static string Program(Context ctx,string service,bool probe)
    {
        string name=ctx.Settings.Text("look."+service,service);
        if (!probe) return name;
        var folders=(Environment.GetEnvironmentVariable("PATH") ?? "").Split(Path.PathSeparator);
        return folders.Select(folder=>Path.GetFullPath(Path.Combine(folder,name))).FirstOrDefault(File.Exists) ??
            throw new NoAnswer($"the program {service} is missing");
    }

    internal ViewerAnswer Ask(Context ctx,string who,string text,byte[][] images,bool closer,CancellationToken cancel)
    {
        var parts=who.Split(':',2);
        string service=parts[0],model=parts.Length==2 ? parts[1] : "";
        var viewer=Parts.Viewers[service];
        string command=Program(ctx,service,launch==null);
        string folder=ctx.PathTo(".build","viewer",Guid.NewGuid().ToString("N"));
        if (OperatingSystem.IsWindows()) Directory.CreateDirectory(folder);
        else Directory.CreateDirectory(folder,UnixFileMode.UserRead|UnixFileMode.UserWrite|UnixFileMode.UserExecute);
        ToolOutput Start(string[] arguments,string sent)
        {
            cancel.ThrowIfCancellationRequested();
            var info=ProcessTool.Info(command,arguments,folder);
            info.Environment.Clear();
            foreach (string key in new[] {"PATH","LANG"})
                if (Environment.GetEnvironmentVariable(key) is string value) info.Environment[key]=value;
            info.Environment["HOME"]=home ?? (launch==null ? ReviewFiles.ServiceHome : folder);
            info.Environment["CLAUDE_CODE_DISABLE_AUTO_MEMORY"]="1";
            info.Environment["CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC"]="1";
            var output=notice ?? Console.Error;
            output.WriteLine($"Sending {images.Length} small pictures to {viewer.Name} ({model})");
            output.Flush();
            return (launch ?? Run)(info,sent,cancel);
        }
        try
        {
            var result=viewer.Ask(new(command,model,text,images,Schema(closer),folder,Start));
            var seen=result.Data["pictures"].Arr().Select(Data.Obj).ToArray();
            var ids=seen.Select(row=>row["picture"].Int()).ToHashSet();
            if (ids.Count(id=>id>0 && id<=images.Length) < .9*images.Length)
                throw new NoAnswer($"it only looked at {ids.Count} of {images.Length} pictures");
            if (seen.Any(row=>!row["seen"].IsString() || closer && row["fault"]?.GetValueKind() is not (JsonValueKind.True or JsonValueKind.False)))
                throw new NoAnswer("an answer nobody can read");
            return result;
        }
        catch (OperationCanceledException) { throw new NoAnswer($"no answer within {Share} seconds"); }
        catch (Exception e) when (e is Failure or JsonException or KeyNotFoundException or InvalidOperationException or ArgumentException)
        { throw new NoAnswer("an answer nobody can read, "+e.Message); }
        catch (Exception e) when (e is Win32Exception or IOException or UnauthorizedAccessException)
        { throw new NoAnswer("the viewer could not run"); }
        finally { Directory.Delete(folder,true); }
    }

    static IEnumerable<JsonObject> Events(ToolOutput done) => done.Stdout.Split('\n')
        .Where(line=>line.StartsWith('{')).Select(line=>JsonNode.Parse(line).Obj());

    static NoAnswer Problem(ToolOutput done,string? reason)
    {
        string text=(string.IsNullOrWhiteSpace(reason) ? done.Stderr : reason).Trim();
        if (text.Length==0) text=$"it ended with code {done.Code}";
        if (text.Contains("auth.json",StringComparison.OrdinalIgnoreCase) || text.Contains("Bearer ",StringComparison.OrdinalIgnoreCase) ||
            text.Contains("credentials",StringComparison.OrdinalIgnoreCase)) text="check the sign-in";
        return new(text[Math.Max(0,text.Length-200)..]);
    }

    internal static ViewerAnswer Claude(ViewerRequest request)
    {
        List<object> blocks=[new {type="text",text=request.Text}];
        blocks.AddRange(request.Images.Select(jpg=>new {type="image",source=new {type="base64",media_type="image/jpeg",data=jpg}}));
        string content=JsonSerializer.Serialize(new {type="user",message=new {role="user",content=blocks}},Files.Json)+"\n";
        var done=request.Run(["-p","--model",request.Model,"--input-format","stream-json","--output-format","stream-json",
            "--verbose","--tools","","--safe-mode","--strict-mcp-config","--no-session-persistence","--json-schema",request.Schema.ToJsonString(),
            "--system-prompt","You check pictures from an animated film for mistakes."],content);
        var last=Events(done).LastOrDefault(row=>row.S("type")=="result") ?? [];
        if (last.B("is_error") || last["structured_output"] is not JsonObject result || result.Count==0)
            throw Problem(done,last.S("result"));
        var used=last["usage"] as JsonObject ?? [];
        int read=new[] {"input_tokens","cache_creation_input_tokens","cache_read_input_tokens"}.Sum(name=>used[name]?.Int() ?? 0);
        return new(result,read,used["output_tokens"]?.Int() ?? 0);
    }

    internal static ViewerAnswer Codex(ViewerRequest request)
    {
        List<string> names=[];
        for (int i=0; i<request.Images.Length; i++)
        {
            string image=Files.Inside(request.Folder,$"{i+1:D3}.jpg");
            names.AddRange(["-i",image]);
            File.WriteAllBytes(image,request.Images[i]);
        }
        string schema=Files.Inside(request.Folder,"schema.json"),answer=Files.Inside(request.Folder,"answer.json");
        File.WriteAllText(schema,request.Schema.ToJsonString());
        var done=request.Run(["exec","-m",request.Model,"--json","--ephemeral","--skip-git-repo-check","--ignore-user-config",
            "--ignore-rules","-s","read-only","-C",request.Folder,"--output-schema",schema,"-o",answer,..names,"-"],request.Text);
        var events=Events(done).ToArray();
        if (done.Code!=0 || !Files.Singular(answer) || new FileInfo(answer).Length==0)
        {
            string? problem=events.Where(e=>e.S("type") is "error" or "turn.failed")
                .Select(e=>e.S("message").Length>0 ? e.S("message") : (e["error"] as JsonObject)?.S("message"))
                .FirstOrDefault(t=>!string.IsNullOrEmpty(t));
            throw Problem(done,problem);
        }
        var used=events.Select(e=>e["usage"]).OfType<JsonObject>().LastOrDefault() ?? [];
        return new(Files.Load(answer).Obj(),used["input_tokens"]?.Int() ?? 0,used["output_tokens"]?.Int() ?? 0);
    }
}
