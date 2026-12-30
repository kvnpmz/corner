using System.Diagnostics;
using System.Text.Json.Nodes;

namespace Gia.Tests;

internal sealed class JobProject : IDisposable
{
    internal readonly string Folder=Directory.CreateTempSubdirectory("episode-jobs-").FullName;
    internal Context Context(int n=33) => new(Program.Home,["--project",Folder]) { Episode=n };
    internal string Here(params string[] pieces) => Files.Inside(Folder,pieces);
    internal string FileAt(int n,string leaf) => Files.Inside(Context(n).Film,leaf);

    internal JobProject()
    {
        string say=Here("speak");
        Files.Write(say,"""
            #!/bin/sh
            echo $$ >> attempts
            tries=0
            while [ ! -f go ] && [ "$tries" -lt 1200 ]; do
                sleep 0.025
                tries=$((tries+1))
            done
            echo 'FAIL interrupted fixture' >&2
            exit 6
            """+"\n");
        if (OperatingSystem.IsLinux()) File.SetUnixFileMode(say,UnixFileMode.UserRead|UnixFileMode.UserExecute);
        Settings();
        Install(33);
    }

    internal void Settings(string setting="")
    {
        var text=File.ReadAllText(Path.Combine(Program.Home,"gia.toml"));
        string Change(string key,string value) =>
            System.Text.RegularExpressions.Regex.Replace(text,"(?m)^"+key+" = .*$",key+" = "+value);
        text=Change("corner","\""+Here("legacy")+"\"");
        text=Change("pocket_tts","\""+Here("speak")+"\"");
        if (setting.Length!=0)
        {
            string[] pair=setting.Split('=',2);
            text=Change(pair[0],pair[1]);
        }
        Files.Write(Here("gia.toml"),text);
    }

    internal void Install(int n,bool silent=false)
    {
        var ctx=Context(n);
        Files.Write(FileAt(n,"card.md"),$"# Part {n} • Test\n");
        Files.Write(FileAt(n,"script.md"),silent ? "" : $"**M / greeting** Scene {n}.");
        Files.Write(FileAt(n,"scene.lua"),"""
            return {version=1,actors={M={}},shots={{id="open",at=0,camera="table",visible={"M"}}},
              cameras={table={0,1,3,0,1,0,40}},actions=array{},["end"]=1500}
            """);
        Files.Write(FileAt(n,"voices.lua"),silent ? "return {silent=true,lines={}}" : "return {lines={greeting={direction='calm'}}}");
        Contracts.Provision(ctx,n);
    }

    internal string[] Arguments(string[] command) => ["--json","--project",Folder,..command];
    internal JsonObject Run(int code,params string[] command)
    {
        using var page=new StringWriter();
        int actual=Program.Dispatch(Program.Home,Arguments(command),page);
        var text=page.ToString();
        Assert.True(actual==code,$"Exit {actual} wanted {code} for {string.Join(' ',command)}\n{text}");
        Assert.Single(text.TrimEnd().Split('\n'));
        return JsonNode.Parse(text).Obj();
    }

    internal Process Start(params string[] command)
    {
        string exe=Path.Combine(AppContext.BaseDirectory,"Gia");
        return Process.Start(ProcessTool.Info(exe,Arguments(command),Folder))!;
    }

    internal JsonObject Job(int n=33) => Jobs.Read(Jobs.PathFor(Context(n),n)) ?? [];
    internal string[] Events(int n=33) => File.ReadAllLines(Jobs.Events(Context(n),n));
    internal void Go() => Files.Write(Here("go"),"");
    internal int[] Attempts() => File.Exists(Here("attempts")) ? File.ReadAllLines(Here("attempts"))
        .Where(s=>int.TryParse(s,out _)).Select(int.Parse).ToArray() : [];

    internal static bool Alive(int pid)
    {
        try
        {
            string stat=File.ReadAllText($"/proc/{pid}/stat");
            return stat[(stat.LastIndexOf(')')+2)] is not ('Z' or 'X');
        }
        catch (IOException) { return false; }
    }

    internal static void Until(Func<bool> condition,int ms=10000) =>
        Assert.True(SpinWait.SpinUntil(condition,TimeSpan.FromMilliseconds(ms)),"The job did not reach the expected state");

    internal static JsonObject Simulated(Context ctx,string[] command,string mode,string log)
    {
        var n=ctx.Episode!.Value;
        string kind=command[0];
        var meta=Data.Object(new { resources=Resources.Request(ctx,kind,mode),identity=Jobs.Identity(ctx,kind,n,mode,command),episode=n,
            kind,mode,command,cwd=ctx.Root,log,started=Telemetry.Now,status="running",pid=Environment.ProcessId });
        Files.Write(log,"");
        Files.Save(Jobs.PathFor(ctx,n),meta);
        return meta;
    }

    public void Dispose()
    {
        Go();
        foreach (int n in Contracts.Live(Context()))
        {
            var ctx=Context(n);
            if (Locks.Held(ctx,Locks.FilmKey(n)))
            {
                try { Stop.Run(new Context(Program.Home,Arguments(["stop",n.ToString()]))); }
                catch (Failure) {}
                Until(()=>!Locks.Held(ctx,Locks.FilmKey(n)));
            }
        }
        Directory.Delete(Folder,true);
    }
}
