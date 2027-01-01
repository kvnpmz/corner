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
        string review=project.FileAt("out/candidate_32.mp4");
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
    public void SubcommandHelpAndEarlyFailuresDoNotStartAChatOrEditTheProject()
    {
        using var project=new PlanningProject(21);
        var original=project.Snapshot();
        string[] groups=["prompt","ten","status","watch","report","open","revise","run","stop","drop","recover","story","reference",
            "history","learn","film","stories","posts","confirm","reject","link","ask","question","replay","refresh","describe"];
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
