using System.Collections.Concurrent;
using System.Diagnostics;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Threading.Channels;

namespace Gia;

/// An isolated, temporary app-server session used only by an explicitly requested hearing.
public sealed class CodexJudge : IHearingJudge
{
    const string Configuration = """
        cli_auth_credentials_store = "file"
        check_for_update_on_startup = false

        [history]
        persistence = "none"

        [analytics]
        enabled = false

        [features]
        plugins = false
        """;
    readonly Process process;
    readonly string scratch;
    readonly Lock writing = new();
    readonly ConcurrentDictionary<int,Channel<JsonObject>> calls = new();
    readonly ConcurrentDictionary<string,Channel<JsonObject>> turns = new();
    readonly Task reader;
    int count,closed;
    volatile bool ended;
    public double? Week { get; private set; }

    static Failure Stopped() => new("Codex app-server stopped",4,Listening.Again);
    static Failure Shape() => new("Codex answered in an unexpected form",4,Listening.Again);
    static Failure Unreadable() => new("Codex returned an unreadable answer",4,Listening.Again);

    static string Scratch(Context ctx)
    {
        string parent = ctx.PathTo(".build","listening","sessions");
        Directory.CreateDirectory(parent);
        foreach (var dir in Directory.EnumerateDirectories(parent,"gia-listen-*"))
        {
            var found = new DirectoryInfo(dir);
            if (found.LinkTarget == null && DateTime.UtcNow-found.LastWriteTimeUtc > TimeSpan.FromHours(1))
                try { Directory.Delete(dir,true); }
                catch (IOException) {}
        }
        string path = Files.Inside(parent,"gia-listen-"+Guid.NewGuid().ToString("N"));
        if (OperatingSystem.IsWindows()) Directory.CreateDirectory(path);
        else Directory.CreateDirectory(path,UnixFileMode.UserRead|UnixFileMode.UserWrite|UnixFileMode.UserExecute);
        return path;
    }

    static ProcessStartInfo Start(Context ctx,string folder)
    {
        string home = Files.Inside(folder,"home");
        Directory.CreateDirectory(home);
        string login = ctx.Settings.Text("listen.login");
        if (login.Length == 0) login = "~/.codex/auth.json";
        if (login.StartsWith("~/",StringComparison.Ordinal))
            login = Path.Combine(ReviewFiles.ServiceHome,login[2..]);
        File.CreateSymbolicLink(Files.Inside(home,"auth.json"),Path.GetFullPath(login));
        File.WriteAllText(Files.Inside(home,"config.toml"),Configuration+"\n");
        var info = ProcessTool.Info(ctx.Settings.Text("listen.codex","codex"),["app-server"],home);
        info.Environment.Clear();
        info.Environment["PATH"]=Environment.GetEnvironmentVariable("PATH");
        info.Environment["LANG"]="C.UTF-8";
        info.Environment["HOME"]=folder;
        info.Environment["CODEX_HOME"]=home;
        return info;
    }

    public CodexJudge(Context ctx,CancellationToken cancel) : this(ctx,cancel,folder => Start(ctx,folder)) {}

    public CodexJudge(Context ctx,CancellationToken cancel,Func<string,ProcessStartInfo> launch)
    {
        scratch = Scratch(ctx);
        try
        {
            process = Process.Start(launch(scratch)) ?? throw Failure.Missing("needs the Codex CLI");
        }
        catch (Exception e) when (e is IOException or System.ComponentModel.Win32Exception or UnauthorizedAccessException or Failure)
        {
            Directory.Delete(scratch,true);
            throw Failure.Missing("needs the Codex CLI and an isolated working directory");
        }
        _ = process.StandardError.BaseStream.CopyToAsync(Stream.Null);
        reader = Task.Run(Read);
        using var startup = CancellationTokenSource.CreateLinkedTokenSource(cancel);
        startup.CancelAfter(TimeSpan.FromSeconds(45));
        try
        {
            Call("initialize",new
            {
                clientInfo=new {name="gia_listen",title="GIA listen",version="1"},
                capabilities=new {experimentalApi=true}
            },startup.Token);
            Send(new {method="initialized"});
            var account = Call("account/read",new {refreshToken=false},startup.Token)["account"] as JsonObject;
            if (account?.S("type") != "chatgpt")
                throw new Failure("listening uses the ChatGPT sign-in only, and Codex is not signed in with it",4,"codex login");
            var models = Call("model/list",new {includeHidden=true},startup.Token).A("data");
            if (!models.Select(Data.Obj).Any(m => m.S("model") == HearingQuestion.Model && m.A("inputModalities").Strings().Contains("audio")))
                throw Failure.Missing($"this sign-in does not offer {HearingQuestion.Model} with audio");
        }
        catch { Dispose(); throw; }
    }

    void Send(object row)
    {
        try
        {
            lock (writing)
            {
                if (ended || Volatile.Read(ref closed) != 0) throw Stopped();
                process.StandardInput.WriteLine(JsonSerializer.Serialize(row,Files.Json));
                process.StandardInput.Flush();
            }
        }
        catch (Exception error) when (error is IOException or InvalidOperationException) { throw Stopped(); }
    }

    void Read()
    {
        try
        {
            while (process.StandardOutput.ReadLine() is { } raw)
            {
                JsonObject? row;
                try { row = JsonNode.Parse(raw) as JsonObject; }
                catch (JsonException) { continue; }
                if (row == null) continue;
                if (row["id"] is { } id)
                {
                    if (row["method"] != null)
                        Send(new {id,error=new {code=-32601,message="not available"}});
                    else if (id.IsInt() && calls.TryGetValue(id.Int(),out var box)) box.Writer.TryWrite(row);
                    continue;
                }
                if (row["params"] is not JsonObject fields) continue;
                if (row.S("method") == "account/rateLimits/updated")
                {
                    foreach (string key in new[] {"primary","secondary"})
                        if (fields["rateLimits"]?[key] is JsonObject limits && limits.I("windowDurationMins") == 10080 &&
                            limits["usedPercent"].IsNumber()) Week = limits.N("usedPercent");
                }
                else if (turns.TryGetValue(fields.S("threadId"),out var turn)) turn.Writer.TryWrite(row);
            }
        }
        catch (Exception error) when (ReviewFiles.Missing(error)) {}
        finally
        {
            ended=true;
            foreach (var box in calls.Values.Concat(turns.Values)) box.Writer.TryComplete();
        }
    }

    JsonObject Receive(Channel<JsonObject> box,CancellationToken cancel)
    {
        if (box.Reader.TryRead(out var value)) return value;
        if (ended) throw Stopped();
        try { return box.Reader.ReadAsync(cancel).AsTask().GetAwaiter().GetResult(); }
        catch (ChannelClosedException) { throw Stopped(); }
    }

    JsonObject Call(string method,object parameters,CancellationToken cancel)
    {
        for (int attempt=1; ; attempt++)
        {
            cancel.ThrowIfCancellationRequested();
            int id = Interlocked.Increment(ref count);
            var box = Channel.CreateUnbounded<JsonObject>();
            calls[id]=box;
            JsonObject reply;
            try
            {
                Send(new {id,method,@params=parameters});
                reply=Receive(box,cancel);
            }
            finally { calls.TryRemove(id,out _); }
            if (reply["error"] is not JsonObject error) return reply["result"] as JsonObject ?? throw Shape();
            string message = error.S("message");
            if (attempt >= 8 || error.I("code") != -32001 && !message.Contains("retry starting the thread"))
                throw new Failure($"Codex refused {method}: {Description(message)}",4,"check the connection and gia doctor, then "+Listening.Again);
            cancel.WaitHandle.WaitOne(Random.Shared.Next(200,400)*attempt);
        }
    }

    static string Description(string message)
    {
        string text = message.Split('\n')[0];
        if (text.Contains("auth.json",StringComparison.OrdinalIgnoreCase) || text.Contains("token",StringComparison.OrdinalIgnoreCase) ||
            text.Contains("Bearer ",StringComparison.OrdinalIgnoreCase)) return "check the sign-in";
        return text[..Math.Min(text.Length,200)];
    }

    static Failure Explain(JsonObject? error)
    {
        string kind = error?["codexErrorInfo"] switch
        {
            JsonObject obj => obj.Keys().FirstOrDefault() ?? "",
            JsonNode node when node.IsString() => node.Str(),
            _ => ""
        };
        string message = Description(error?.S("message") ?? "");
        if (message.Length == 0) message = kind.Length == 0 ? "no reason given" : kind;
        return kind switch
        {
            "unauthorized" => new("the ChatGPT sign-in no longer works: "+message,4,"codex login"),
            "usageLimitExceeded" => new("the ChatGPT usage limit is reached: "+message,4,Listening.Again),
            _ => new("Codex could not answer: "+message,4,Listening.Again)
        };
    }

    public JsonObject Ask(HearingQuestion q,CancellationToken cancel)
    {
        long began = Stopwatch.GetTimestamp();
        var result = Call("thread/start",new
        {
            model=HearingQuestion.Model,ephemeral=true,isolatedDynamicTools=true,dynamicTools=new JsonArray(),environments=new JsonArray(),
            baseInstructions=HearingQuestion.Instructions,developerInstructions=HearingQuestion.Developer
        },cancel);
        string id = result["thread"] is JsonObject thread ? thread.S("id") : "";
        var inbox = Channel.CreateUnbounded<JsonObject>();
        if (id.Length == 0 || !turns.TryAdd(id,inbox)) throw Shape();
        try
        {
            List<object> input = [new {type="text",text=q.Prompt,text_elements=new JsonArray()}];
            foreach (var clip in q.Clips)
            {
                string path = Files.Inside(scratch,Guid.NewGuid().ToString("N")+".wav");
                File.WriteAllBytes(path,clip.Wav());
                input.Add(new {type="localAudio",path});
            }
            Call("turn/start",new {threadId=id,input,effort=q.Effort,outputSchema=q.Schema},cancel);
            string? text = null;
            int waits = 0;
            JsonObject? problem = null,usage = null;
            while (true)
            {
                var row = Receive(inbox,cancel);
                var fields = row.O("params");
                switch (row.S("method"))
                {
                    case "item/completed":
                        if (fields["item"] is JsonObject item && item.S("type") == "agentMessage") text=item.S("text");
                        break;
                    case "thread/tokenUsage/updated":
                        usage=fields["tokenUsage"]?["total"] as JsonObject ?? usage;
                        break;
                    case "error":
                        problem=fields["error"] as JsonObject;
                        if (fields.B("willRetry")) waits++;
                        break;
                    case "turn/completed":
                        if (fields["turn"] is not JsonObject turn || !turn["status"].IsString()) throw Shape();
                        if (turn.S("status") != "completed" || text == null) throw Explain(turn["error"] as JsonObject ?? problem);
                        JsonObject answer;
                        try { answer = JsonNode.Parse(text) as JsonObject ?? throw Unreadable(); }
                        catch (JsonException) { throw Unreadable(); }
                        if (q.Schema.A("required").Strings().Any(field => !answer.ContainsKey(field))) throw Unreadable();
                        return Data.Object(new {answer,seconds=Math.Round(Stopwatch.GetElapsedTime(began).TotalSeconds,1),waits,
                            input_tokens=usage?.I("inputTokens") ?? 0,output_tokens=usage?.I("outputTokens") ?? 0});
                }
            }
        }
        finally { turns.TryRemove(id,out _); }
    }

    public void Dispose()
    {
        if (Interlocked.Exchange(ref closed,1) != 0) return;
        try
        {
            try { process.StandardInput.Close(); }
            catch (IOException) {}
            if (!process.WaitForExit(2000)) { process.Kill(true); process.WaitForExit(); }
            reader.Wait(2000);
        }
        finally
        {
            process.Dispose();
            Directory.Delete(scratch,true);
        }
    }
}
