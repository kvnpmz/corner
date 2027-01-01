using System.Diagnostics;
using System.Text.Json.Nodes;

namespace Gia.Tests;

internal sealed partial class BatchWorld : IDisposable
{
    public const string Name="54-55";
    public const string Direction="A polite charity auction where Marv keeps bidding against himself because he cannot stand the idea of losing to anybody.";
    public const string Plan="""
        [part54]
        lane = "proven"
        recurring = "coupe"
        builds_on = [5]
        family = "contest"
        place = "occasion"
        direction = "A polite charity auction where Marv keeps bidding against himself because he cannot stand the idea of losing to anybody."
        wish = "Marv wears a bow tie."
        test = "early-goon"
        side = "yes"
        why = "Contests did well, 71% stayed."

        [part55]
        lane = "variation"
        recurring = "gunshot"
        builds_on = [6]
        family = "code or cover"
        place = "public place"
        direction = "Undercover as a librarian, Gus has to whisper a warning while the whole reading room listens and takes notes."
        wish = ""
        test = ""
        side = ""
        why = ""
        """;

    readonly string workspace=Files.Inside(Gia.Program.Home,".build","batch-tests",Guid.NewGuid().ToString("N"));
    public readonly string Root;
    public readonly DateTimeOffset Now=BatchStore.When("2026-12-18T09:00:00-06:00");
    public readonly BatchStore Store;
    public readonly BatchRecords Records;
    public readonly BatchPlans Plans;
    public readonly BatchRunner Runner;
    public string At(params string[] paths) => Files.Inside(Root,paths);
    public string InBatch(string file,string name=Name) => Plans.Home(name,file);
    public string Text(string file) => File.ReadAllText(At(file));
    public string[] Rows(string file) => File.Exists(At(file)) ? File.ReadAllLines(At(file)) : [];
    public string[] Calls(string prefix="") => Rows("calls").Where(l=>l.StartsWith(prefix,StringComparison.Ordinal)).ToArray();
    public void Set(string key,string value="yes") => Files.Write(At(key),value+"\n");
    public void Clear(string key) => File.Delete(At(key));

    public BatchWorld(bool starter=true)
    {
        Root=Files.Inside(workspace,"gia");
        Directory.CreateDirectory(Root);
        Assert.True(string.IsNullOrEmpty(Environment.GetEnvironmentVariable("SHOWRUNNER_ROOT")));
        Assert.True(string.IsNullOrEmpty(Environment.GetEnvironmentVariable("SHOWRUNNER_LEARNING")));
        Assert.True(string.IsNullOrEmpty(Environment.GetEnvironmentVariable("SHOWRUNNER_SETTINGS")));
        foreach (string k in new[]{"settings","questions","vocabulary"})
        {
            string path="house/batch-"+k+".lua";
            Files.Write(At(path),File.ReadAllText(Files.Inside(Gia.Program.Home,path)));
        }
        foreach (string guide in new[]{"DESCRIBE","WRITING","PLAN_NEXT","Brief","CONTRACT","DIRECTING"})
            Set($"guides/{guide}.md","# "+guide);
        Tool("goose",Chat);
        Tool("gateway",Gateway);
        Tool("ffmpeg",Pictures);
        Tool("ffprobe","printf '55.0\\n'");
        foreach (string fake in new[]{"firefox","geckodriver"})
            Tool(fake,"echo refused > desktop-invocation\nexit 90");
        Set("gia.toml",$"""
            [series]
            name = "Studio Sample"
            [paths]
            corner = "{At("history")}"
            archive = "{At("archive")}"
            [batch]
            runner = "goose"
            goose = "{At("bin/goose")}"
            gateway = "{At("bin/gateway")}"
            ffmpeg = "{At("bin/ffmpeg")}"
            ffprobe = "{At("bin/ffprobe")}"
            """);
        var describe=Place().Knobs.O("describe");
        Set("house/batch-settings.lua",$$"""
            return {
              compare_from_part=1,
              mix={proven=70,variation=20,experiment=10},
              batch={films_at_once=2,tries=2,film_hours=1,pause_minutes=.002,busy_seconds=.15},
              data={fresh_hours=12,wait_minutes=1},
              describe={provider="{{describe.S("provider")}}",model="{{describe.S("model")}}",minutes=1,at_once=2}
            }
            """);
        Store=Place();
        Records=new(Store);
        Plans=new(Store);
        Runner=new(Store);
        Files.Save(At("told.json"),Told());
        if (!starter) return;
        foreach (int n in new[]{5,6})
        {
            var posted=Now.AddDays(-4).AddHours(-n);
            var description=Told();
            description["premise"]=$"The word{n:D3} thing happens at the bakery.";
            Film(n,"Film "+n,$"word{n:D3} story",50+n,posted.AddHours(-8),description:description);
            Post(n,posted,$"word{n:D3} video",50+n);
        }
        Capture(Now.AddHours(-2));
    }

    public BatchStore Place(DateTimeOffset? now=null) => new(new Context(Root,["batch"]),now:now ?? Now);

    void Tool(string name,string command)
    {
        string path=At("bin",name);
        Files.Write(path,"#!/bin/sh\nset -eu\n"+command+"\n");
        if (OperatingSystem.IsLinux()) File.SetUnixFileMode(path,UnixFileMode.UserRead|UnixFileMode.UserExecute|UnixFileMode.UserWrite);
    }

    public JsonObject Ready(string name=Name,string plan=Plan,string lanes="1/1/0")
    {
        Plans.Prepare(BatchPlans.Parse(name),lanes);
        Files.Write(InBatch(BatchPlans.Plan,name),plan);
        return Plans.Check(name);
    }

    public ProcessStartInfo Client(params string[] args)
    {
        string dll=typeof(Gia.Program).Assembly.Location;
        var info=ProcessTool.Info("dotnet",[dll,"batch",..args],Root);
        info.Environment["PATH"]=At("bin")+":/usr/bin:/bin:"+Environment.GetEnvironmentVariable("DOTNET_ROOT");
        info.Environment["GIA_ROOT"]=Root;
        info.Environment["GIA_SERVICE_HOME"]=Root;
        info.Environment["HOME"]=Root;
        info.Environment["SHOWRUNNER_ROOT"]=Root;
        info.Environment["SHOWRUNNER_LEARNING"]=Store.Learning;
        info.Environment["SHOWRUNNER_NOW"]=BatchStore.Iso(Now);
        info.Environment["SHOWRUNNER_TICK"]=".025";
        info.Environment.Remove("WAYLAND_DISPLAY");
        info.Environment.Remove("REEL_ANALYTICS_PROFILE");
        info.Environment.Remove("SHOWRUNNER_SETTINGS");
        return info;
    }

    public string Report(string name=Name) => File.ReadAllText(InBatch(BatchSummary.FileName,name));
    public string Hands(int n,string file) => Store.PathAt("hands_off","part"+n,file);

    /// Lay down what a checked review cut leaves behind, without starting a chat.
    public string Cut(int n,bool late=false,bool evidence=true)
    {
        string home=$"films/{n}/";
        int at=late ? 400 : 90;
        Set(home+"out/performance.json","[{\"speaker\":\"G\",\"text\":\"Why are you late?\",\"start\":30,\"end\":80},"+
            $"{{\"speaker\":\"M\",\"text\":\"I was gooning.\",\"start\":{at},\"end\":{at+30}}},"+
            "{\"speaker\":\"M\",\"text\":\"I came, I saw, I goon by law.\",\"start\":1500,\"end\":1560}]");
        Set(home+"out/shots.json","""{"frames":1650,"shots":[{"start":0,"end":800,"set":"office"},{"start":800,"end":1650,"set":"street"}]}""");
        Set(home+"card.md",$"# Studio Sample • Part {n} • Film {n}");
        Set(home+$"out/candidate_{n}.mp4","fake cut "+n);
        string sha=Files.Sha(At(home+$"out/candidate_{n}.mp4"));
        Set(home+"out/candidate.sha256",$"{sha}  films/{n}/out/candidate_{n}.mp4");
        if (!evidence) return sha;
        Set(home+"out/checks/review-packet.json",Data.Object(new {candidate=new {sha256=sha,frames=1650}}).ToJsonString());
        Set(home+"out/audio/sources.json","""["library/props/marv_pistol/sync.wav"]""");
        Set(home+"notes.md",$"## Candidate {sha}\nRule 13 • gunshot • 150 • The starter pistol pops above the empty track.");
        return sha;
    }

    /// Record checked cuts for a batch of the earlier routine, the way its supervisor once did.
    public JsonObject Finished(string name=Name,params int[] late)
    {
        var batch=Plans.Load(name)!;
        foreach (var (key,mine) in batch.O("episodes"))
        {
            int n=int.Parse(key);
            Cut(n,late.Contains(n));
            mine!["finished"]=Runner.Ready(n) ?? throw new InvalidOperationException("The fixture cut is not ready.");
        }
        batch["state"]="finished";
        Plans.Save(batch);
        return batch;
    }

    public void Change(string before,string after)
    {
        const string settings="house/batch-settings.lua";
        var text=Text(settings);
        Assert.Contains(before,text);
        Files.Write(At(settings),text.Replace(before,after));
    }

    public void Interrupt(string name=Name)
    {
        string file=InBatch("runner.pid",name);
        Until(()=>File.Exists(file) && Runner.Running(name),10,name);
        int pid=int.Parse(File.ReadAllText(file).Trim());
        Assert.True(pid>1);
        using var worker=Process.GetProcessById(pid);
        Assert.Equal(Root,Directory.ResolveLinkTarget($"/proc/{pid}/cwd",false)!.FullName);
        var tokens=File.ReadAllText($"/proc/{pid}/cmdline").TrimEnd('\0').Split('\0');
        Assert.Equal(new[]{"--project",Root,"batch","work",name},tokens[^5..]);
        worker.Kill(false);
        Until(()=>!Runner.Running(name),10,name);
        Assert.Equal("interrupted",Runner.Standing(name).Word);
    }

    public static ToolOutput Call(ProcessStartInfo info)
    {
        using var process=Process.Start(info)!;
        process.StandardInput.Close();
        var text=process.StandardOutput.ReadToEndAsync();
        var errors=process.StandardError.ReadToEndAsync();
        if (!process.WaitForExit(30000))
        {
            process.Kill(true);
            throw new TimeoutException("The fake batch command did not return.");
        }
        return new(process.ExitCode,text.GetAwaiter().GetResult(),errors.GetAwaiter().GetResult());
    }

    public ToolOutput Run(params string[] args) => Call(Client(args));

    public string Ok(params string[] args)
    {
        var result=Run(args);
        Assert.True(result.Code==0,result.Stdout+"\n"+result.Stderr);
        return result.Stdout;
    }

    public JsonObject Finish(string name=Name,int seconds=40)
    {
        Until(()=>!Runner.Running(name) && Plans.Load(name)?.S("state")=="finished",seconds,name);
        Until(()=>File.Exists(InBatch(BatchSummary.FileName,name)) && File.Exists(InBatch("runner.txt",name)) &&
            File.ReadAllText(InBatch("runner.txt",name)).Contains("RESULT ok"),seconds,name);
        return Plans.Load(name)!;
    }

    public void Until(Func<bool> check,int seconds=25,string name=Name)
    {
        var limit=Stopwatch.StartNew();
        while (limit.Elapsed.TotalSeconds<seconds)
        {
            if (check()) return;
            Thread.Sleep(30);
        }
        string Read(string key) => File.Exists(InBatch(key,name)) ? File.ReadAllText(InBatch(key,name)) : "";
        Assert.Fail("Fixture timed out.\n"+Read("log.txt")+"\n"+Read("runner.txt")+"\n"+string.Join('\n',Rows("calls")));
    }

    public void Dispose()
    {
        foreach (var b in Plans.Everything())
        {
            string name=b.S("name");
            if (!Runner.Running(name)) continue;
            try { Runner.Stop(name,true); }
            catch (Failure) {}
            Until(()=>!Runner.Running(name),25,name);
        }
        if (Directory.Exists(workspace)) Directory.Delete(workspace,true);
    }
}
