using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class StudioWorkflowTests
{
    static JsonObject Command(PlanningProject project,int code,params string[] words)
    {
        var result=ProcessTool.Run(Path.Combine(Program.Home,"gia"),
            ["--project",project.Root,"--json","batch",..words],Program.Home,env:new Dictionary<string,string?> {
                ["SHOWRUNNER_ROOT"]=project.Root,["SHOWRUNNER_LEARNING"]=null,["SHOWRUNNER_NOW"]="2026-12-29T06:00",
                ["SHOWRUNNER_SETTINGS"]=null,["GIA_SERVICE_HOME"]=project.Root
            });
        Assert.True(result.Code==code,result.Stdout+result.Stderr);
        var reply=JsonNode.Parse(result.Stdout).Obj();
        Assert.Equal("batch",reply.S("cmd"));
        Assert.Equal(code==0,reply.B("ok"));
        return reply;
    }

    [Fact]
    public void TheSavedScriptAndActualMixReachTheBatchReport()
    {
        using var project=new PlanningProject(32);
        const string chosen="Gus: Wait here.\nMarv: Where is the bus?\n";
        Files.Write(project.FileAt("script.md"),chosen);
        project.Begin();
        project.Claim();
        Files.Write(project.FileAt("script.md"),"**G / wait** Wait here.\n**M / late** I'm late.\n");
        Files.Write(project.FileAt("sound.lua"),"return {unused='skyline_car.mp3',test='marv_pistol/sync.wav'}\n");
        Files.Save(project.FileAt("out/direction.json"),new { inputs=new Dictionary<string,string> {
            ["library/music/skyline_car.mp3"]="available",["library/music/neon_drive.wav"]="available"
        } });
        Files.Save(project.FileAt("out/audio/sources.json"),new[]{"library/music/neon_drive.wav"});
        Files.Save(project.FileAt("out/shots.json"),new { frames=90,shots=new[] {
            new { start=0,end=27,id="open",set="curb" },new { start=27,end=90,id="late",set="curb" }
        } });
        Files.Save(project.FileAt("out/performance.json"),new[] {
            new { id="wait",speaker="G",start=2,end=17,text="Wait here." },
            new { id="late",speaker="M",start=48,end=86,text="I'm late." }
        });
        string review=project.FileAt("out/candidate.mp4");
        ProcessTool.Run("ffmpeg",["-v","error","-f","lavfi","-i","color=c=green:s=108x192:r=30:d=3",
            "-an","-c:v","libx264","-threads","1","-pix_fmt","yuv420p",review],project.Root).Require("movie");
        var learn=Command(project,0,"learn");
        Assert.Contains("Measured",learn.S("text"));
        string page=project.Ctx.PathTo("realkevbase_analytics/learning/episodes/part32.json");
        var saved=Files.Load(page).Obj();
        Assert.Equal(Files.Sha(review),saved.O("film").S("sha256"));
        Assert.Equal("review",saved.O("film").S("state"));
        Assert.Equal(2,saved.O("draft").I("draft_lines"));
        Assert.Equal(1,saved.O("draft").I("kept_lines"));
        Assert.False(saved.O("draft").B("opening_changed"));
        Assert.True(saved.O("draft").B("ending_changed"));
        var measured=saved.O("measured");
        Assert.Equal(3,measured.N("seconds"));
        Assert.Equal(2,measured.I("shots"));
        Assert.Equal(1,measured.I("cuts_first_5s"));
        Assert.Equal(2,measured.I("lines"));
        Assert.Equal("Neon Drive",Assert.Single(measured.A("owner_songs").Strings()));
        Assert.False(measured.B("gunshot",true));
        Assert.Equal(chosen,File.ReadAllText(project.FileAt("out/briefs/draft.md")));
        var output=Command(project,0,"film","32");
        Assert.Equal(string.Join('\n',output.A("lines").Strings())+"\n",output.S("text"));
        Assert.Contains("Wait here.",output.S("text"));
        string bytes=Files.Sha(page);
        Command(project,0,"learn");
        Assert.Equal(bytes,Files.Sha(page));
        Files.Save(project.FileAt("out/audio/sources.json"),new[]{"library/props/marv_pistol/sync.wav"});
        var changed=new BatchFilm(project.Ctx,32);
        Assert.True(changed.Shot);
        Assert.Empty(changed.Songs());
    }

    [Fact]
    public void EachChatUsesTheRealBriefAndTheRealStatusBeforeItCanProceed()
    {
        if (!OperatingSystem.IsLinux()) return;
        using var project=new PlanningProject(38);
        string Pin(string name,string body)
        {
            string target=project.Ctx.PathTo(name);
            Files.Write(target,"#!/bin/sh\nset -eu\n"+body+"\n");
            if (OperatingSystem.IsLinux()) File.SetUnixFileMode(target,UnixFileMode.UserRead|UnixFileMode.UserExecute);
            return target;
        }
        string gateway=Pin("local-films","""
            test "$1" = --project
            test "$2" = "$PWD"
            case "$3" in
                prompt|status) exec "$GIA_ROOT/gia" "$@" ;;
                *) exit 64 ;;
            esac
            """);
        string chat=Pin("local-chats","""
            test "$1" = run
            test "$HOME" = "$PWD"
            test "$9" = -t
            test "$3" = codex-acp
            test "$5" = gpt-6.3-astra
            printf '%s\n' "$7" >> calls
            case "$7" in
                'Write Example Part 38')
                    mkdir -p films/38
                    printf 'M: Late again.\n' > films/38/script.md
                    ;;
                'Plan Example Part 38')
                    test -s films/38/script.md
                    "$GIA_ROOT/gia" --project "$PWD" prompt save 38 draft.md --title "Late Bus"
                    ;;
                'Make Example Part 38')
                    printf '%s\n' "${10}" >> starts
                    if [ ! -f films/38/card.md ]; then
                        "$GIA_ROOT/gia" --project "$PWD" fork 38
                    fi
                    ;;
                'Continue Example Part 38')
                    printf '%s\n' "${10}" >> revisions
                    ;;
                *) exit 64 ;;
            esac
            """);
        File.AppendAllText(project.Ctx.PathTo("gia.toml"),$"[batch]\ngateway = \"{gateway}\"\ngoose = \"{chat}\"\n");
        string Record(string leaf) => File.ReadAllText(project.Ctx.PathTo("realkevbase_analytics/learning/hands_off/part38",leaf));
        var first=Command(project,1,"produce","38");
        Assert.Contains("without a finished review movie",first.S("text"));
        Assert.Equal("stopped\n",Record("done"));
        Assert.Contains("Late Bus",File.ReadAllText(project.Brief));
        Assert.Equal("M: Late again.\n",File.ReadAllText(project.FileAt("out/briefs/draft.md")));
        Assert.Contains("Make Example Part 38 from the brief in "+project.Brief,File.ReadAllText(project.Ctx.PathTo("starts")));
        Assert.Contains("in-production",Record("status.txt"));
        var second=Command(project,1,"produce","38");
        Assert.Contains("without a finished review movie",second.S("text"));
        Assert.Contains("Production already started.",File.ReadAllText(project.Ctx.PathTo("starts")));
        string notes=project.Ctx.PathTo("revision.txt");
        Files.Write(notes,"Keep the hat.");
        Command(project,0,"revise","38",notes);
        Assert.Contains("Keep the hat.",File.ReadAllText(project.Ctx.PathTo("revisions")));
        Assert.Equal("finished\n",Record("done"));
        Assert.False(File.Exists(project.FileAt("out/candidate.mp4")));
        Assert.False(File.Exists(project.FileAt("out/release/finished.json")));
        Assert.Equal(["Write","Plan","Make","Make","Continue"],
            File.ReadAllLines(project.Ctx.PathTo("calls")).Select(s=>s.Split(' ')[0]));
    }

    [Fact]
    public void SubcommandHelpAndEarlyFailuresDoNotStartAChatOrEditTheProject()
    {
        using var project=new PlanningProject(21);
        var original=project.Snapshot();
        string[] groups=["status","learn","film","stories","posts","confirm","reject","link","ask","question","replay",
            "refresh","describe","prepare","check","run","watch","stop","drop","report","produce","revise",
            "ten","story","history","open","reference"];
        var page=Command(project,0,"--help");
        Assert.Equal(groups.Order(),page.A("subcommands").Select(s=>s.Obj().S("name")).Order());
        foreach (string[] args in new string[][] {
            ["question","wishes","--ask"],["ask","--measure","absent"],["link","21","unknown","1","--because","no match"],
            ["learn","--collect"],["status","21","23"],["describe"],["prepare"],["run"],["not-a-command"]
        })
            Assert.NotEmpty(Command(project,2,args).A("errors"));
        Assert.Equal(original,project.Snapshot());
    }
}
