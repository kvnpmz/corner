using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class StillnessTests
{
    [Fact]
    public void CutsAndABlinkBreakAnOtherwiseLockedShot()
    {
        byte[] grid = Enumerable.Repeat((byte)112,180*320).ToArray();
        var blink = grid.ToArray();
        for (int y=100;y<105;y++) foreach (int x in new[] {75,95}) blink.AsSpan(y*180+x,9).Fill(12);
        var runs = new Stillness.Runs([0,60]);
        for (int f=0;f<100;f++) runs.Add(f,f is >=74 and <80 ? blink : grid);
        runs.Close(100);
        Assert.Equal("0-60,60-74,80-100",string.Join(',',runs.Found.Select(r => string.Join('-',r))));
        Assert.Equal([0,19,39,59],Stillness.Moments(0,60));
        var first = Stillness.Moments(0,60).ToDictionary(f => f,_ => grid);
        var fresh = first.ToDictionary();
        fresh[59] = blink;
        var failure = Assert.Throws<Failure>(() => Screening.Moving(_=>"wait",new([],[]),[[0,60]],first,fresh));
        Assert.Contains("frames 0 to 59",failure.Message);
        Assert.True(Screening.Moving(_=>"wait",new([],[]),[[0,60]],fresh,fresh)[0].Obj().N("sceneChange") > 2);
    }

    [Fact]
    public void ACameraStepRequiresChangeAndAHoldExcusesOnlyItsOwnFrames()
    {
        var shot = Data.Object(new {id="wait",start=0,end=60});
        var board = new JsonObject {["shots"]=new JsonArray(shot)};
        var camera = new CameraRow("wait",new(0,1.2,4),new(0,1,0),34);
        var pushed = camera with {Eye = new(0,1.2,3.2)};
        var cameras = Enumerable.Range(0,60).Select(f => f < 30 ? camera : pushed).ToArray();
        var detail = Enumerable.Range(0,180*320).Select(i => (byte)(i%180/5%2 == 1 ? 200 : 32)).ToArray();
        var quiet = Stillness.Quiet(board,cameras,new([],[]),[[0,60]],_=>detail,Enumerable.Range(1,59));
        Assert.Equal([0,60],Assert.Single(quiet.Frozen));
        Assert.Equal([30],quiet.Repeats.ToArray());
        Assert.Empty(quiet.Unexplained);
        shot["hold"] = Data.Object(new {start=0,end=20,why="He has no answer."});
        Array.Fill(cameras,camera);
        var held = Stillness.Quiet(board,cameras,new([],[]),[[0,60]],_=>detail,[]);
        Assert.Equal(20,Assert.Single(held.Unexplained).Obj().I("start"));
        Assert.Equal(0,Stillness.CameraChange(detail,camera,camera));
        Assert.Equal(0,Stillness.CameraChange(new byte[detail.Length],camera,pushed));
    }

    [Fact]
    public void RepeatsOutsideStillStretchesIncludeBothEnds()
    {
        var checks = Data.Object(new {still_ranges = new[]{new[]{10,40}},duplicate_frames = new int[]{5,11,25,39,50}});
        Assert.Equal([5,50],Screening.Repeated(checks));
        var sample = Screening.Repeated(Data.Object(new {duplicate_frames=Enumerable.Range(0,200).Select(i=>2*i+1)}));
        Assert.Equal((24,1,399),(sample.Length,sample[0],sample[^1]));
    }

    [Fact]
    public void GlobalAgreementCannotHideASmallInventedMark()
    {
        byte[] baseImage = new byte[720*1280*3];
        var altered = baseImage.ToArray();
        for (int y=80;y<120;y++) altered.AsSpan((y*720+40)*3,40*3).Fill(80);
        var mark = Assert.Throws<Failure>(() => Screening.Matched(4,altered,baseImage));
        Assert.Contains("near x 60, y 100",mark.Message);
        Array.Fill(altered,(byte)5);
        Assert.Contains("live reference",Assert.Throws<Failure>(() => Screening.Matched(4,altered,baseImage)).Message);
        Array.Fill(altered,(byte)4);
        var same = Screening.Matched(4,altered,baseImage);
        Assert.Equal(4,same.N("p99"));
        Assert.Equal(4,same.N("meanRGB"));
    }
}
