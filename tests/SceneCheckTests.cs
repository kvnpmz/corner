using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class SceneCheckTests
{
    [Fact]
    public void ASubtitleDoesNotContributeToTheExposureOfItsBackground()
    {
        const int height = 320, width = 180;
        byte[] pixels = new byte[height*width*3];
        var track = new SubtitleTrack(Data.Array(new[] { new { text="Look here",start=9,end=10 } }),
            Data.Array(new[] { new { id="start",start=0,end=30 } }));
        Assert.Contains("solid frame",Assert.Throws<Failure>(() => SceneChecks.Exposure(track,9,pixels)).Message);
        Array.Fill(pixels,(byte)255,0,width*32*3);
        Assert.Contains("black=90.0%",SceneChecks.Exposure(track,10,pixels));
        Array.Fill(pixels,(byte)113,width*32*3,width*288*3);
        Assert.Null(SceneChecks.Exposure(track,10,pixels));
        var mask = track.Hidden(9,height,width);
        for (int i = 0; i < mask.Length; i++) Array.Fill(pixels,mask[i] ? (byte)255 : (byte)113,i*3,3);
        Assert.Contains("spread=0.0",SceneChecks.Exposure(track,9,pixels));
        Assert.Null(SceneChecks.Exposure(track,10,pixels));
    }

    [Fact]
    public void CheckTheExactInterleavedSampleWhereClippingBegins()
    {
        using var film = new SceneTrialFilm();
        void Read() => SceneChecks.CheckMix(film.Mix,1);
        void Clipped() => Assert.Contains("sample 100 channel 1",Assert.Throws<Failure>(Read).Message);
        foreach (var (bits,bad) in new[] { (16,-32768),(24,-8388608),(24,8388607),(32,int.MinValue),(32,2147483392) })
        {
            film.Pcm(bits);
            Read();
            film.Pcm(bits,100,1,bad);
            Clipped();
        }
        film.Pcm(32,100,1,2147483391);
        Read();
        var data = new float[3200];
        foreach (float bad in new[] { float.NaN,float.PositiveInfinity,1.1f,-1.1f })
        {
            data[201] = bad;
            Wave.WriteFloat(film.Mix,data);
            Clipped();
        }
        data[201] = 1;
        data[200] = -1;
        Wave.WriteFloat(film.Mix,data);
        Read();
        Wave.WriteFloat(film.Mix,data,44100);
        Assert.Contains("48 kHz stereo",Assert.Throws<Failure>(Read).Message);
        Wave.WriteMono(film.Mix,data);
        Assert.Contains("48 kHz stereo",Assert.Throws<Failure>(Read).Message);
        Wave.WriteFloat(film.Mix,data[..^2]);
        Assert.Contains("48 kHz stereo",Assert.Throws<Failure>(Read).Message);
    }

    [Fact]
    public void ReadbackJitterIsLimitedBothInAreaAndInMeanError()
    {
        var image = new byte[180*320*3];
        byte[] Original(int frame) => new byte[image.Length];
        void Check() => SceneChecks.CompareReadbacks(0,1,[(0,image)],Original);
        image[0] = 5;
        Check();
        Array.Fill(image,(byte)255,0,12);
        Check();
        image[12] = 9;
        Assert.Contains("pixels=5",Assert.Throws<Failure>(Check).Message);
        Array.Fill(image,(byte)1);
        Assert.Contains("pixels=0",Assert.Throws<Failure>(Check).Message);
        Assert.Throws<Failure>(() => SceneChecks.CompareReadbacks(0,2,[(0,image)],Original));
        Assert.Throws<Failure>(() => SceneChecks.CompareReadbacks(0,1,[(0,[1,1,1])],Original));
    }

    [Fact]
    public void VoiceMouthAndBlinkControlsCannotBeForged()
    {
        using var film = new SceneTrialFilm();
        var (moved,speaking) = film.Timeline.Mouths(film.Events,film.Play.Frames);
        var live = film.Show.Animation;
        void Check() => SceneChecks.CheckMouth("G",live,moved["G"],speaking["G"]);
        Check();
        moved["G"][50][0] = .1;
        Assert.Contains("outside a take",Assert.Throws<Failure>(Check).Message);
        moved["G"][50][0] = 0;
        live.Silent["G"][4] = .1;
        Assert.Contains("during speech",Assert.Throws<Failure>(Check).Message);
        live.Silent["G"][4] = 0;
        live.Actors["G"][2][live.Slots["blink"]] = 1.001;
        Assert.Contains("blink",Assert.Throws<Failure>(Check).Message);
        live.Actors["G"][2][live.Slots["blink"]] = double.NaN;
        Assert.Contains("nonfinite",Assert.Throws<Failure>(Check).Message);
    }

    [Fact]
    public void ThePreparedReceiptAndCuePeaksAreIndependentOfTheCompiledPerformance()
    {
        using var film = new SceneTrialFilm();
        var stale = film.Show.Plan with { Beats=film.Show.Plan.Beats.DeepClone().Obj() };
        stale.Beats.O("answer")["peak"] = 51;
        Assert.Contains("expected frame 50",Assert.Throws<Failure>(() => Timeline.Anchors(stale)).Message);
        film.Soundtrack();
        film.Timeline.Playback(film.Probe(),film.Play,null);
        Files.Write(Files.Inside(film.Context.Out,"direction.json"),"{}");
        foreach (var key in Mixer.Layers.Where(k => k != "mix"))
            Files.Write(Files.Inside(film.Context.Out,"audio",key+".wav"),"stand-in");
        Files.Save(Files.Inside(film.Context.Out,"audio","sources.json"),new JsonArray());
        var binding = Directed.Binding(film.Context);
        binding["mix"] = "older";
        Files.Save(Files.Inside(film.Context.Out,"prepared.json"),binding);
        var ex = Assert.Throws<Failure>(() => film.Timeline.Playback(film.Probe(),film.Play,null));
        Assert.Contains("mix or direction changed",ex.Message);
    }
}
