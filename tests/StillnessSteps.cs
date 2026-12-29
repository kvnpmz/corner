using Reqnroll;
using System.Text.Json.Nodes;

namespace Gia.Tests;

[Binding]
[Scope(Feature = "Produce and inspect a cut without losing previous work")]
public sealed class StillnessSteps
{
    readonly JsonObject shot = Data.Object(new {id="pause",start=0,end=30});
    bool lost, black, exposure;
    JsonArray warnings = [];
    Exception? failure;

    [Given("an undeclared one-second still with no expected motion")]
    public void Still() => Assert.False(shot.ContainsKey("hold"));

    [Given("the same still fully covered by a reasoned hold")]
    public void Held() => shot["hold"] = Data.Object(new {start=0,end=30,why="Watch him wait."});

    [Given("a hold where fresh reference pictures show lost visible motion")]
    public void Lost()
    {
        Held();
        lost = true;
    }

    [Given("a black frame with white subtitles")]
    public void Black() => black = true;

    [When("the picture is checked separately from the captions")]
    public void Inspect()
    {
        var board = new JsonObject {["shots"] = new JsonArray(shot)};
        var cameras = Enumerable.Repeat(new CameraRow("pause",new(0,1,2),new(0,1,0),40),30).ToArray();
        var track = new SubtitleTrack([Data.Object(new {start=0,end=15,text="No."})],board.A("shots"));
        byte[] rgb = new byte[720*1280*3];
        if (!black)
            for (int i=0;i<rgb.Length;i++) rgb[i] = (byte)(i/3%720<360 ? 80 : 196);
        var clean = Stillness.Luma(rgb,720,1280);
        var marked = Stillness.Luma(track.Burn(rgb,720,0),720,1280);
        Assert.False(marked.AsSpan().SequenceEqual(clean));
        var text = track.Hidden(0,320,180);
        var (spread,dark,light) = Stillness.Exposure(marked.Where((_,i) => !text[i]).ToArray());
        exposure = Stillness.Suspect(spread,dark,light);
        Assert.Equal(black,exposure);
        var runs = new Stillness.Runs([0]);
        byte[] Image(int f) => f < 15 ? marked : clean;
        for (int f=0;f<30;f++) runs.Add(f,Image(f),track.Hidden(f,320,180));
        runs.Close(30);
        Assert.Equal([0,30],Assert.Single(runs.Found));
        var quiet = Stillness.Quiet(board,cameras,track,runs.Found,Image,[]);
        Assert.Empty(quiet.Frozen);
        warnings = quiet.Unexplained;
        var frames = Stillness.Moments(0,30);
        var movie = frames.ToDictionary(f => f,Image);
        var scene = frames.ToDictionary(f => f,_ => clean.ToArray());
        if (lost) scene[29].AsSpan(0,180*10).Fill(24);
        failure = Record.Exception(() => Screening.Moving(_ => "pause",track,runs.Found,movie,scene));
    }

    [Then("flag it for review without failing it")]
    public void Warning()
    {
        Assert.Null(failure);
        Assert.Equal("pause",Assert.Single(warnings).Obj().S("shot"));
    }

    [Then("suppress the undeclared still warning")]
    public void Suppressed()
    {
        Assert.Null(failure);
        Assert.Empty(warnings);
    }

    [Then("fail the screening")]
    public void Failed()
    {
        Assert.Empty(warnings);
        Assert.Contains("scene moves in shot pause",Assert.IsType<Failure>(failure).Message);
    }

    [Then("flag exposure")]
    public void Exposure() => Assert.True(exposure);
}
