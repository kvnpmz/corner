using static Gia.Tests.BatchWorld;

namespace Gia.Tests;

public sealed class BatchRepairTests
{
    [Theory]
    [InlineData(1,null,1,"* A fresh viewer found none.")]
    [InlineData(9,null,2,"* Still broken at 0:03.")]
    [InlineData(1,"wordless",0,"* Still broken at 0:03.")]
    [InlineData(0,"blind",0,"* Nobody could check this version.")]
    public void RepairTwiceAtMostAndOnlyWithSpecificNotes(int broken,string? problem,int repairs,string answer)
    {
        using var w=new BatchWorld();
        w.Set("broken54",broken.ToString());
        if (problem!=null) w.Set(problem);
        w.Ready();
        w.Ok("run",Name);
        var batch=w.Finish();
        Assert.Equal(repairs,w.Calls("Continue ").Length);
        Assert.Equal(Enumerable.Range(0,repairs+1),w.Looks(54));
        Assert.Equal([0],w.Looks(55));
        Assert.Contains(answer,w.Report());
        Assert.Equal(Files.Sha(w.At("films/54/out/candidate.mp4")),batch.O("episodes").O("54").O("finished").S("sha256"));
        if (repairs!=0)
        {
            Assert.Contains(w.Rows("starts"),s=>s.StartsWith("Continue ") && s.Contains(" codex-acp gpt-6.3-astra "));
            string prompt=w.Text("Continue-54.prompts");
            Assert.StartsWith("Continue Studio Sample Part 54 with the notes below.",prompt);
            Assert.Contains("Gus, right sleeve: it ends in a hollow ring.",prompt);
            Assert.DoesNotContain("RESULT",prompt);
            Assert.Equal(repairs,Directory.EnumerateFiles(w.Store.PathAt("hands_off","part54"),"broken_*.txt").Count());
        }
        if (repairs==2) Assert.True(File.Exists(w.Hands(54,"4_repair.try1.txt")));
    }

    [Fact]
    public void AnotherPersonsRevisionIsNeverOverwritten()
    {
        using var w=new BatchWorld();
        w.Ready();
        w.Ok("run",Name);
        var first=w.Finish();
        var before=first.O("episodes").O("54").O("finished").S("sha256");
        w.Set("changes.txt","Put the lamp back on the desk.");
        for (int i=1;i<=2;i++)
        {
            w.Ok("revise","54",w.At("changes.txt"));
            Assert.Contains("Put the lamp back",File.ReadAllText(w.Hands(54,$"revision_{i}_kickoff.txt")));
        }
        Assert.Contains(w.Rows("starts"),s=>s.Contains(" codex-acp gpt-6.3-astra ") && s.EndsWith("Continue Studio Sample Part 54 round 2"));
        string sha=Files.Sha(w.At("films/54/out/candidate.mp4"));
        Assert.NotEqual(before,sha);
        w.Ok("run",Name);
        Assert.Equal(2,w.Calls("Make ").Length);
        var report=w.Ok("report",Name);
        Assert.Contains("It was changed after this batch finished it.",report);
        Assert.Contains(sha,report);
        Assert.Equal([54],w.Records.Refresh().Undescribed);
        Assert.Equal("out of date",w.Records.State(w.Records.Load(54)));
        Assert.Equal("current",w.Records.State(w.Records.Load(55)));
    }

    [Fact]
    public void AskAgainOnceForAnInvalidDescriptionAndLeaveEvidenceWhenBothFail()
    {
        using var w=new BatchWorld();
        w.Change("codex-acp","claude-acp");
        w.Change("gpt-6.3-astra","sonnet");
        w.Set("sloppy");
        w.Ready();
        w.Ok("run",Name);
        w.Finish();
        Assert.Equal(2,w.Calls("Describe 54 ").Length);
        Assert.Contains("\"family\" is \"something new\"",w.Text("Describe-54.prompts"));
        Assert.Contains(w.Rows("starts"),s=>s.Contains("claude-acp sonnet 1 Describe Studio Sample Part 54"));
        Assert.Equal("current",w.Records.State(w.Records.Load(54)));
        Assert.Contains("Why are you late?",w.Text("Describe-54.evidence"));
        Assert.Contains("opening.jpg",w.Text("Describe-54.evidence"));
        Assert.Contains("story.jpg",w.Text("Describe-54.evidence"));
        Assert.Contains(w.Rows("pictures"),line=>line.Contains("tile=4x2") && line.Contains("eq(n\\,45)"));
        Assert.Contains(w.Rows("pictures"),line=>line.Contains("tile=4x4") && line.Contains("eq(n\\,150)"));
        Assert.False(Directory.Exists(w.Store.PathAt("describe","part54")));
        var record=w.Records.Load(55)!;
        record["described"]=null;
        w.Records.Save(record);
        w.Set("fail-Describe-55","10");
        var result=w.Run("describe",Name);
        Assert.Equal(1,result.Code);
        Assert.Contains("left nothing usable",result.Stdout);
        Assert.Equal(4,w.Calls("Describe 55 ").Length);
        Assert.Equal(2,w.Calls("Describe 54 ").Length);
        foreach (var f in new[]{"film.md","chat1.txt","chat2.txt","opening.jpg","story.jpg"})
            Assert.True(File.Exists(w.Store.PathAt("describe","part55",f)));
        w.Clear("fail-Describe-55");
        Assert.Contains("Described Part 55",w.Ok("describe","--missing"));
        Assert.Contains("Every finished film",w.Ok("describe","--missing"));
    }

    [Fact]
    public void AChangedCutCannotReceiveAnEarlierDescription()
    {
        using var w=new BatchWorld(false);
        w.Set("slow-Describe",".7");
        w.Ok("produce","53");
        using var chat=System.Diagnostics.Process.Start(w.Client("describe","53"))!;
        chat.StandardInput.Close();
        w.Until(()=>File.Exists(w.At("Describe-53.prompts")));
        w.Set("films/53/out/candidate.sha256",new string('c',64)+"  candidate.mp4");
        Assert.True(chat.WaitForExit(9000));
        Assert.Equal(1,chat.ExitCode);
        Assert.Contains("changed while the film was being described",chat.StandardOutput.ReadToEnd());
        Assert.Null(w.Records.Load(53)!["described"]);
    }
}
