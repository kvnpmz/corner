using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class RecordTests
{
    [Fact]
    public void AnAuditionCountsOnlyNewSpeech()
    {
        using var film=new AuditionFilm();
        using var lua=film.Lua();
        List<string> lines=[];
        Voicebank.Session Read() => Voicebank.Audition(film.Context,lua,film,film,log:lines.Add);
        string path=Path.Combine(film.Folder,"voices.log");
        var first=Read();
        double seconds=first.Bank.A("greeting").Select(x=>x.Obj().O("event")).Sum(x=>
            double.Parse(((double)x.I("samples")/Sound.Rate).ToString("F2")));
        Assert.Equal(2,film.Recorded);
        Assert.Equal(2,lines.Count(s=>s=="audition: 0 cached, 1 generated"));
        Files.Write(path,string.Join('\n',lines)+"\n");
        Assert.True(seconds>0);
        Assert.Equal(seconds,Audit.Speech(new AuditJob { Log=path }));
        lines.Clear();
        var again=Read();
        Assert.Equal(2,again.Reused);
        Assert.Equal(2,film.Recorded);
        Assert.Equal(2,lines.Count(s=>s=="audition: 1 cached, 0 generated"));
        Files.Write(path,string.Join('\n',lines)+"\n");
        Assert.Equal(0,Audit.Speech(new AuditJob { Log=path }));
    }

    [Fact]
    public void DifferentTakeNamesCanHaveTheSameAudioAndNeedOnlyOneHearing()
    {
        using var film=new AuditionFilm();
        film.Voices.O("lines").O("greeting").A("reads").Add("Hello, there.");
        film.Write();
        string[] reads=["Hello ... there.","Hello there.","Hello, there."];
        for (int i=0;i<reads.Length;i++)
        {
            string path=film.Context.PathTo(Voicebank.TakePath("marv",reads[i],"greeting-"+i));
            Directory.CreateDirectory(Path.GetDirectoryName(path)!);
            Wave.WriteMono(path,AuditionFilm.Pause(i==1 ? 210 : 180));
        }
        var session=film.Audition();
        Assert.Equal(0,film.Recorded);
        Assert.Equal(3,session.Measured);
        Assert.Equal(2,session.Asked);
        Assert.Equal(2,film.Calls);
        var takes=Data.Object(Voicebank.Inspect(film.Context,"greeting",false).Data).O("takes").A("greeting").Select(Data.Obj).ToArray();
        Assert.Equal(3,takes.Length);
        Assert.Equal(3,takes.Select(row=>row.S("clip")).Distinct().Count());
        Assert.Equal(64,takes[0].S("sha256").Length);
        Assert.Equal(takes[0].S("sha256"),takes[2].S("sha256"));
        Assert.NotEqual(takes[0].S("sha256"),takes[1].S("sha256"));
        Assert.Equal(3,film.Audition().Reused);
        Assert.Equal(2,film.Calls);
    }

    [Fact]
    public void RestoreTheSavedClockWithoutReplacingAnyAuthoredTranslationOrApproval()
    {
        using var p=new PlanningProject(31);
        Files.Write(p.Ctx.PathTo("gia.toml"),$"[paths]\narchive = \"{p.Root}/archive\"\ncorner = \"{p.Root}/history\"\n");
        string path(string name)=>p.Ctx.PathTo("archive","part31",name);
        Files.Write(path("SCRIPT.md"),"Original words");
        Files.Write(path("PROMPT.md"),"Original brief");
        Files.Write(path("voices.json"),"{\"lines\":{}}");
        Files.Write(path("cues.json"),"{\"cameras\":{},\"actions\":[]}");
        Files.Write(path("performance.json"),"{\"events\":[]}");
        Files.Write(path("approved.json"),"[]");
        Files.Write(path("take-decisions.json"),"{\"choices\":{}}");
        Files.Write(path("checks/review-notes.txt"),"An earlier review");
        Files.Write(p.Ctx.PathTo("history","films","part31.md"),"# Part 31 • The Corner • Earlier");
        Assert.Equal(3,p.Run("convert","31","--records").Code);
        Assert.False(File.Exists(p.FileAt("out/approved.json")));
        Files.Write(p.FileAt("script.md"),"The words");
        Files.Write(p.FileAt("card.md"),"# Part 31 • GIA • Remake");
        Files.Write(p.FileAt("scene.lua"),"local scene={} return scene\n");
        Files.Write(p.FileAt("voices.lua"),"return {lines={}}\n");
        Files.Write(p.FileAt("notes.md"),"The new cut");
        Files.Write(p.FileAt("brief.md"),"More detail");
        var authored=Directory.EnumerateFiles(p.Film).ToDictionary(x=>x,Files.Sha);
        Assert.Equal(3,p.Run("convert","31").Code);
        Assert.False(File.Exists(p.FileAt("out/approved.json")));
        p.Ok("convert","31","--records");
        Contracts.Validate(p.Ctx,31);
        Assert.Equal(File.ReadAllText(path("performance.json")),File.ReadAllText(p.FileAt("out/saved-times.json")));
        Assert.Equal(File.ReadAllText(path("approved.json")),File.ReadAllText(p.FileAt("out/approved.json")));
        Assert.Equal(File.ReadAllText(path("take-decisions.json")),File.ReadAllText(p.FileAt("out/take-decisions.json")));
        Assert.False(File.Exists(p.FileAt("out/checks/release/approval.json")));
        p.Ok("convert","31","--records");
        Assert.Equal(authored,Directory.EnumerateFiles(p.Film).ToDictionary(x=>x,Files.Sha));
        Files.Write(p.FileAt("out/approved.json"),"a new selection");
        Assert.Equal(3,p.Run("convert","31","--records").Code);
        Assert.Equal("a new selection",File.ReadAllText(p.FileAt("out/approved.json")));
    }
}
