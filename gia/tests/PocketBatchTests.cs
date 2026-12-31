using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class PocketBatchTests
{
    // A local launcher exercises the real JSON protocol and cache without requiring a GPU in CI.
    static Context Studio(AuditionFilm film, int count, int workers = 3)
    {
        var ctx = film.Context;
        string launcher = ctx.PathTo("speak");
        Files.Write(launcher,$$"""
            #!/bin/sh
            set -eu
            test "$1" = --vulkan-batch
            echo "$2" >> calls
            tee requests.json >/dev/null
            i=0
            while [ "$i" -lt {{count}} ]; do
                cp "$i.wav" "$3/$i.wav"
                i=$((i+1))
            done
            echo '0faec46 (2026-12-14) Vulkan0 Fixture'
            """ + "\n");
        if (!OperatingSystem.IsWindows()) File.SetUnixFileMode(launcher,UnixFileMode.UserRead|UnixFileMode.UserExecute);
        for (int i=0; i<count; i++) Wave.WriteMono(ctx.PathTo($"{i}.wav"),AuditionFilm.Pause(180+10*i));
        Files.Write(ctx.PathTo("gia.toml"),$"""
            [paths]
            pocket_tts = "{launcher}"
            corner = "{ctx.PathTo("history")}"
            [pocket]
            backend = "vulkan"
            workers = {workers}
            """);
        return new Context(Program.Home,["--project",film.Folder]) { Episode=33 };
    }

    [Fact]
    public void BatchSkipsOldTakesKeepsOrderAndSeedsAndReusesFinishedTakes()
    {
        using var film = new AuditionFilm();
        var ctx = Studio(film,3);
        var reads = film.Voices.O("lines").O("greeting").A("reads");
        reads.Add("Hello there.");
        reads.Add("Hello, \"there\".\nAgain.");
        film.Write();
        string old = Voicebank.TakePath("marv",reads[0].Str(),"greeting-0");
        string history = ctx.PathTo("history",old);
        Directory.CreateDirectory(Path.GetDirectoryName(history)!);
        Wave.WriteMono(history,AuditionFilm.Pause(220));
        using var lua = film.Lua();
        var logs = new List<string>();
        var first = Voicebank.Audition(ctx,lua,film,log:logs.Add);
        var takes = first.Bank.A("greeting").Select(x=>x.Obj().O("event")).ToArray();
        var requests = Files.Load(ctx.PathTo("requests.json")).Arr();
        Assert.Equal(3,requests.Count);
        Assert.Equal(old,takes[0].S("path"));
        Assert.Equal(film.Version,takes[0].S("engine"));
        Assert.False(File.Exists(ctx.PathTo(old)));
        Assert.Equal(3,logs.Count(line=>line=="audition: 0 cached, 1 generated"));
        Assert.Equal(3,requests.Select(x=>x.Obj()["seed"]!.ToString()).Distinct().Count());
        for (int i=1; i<4; i++)
        {
            var request = requests[i-1].Obj();
            Assert.Equal(reads[i].Str(),request.S("text"));
            Assert.Equal("marv",request.S("voice"));
            Assert.Contains("Vulkan0",takes[i].S("engine"));
            Assert.True(Sound.Finished(takes[i].S("path")));
            Assert.Equal(Files.Sha(ctx.PathTo($"{i-1}.wav")),takes[i].S("sha256"));
        }
        Assert.Equal(4,Voicebank.Audition(ctx,lua,film).Reused);
        Assert.Equal("3",File.ReadAllText(ctx.PathTo("calls")).Trim());
        Assert.Equal(old,Voicebank.Conform(ctx,lua,true)[0].Obj().S("path"));
    }

    [Fact]
    public void InvalidLastTakePublishesNothingAndLeavesNoStagingFiles()
    {
        using var film = new AuditionFilm();
        var ctx = Studio(film,2);
        Wave.WriteMono(ctx.PathTo("1.wav"),new float[48000]);
        using var lua = film.Lua();
        Assert.Throws<Failure>(()=>Voicebank.Audition(ctx,lua,film));
        Assert.Equal("2",File.ReadAllText(ctx.PathTo("calls")).Trim());
        Assert.False(File.Exists(Voicebank.Options(ctx)));
        Assert.False(Directory.Exists(ctx.PathTo("library","vo","cache")));
        Assert.Empty(Directory.EnumerateFileSystemEntries(ctx.PathTo(".build","pocket")));
    }

    [Fact]
    public void OneRawReadingCanBackTwoVariantsAndALockSurvivesWithoutTheLauncher()
    {
        using var film = new AuditionFilm();
        var ctx = Studio(film,1);
        var row = film.Voices.O("lines").O("greeting");
        row["reads"] = new JsonArray(new JsonObject { ["tag"]="same",["shorten"]=new JsonArray(8,17) },
            new JsonObject { ["tag"]="same" });
        film.Write();
        using var lua = film.Lua();
        var session = Voicebank.Audition(ctx,lua,film);
        string raw = session.Bank.A("greeting")[1].Obj().O("event").S("path");
        string chosen = Voicebank.Conform(ctx,lua,true)[0].Obj().S("path");
        Assert.NotEqual(raw,chosen);
        Assert.Contains("-vulkan-",chosen);
        Assert.Equal("1",File.ReadAllText(ctx.PathTo("calls")).Trim());
        Files.Write(ctx.PathTo("gia.toml"),$"[paths]\ncorner = \"{ctx.PathTo("history")}\"\n");
        var offline = new Context(Program.Home,["--project",film.Folder]) { Episode=33 };
        Assert.Equal(chosen,Voicebank.Conform(offline,lua)[0].Obj().S("path"));
        Assert.Equal(2,Voicebank.Audition(offline,lua,film).Reused);
    }

    [Fact]
    public void OlderProjectsUseThreeVulkanWorkersByDefaultAndRejectCpu()
    {
        using var film = new AuditionFilm();
        var ctx = Studio(film,3);
        string settings = ctx.PathTo("gia.toml");
        var paths = File.ReadAllText(settings).Split("[pocket]")[0];
        var reads = film.Voices.O("lines").O("greeting").A("reads");
        reads.Add("Hello, there!");
        film.Write();
        using var lua = film.Lua();
        Context Reload() => new(Program.Home,["--project",film.Folder]) { Episode=33 };
        Files.Write(settings,paths+"[pocket]\nbackend = \"cpu\"\n");
        Assert.Contains("hardware GPU",Assert.Throws<Failure>(()=>Voicebank.Audition(Reload(),lua,film)).Message);
        Assert.False(File.Exists(ctx.PathTo("calls")));
        Files.Write(settings,paths);
        var takes = Voicebank.Audition(Reload(),lua,film).Bank.A("greeting");
        Assert.Equal(3,takes.Count);
        Assert.Equal("3",File.ReadAllText(ctx.PathTo("calls")).Trim());
        Assert.All(takes,t=>Assert.Contains("Vulkan0",t.Obj().O("event").S("engine")));
    }

    [Fact]
    public void OnlyTheNewMarvAndGusCanBeRecorded()
    {
        using var film = new AuditionFilm();
        var ctx = Studio(film,1);
        Assert.Equal("marv",Voicebank.Leads["M"]);
        Assert.Equal("javert",Voicebank.Leads["G"]);
        Assert.Equal(new[] {"marv","javert"},Parts.Voices["pocket"].List(ctx));
        var old = Data.Object(new { id="old",speaker="M",voice="jean",text="Hello.",delivery="Hello.",tag="old" });
        Assert.Contains("retired",Assert.Throws<Failure>(()=>Voicebank.Take(ctx,old,true)).Message);
        Assert.False(File.Exists(ctx.PathTo("calls")));
        string path = ctx.PathTo(Voicebank.TakePath("jean","Hello.","old"));
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        Wave.WriteMono(path,AuditionFilm.Pause());
        Assert.Equal(Files.Sha(path),Voicebank.Take(ctx,old).S("sha256"));
    }

    [Theory]
    [InlineData(0)]
    [InlineData(4)]
    public void InvalidWorkerCountsNeverLaunch(int workers)
    {
        using var film = new AuditionFilm();
        var ctx = Studio(film,2,workers);
        using var lua = film.Lua();
        Assert.Contains("pocket.workers",Assert.Throws<Failure>(()=>Voicebank.Audition(ctx,lua,film)).Message);
        Assert.False(File.Exists(ctx.PathTo("calls")));
    }
}
