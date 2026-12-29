using static Gia.Tests.BatchWorld;

namespace Gia.Tests;

public sealed class BatchRecoveryTests
{
    [Fact]
    public void FailurePreservesLastLogsAndMakesTheNextChatResumeProduction()
    {
        using var w=new BatchWorld();
        w.Set("fail-Make-54","1");
        w.Set("fail-Write-55","1");
        w.Ready();
        w.Ok("run",Name);
        var batch=w.Finish();
        Assert.All(batch.O("episodes"),k=>Assert.NotNull(k.Value!["finished"]));
        Assert.Equal(3,w.Calls("Make ").Length);
        Assert.Contains("Production already started",w.Text("Make-54.prompts"));
        Assert.Contains("making the film took more than one try",w.Report());
        Assert.Contains("usage limit reached",File.ReadAllText(w.Hands(54,"3_build.try1.txt")));
        Assert.Contains("usage limit reached",File.ReadAllText(w.Hands(55,"1_writing.try1.txt")));
        Assert.Contains("done",File.ReadAllText(w.Hands(54,"3_build.txt")));
        Assert.Contains("sample note",File.ReadAllText(w.Hands(54,"3_build.try1.err")));
    }

    [Fact]
    public void OneStoppedFilmCanResumeWithoutRepeatingItsScriptOrAnyOtherFilm()
    {
        using var w=new BatchWorld();
        w.Set("fail-Plan-54","9");
        w.Ready();
        w.Ok("run",Name);
        var batch=w.Finish();
        Assert.Contains("failed 2 times",batch.O("episodes").O("54").S("stopped"));
        Assert.NotNull(batch.O("episodes").O("55")["finished"]);
        Assert.Equal(1,w.Run("status",Name).Code);
        Assert.Contains("1 of 2 review movies are ready",w.Report());
        w.Clear("fail-Plan-54");
        w.Ok("run",Name);
        var resumed=w.Finish();
        Assert.All(resumed.O("episodes"),k=>Assert.NotNull(k.Value!["finished"]));
        Assert.Single(w.Calls("Write 54 "));
        Assert.Single(w.Calls("Make 55 "));
        Assert.Equal(3,w.Calls("Plan 54 ").Length);
        Assert.NotEmpty(resumed.O("episodes").O("54").A("earlier"));
    }

    [Fact]
    public void QuickServiceFailuresCausePausesInsteadOfUsingTheTwoAttempts()
    {
        using var w=new BatchWorld();
        w.Change("quick_seconds=0","quick_seconds=60");
        w.Set("fail-Write-54","4");
        w.Ready();
        w.Ok("run",Name);
        var mine=w.Finish().O("episodes").O("54");
        Assert.NotNull(mine["finished"]);
        Assert.Equal(4,mine.A("tries").Count(t=>t.Obj().B("quick")));
        Assert.Equal(0,BatchRunner.Tries(mine,"write"));
        Assert.Contains("ended after",File.ReadAllText(w.InBatch("log.txt")));
    }

    [Fact]
    public void ACompetingWriterUsesNoAttemptAndDoesNotBlockTheOtherFilm()
    {
        using var w=new BatchWorld();
        w.Ready();
        using (w.Store.Lock("produce54"))
        {
            Assert.Equal(BatchHands.Busy,w.Run("produce","54","write").Code);
            w.Ok("run",Name);
            w.Until(()=>w.Calls("Write 55 ").Length==1 && File.ReadAllText(w.InBatch("log.txt")).Contains("already busy"));
            Assert.Empty(w.Calls("Write 54 "));
            Assert.False(File.Exists(w.Plans.Script(54)));
        }
        var mine=w.Finish().O("episodes").O("54");
        Assert.Single(w.Calls("Write 54 "));
        Assert.Equal(4,mine.A("tries").Count);
        Assert.All(mine.A("tries"),t=>Assert.True(t.Obj().B("ok")));
    }

    [Fact]
    public void SupervisorCanDieDuringEveryStageAndEachChatStillHappensOnlyOnce()
    {
        using var w=new BatchWorld();
        w.Set("delay",".85");
        w.Ready();
        foreach (string kind in new[]{"Write","Plan","Make"})
        {
            w.Ok("run",Name);
            w.Until(()=>w.Rows("starts").Any(line=>line.StartsWith(kind+" ",StringComparison.Ordinal)));
            w.Interrupt();
        }
        w.Ok("run",Name);
        w.Finish();
        foreach (string kind in new[]{"Write","Plan","Make"})
            foreach (int n in new[]{54,55})
                Assert.Single(w.Calls($"{kind} {n} "));
        Assert.Equal([0],w.Looks(54));
        Assert.Equal([0],w.Looks(55));
    }

    [Fact]
    public void StopDuringTheLookRequiresAnotherLookAndKeepsBothMovies()
    {
        using var w=new BatchWorld();
        w.Set("look_seconds","5");
        w.Ready();
        w.Ok("run",Name);
        w.Until(()=>w.Looks(54).Length!=0 && w.Looks(55).Length!=0);
        w.Runner.Stop(Name,true);
        w.Until(()=>!w.Runner.Running(Name));
        Assert.All(w.Plans.Load(Name)!.O("episodes"),k=>Assert.Null(k.Value!["finished"]));
        w.Clear("look_seconds");
        w.Set("broken55","1");
        w.Ok("run",Name);
        Assert.All(w.Finish().O("episodes"),k=>Assert.NotNull(k.Value!["finished"]));
        Assert.Equal(2,w.Calls("Make ").Length);
        Assert.Equal([0,0],w.Looks(54));
        Assert.Equal([0,0,1],w.Looks(55));
    }

    [Fact]
    public void AManualStopInterruptsPlanningAndKeepsCompletedScripts()
    {
        using var w=new BatchWorld();
        w.Set("slow-Plan","6");
        w.Ready();
        w.Ok("run",Name);
        w.Until(()=>w.Rows("starts").Count(l=>l.StartsWith("Plan "))==2);
        w.Until(()=>File.Exists(w.Hands(54,"2_planning.txt")) && File.ReadAllText(w.Hands(54,"2_planning.txt")).Contains("working on Plan"));
        Assert.Contains("Stopping",w.Ok("stop",Name,"--now"));
        w.Until(()=>!w.Runner.Running(Name));
        Assert.Equal("interrupted",w.Runner.Standing(Name).Word);
        Assert.True(File.Exists(w.Plans.Script(54)));
        Assert.False(File.Exists(w.Plans.Brief(54)));
        w.Clear("slow-Plan");
        w.Ok("run",Name);
        w.Finish();
        Assert.Single(w.Calls("Write 54 "));
    }

    [Fact]
    public void AGracefulStopMayBeTakenBackBeforeCurrentChatsFinish()
    {
        using var w=new BatchWorld();
        w.Set("slow-Write","1.5");
        w.Ready();
        w.Ok("run",Name);
        w.Until(()=>w.Rows("starts").Length>=2);
        Assert.Throws<Failure>(()=>w.Runner.Drop(Name));
        Assert.Contains("No new chat",w.Ok("stop",Name));
        Assert.Contains("already running",w.Ok("run",Name));
        w.Finish();
        Assert.Empty(w.Runner.Drop(Name));
        Assert.Equal("proven",w.Records.Load(54)!.O("intended").S("lane"));
    }

    [Fact]
    public void AManualStopAlsoReachesANestedClientInItsOwnSession()
    {
        using var w=new BatchWorld();
        w.Set("detach-Write-54");
        w.Ready();
        w.Ok("run",Name);
        w.Until(()=>w.Rows("nested").Length==1);
        int pid=int.Parse(w.Text("nested").Trim());
        Assert.Equal(w.Root,Directory.ResolveLinkTarget($"/proc/{pid}/cwd",false)!.FullName);
        static bool Gone(int id)
        {
            try { return File.ReadAllText($"/proc/{id}/stat").Split(") ")[1][0]=='Z'; }
            catch (IOException) { return true; }
        }
        Assert.False(Gone(pid));
        w.Runner.Stop(Name,true);
        w.Until(()=>!w.Runner.Running(Name) && Gone(pid));
        Assert.Empty(w.Calls("Write 54 "));
    }

    [Fact]
    public void ATimeoutStopsTheClientPreservingItsPartialLog()
    {
        using var w=new BatchWorld(false);
        w.Set("slow-Write","5");
        var command=w.Client("produce","54","write");
        command.Environment["HANDS_OFF_WRITE_SECONDS"]=".55";
        Assert.Equal(1,Call(command).Code);
        Assert.Contains("working on Write-54",File.ReadAllText(w.Hands(54,"1_writing.txt")));
        Assert.Contains("ended with code 124",File.ReadAllText(w.Hands(54,"log.txt")));
        Assert.Equal("stopped",File.ReadAllText(w.Hands(54,"done")).Trim());
        Assert.False(File.Exists(w.Plans.Script(54)));
        Assert.False(w.Store.Held("produce54"));
    }

    [Fact]
    public void SupervisorKeepsTheBatchLockedThroughItsLastReport()
    {
        using var w=new BatchWorld();
        w.Set("delay_report","1");
        w.Ready();
        w.Ok("run",Name);
        w.Until(()=>w.Rows("reporting").Length>0);
        bool held=w.Runner.Running(Name);
        bool saved=File.Exists(w.InBatch(BatchSummary.FileName));
        w.Finish();
        Assert.False(saved);
        Assert.True(held);
        Assert.Contains("The batch is finished.",w.Report());
        Assert.DoesNotContain("The batch is running.",w.Report());
    }

    [Fact]
    public async Task DroppingWhileAReportIsWrittenCannotRecreateTheBatch()
    {
        using var w=new BatchWorld();
        w.Ready();
        w.Ok("run",Name);
        w.Finish();
        w.Set("delay_report",".8");
        using var reporting=System.Diagnostics.Process.Start(w.Client("report",Name))!;
        reporting.StandardInput.Close();
        var output=reporting.StandardOutput.ReadToEndAsync();
        w.Until(()=>w.Rows("reporting").Length>0);
        bool holding=w.Store.Held("prepare");
        w.Ok("drop",Name);
        using var limit=new CancellationTokenSource(TimeSpan.FromSeconds(7));
        await reporting.WaitForExitAsync(limit.Token);
        Assert.Equal(0,reporting.ExitCode);
        Assert.Contains("2 of 2 review movies",await output);
        Assert.True(holding);
        Assert.False(Directory.Exists(w.Plans.Home(Name)));
        var old=Assert.Single(Directory.EnumerateDirectories(w.Store.PathAt("batches"),Name+".dropped-*"));
        Assert.True(File.Exists(Path.Join(old,BatchSummary.FileName)));
    }
}
