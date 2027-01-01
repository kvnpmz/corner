using static Gia.Tests.BatchWorld;

namespace Gia.Tests;

public sealed class BatchRepairTests
{
    [Fact]
    public void AskAgainOnceForAnInvalidDescriptionAndLeaveEvidenceWhenBothFail()
    {
        using var w=new BatchWorld();
        w.Change("codex-acp","claude-acp");
        w.Change("gpt-6.3-astra","sonnet");
        w.Set("sloppy");
        w.Ready();
        w.Finished();
        Assert.Contains("Described Parts 54 and 55.",w.Ok("describe",Name));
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
        w.Cut(53);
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
