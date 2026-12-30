using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class SceneTrialTests
{
    [Fact]
    public void DeepGenerationUsesTheRealWorkerAndEncoderQueues()
    {
        using var film = new SceneTrialFilm();
        var checks = film.Probe(deep:true);
        Assert.Equal(256,SceneTrials.Generated(checks,film.Show.Plan.Setup.House));
        Assert.Contains("direct.order",checks.Ran);
        Assert.InRange(checks.Count,259,263);
        Assert.Throws<Failure>(() => SceneTrials.Order(new JsonObject { ["first"]=-1,["count"]=2 }));
    }

    [Fact]
    public void AGeneratedFailureCanBeReplayedWithoutGeneratingAnythingElse()
    {
        using var film = new SceneTrialFilm();
        CameraRow[] Wrong(ScenePlan plan)
        {
            var rows = Directions.CameraFrames(plan);
            rows[^1] = rows[^1] with { Eye=(3,1,3) };
            return rows;
        }
        var house = film.Show.Plan.Setup.House;
        var checks = film.Probe();
        var fault = Assert.Throws<FailedCase>(() => checks.Property("direct.scene",SceneTrials.Cases(),
            sample => SceneTrials.Trial(sample.Obj(),house,Wrong)));
        Assert.Contains("camera endpoints",fault.Message);
        var replay = film.Probe(replay:true);
        Assert.Equal(1,SceneTrials.Generated(replay,house));
        replay.Complete();
    }

    [Fact]
    public void SilentCustomRigWithAOneFrameOpeningStillGetsItsCameraAndMixChecked()
    {
        using var film = new SceneTrialFilm(silent:true);
        film.Soundtrack();
        var checks = film.Probe();
        film.Timeline.Generated(checks);
        film.Timeline.Playback(checks,film.Play,null);
        Assert.Equal(64,film.Timeline.Scenes);
        Assert.Equal(0,film.Timeline.Variations);
        Assert.DoesNotContain("direct.duration",checks.Ran);
        Assert.DoesNotContain("direct.readback",checks.Ran);
        Assert.Contains("direct.frame",checks.Ran);
    }

    [Theory]
    [InlineData(1500)]
    [InlineData(1800)]
    public void InventedEditsAtBothLengthLimitsLeaveTheOriginalUntouched(int frames)
    {
        using var film = new SceneTrialFilm(frames,true);
        var unchanged = film.Events.DeepClone();
        var checks = film.Probe();
        film.Timeline.Generated(checks);
        Assert.True(film.Timeline.Variations > 0);
        Assert.True(film.Timeline.Unfit > 0);
        Assert.Equal(12,film.Timeline.Unfit+film.Timeline.Variations);
        Assert.Equal(frames,film.Play.Frames);
        Assert.True(JsonNode.DeepEquals(unchanged,film.Events));
        var moved = VideoCheck.ResizeLine(film.Events,0,2);
        var (art,speaking) = film.Timeline.Mouths(moved,frames+2);
        Assert.Equal(art["G"][9],art["G"][11]);
        Assert.NotSame(art["G"][9],art["G"][11]);
        Assert.True(speaking["M"][22]);
        Assert.False(speaking["M"][21]);
        Assert.Equal(film.Show.Articulation["M"][20],art["M"][22]);
        moved[0].Obj()["id"] = "other";
        Assert.Contains("take order",Assert.Throws<Failure>(() => film.Timeline.Mouths(moved,frames+2)).Message);
    }

    [Fact]
    public void ReuseLeavesLiveChecksAndPreviouslySavedExamplesActive()
    {
        using var film = new SceneTrialFilm();
        var checks = film.Probe();
        film.Timeline.Generated(checks,reuseTiming:true);
        if (!Kept.Fresh)
        {
            Assert.Contains("retimed=retained",film.Timeline.Summary());
            film.Timeline.Gap(_ => throw new Failure("unnecessary timing probe"),film.Events);
        }
        Wave.WriteFloat(film.Mix,new float[32]);
        Assert.Contains("48 kHz stereo",Assert.Throws<Failure>(() => film.Timeline.Playback(checks,film.Play,null)).Message);
        checks.Save("direct.duration",Data.Object(new { line="say",delta=1 }));
        var again = new SceneChecks(film.Context,film.Show);
        var replay = film.Probe(replay:true);
        again.Generated(replay,reuseTiming:true);
        replay.Complete();
        Assert.Equal(1,again.Variations);
        Assert.Equal(0,again.Scenes);
    }

    [Fact]
    public void MovingTheActualSpeechOntoASilentReplyFails()
    {
        using var film = new SceneTrialFilm(fixedPeak:true);
        var delayed = film.Events.DeepClone().Arr();
        VideoCheck.Retime(delayed[1].Obj(),1);
        Assert.Contains("silent mouth",Assert.Throws<Failure>(() => film.Timeline.Gap(film.Board,delayed)).Message);
        using var fixedFilm = new SceneTrialFilm();
        fixedFilm.Timeline.Gap(fixedFilm.Board,delayed);
        Assert.Equal(1,fixedFilm.Timeline.Variations);
        var stale = fixedFilm.Board(delayed);
        stale.A("shots")[0].Obj()["camera"] = "old";
        var fault = Assert.Throws<Failure>(() => fixedFilm.Timeline.Gap(_ => stale,delayed));
        Assert.Contains("retimed board disagrees",fault.Message);
    }
}
