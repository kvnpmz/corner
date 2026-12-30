using System.Buffers.Binary;
using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class MovieCheckTests
{
    [Fact]
    public void NeitherAnInvalidLoudnessSummaryNorAQuietPeakCanConcealAnotherProblem()
    {
        string valid = "  I:  -15.1 LUFS\n  Peak:  -1.5 dBFS\n";
        Assert.Equal((-15.1,-1.5),Mixer.LoudnessSummary(valid));
        foreach (string broken in new[] { "",valid.Split('\n')[0],valid.Replace("-1.5","-inf"),valid.Replace("-15.1","nan") })
            Assert.Contains("loudness.txt",Assert.Throws<Failure>(() => Mixer.LoudnessSummary(broken)).Message);
        var (c,_) = RatchetTests.Sample();
        c["integrated_LUFS"] = -20;
        c["true_peak_dBTP"] = -.5;
        c.A("sync_windows")[1]!["delay_samples"] = 2;
        c.A("sync_windows")[1]!["correlation"] = .8;
        c["near_freeze_ranges"] = Data.Array(new[] { new[] { 2,14 } });
        Assert.Equal(["Loudness or peak headroom","PCM to AAC synchronization","near_freeze_ranges"],MovieCheck.Failures(c));
        Assert.Contains("the picture never changes, frames 2 to 13. See gia review 26 --frames 2:14:1 --sheet",
            MovieCheck.Pictured(26,20,"near_freeze_ranges",c.A("near_freeze_ranges")));
        Assert.Equal("the picture jumps inside a shot, frames 9, 40 to 41. See gia review 26 --frames 8,9,39,40,41 --sheet",
            MovieCheck.Pictured(26,90,"large_changes",new JsonArray(9,40,41)));
        Assert.EndsWith("frames 1, 3, 5, 7 and 1 more places. See gia review 26 --frames 1:2:1 --sheet --movie clips/draft.mp4",
            MovieCheck.Pictured(26,90,"suspect_exposure",new JsonArray(1,3,5,7,9),"clips/draft.mp4"));
    }

    [Fact]
    public void CompareTimestampsWithoutDriftOrRounding()
    {
        var pts = Data.Array(Enumerable.Range(0,1800).Select(f => new { pts = f*512 }));
        MovieCheck.Clock("1/15360",pts,1800);
        MovieCheck.Clock("2/30720",pts,1800);
        pts[720]!["pts"] = 720*512+1;
        Assert.Equal("Video presentation clock error 1/15360 s",Assert.Throws<Failure>(() => MovieCheck.Clock("1/15360",pts,1800)).Message);
        pts[720]!["pts"] = long.MinValue;
        Assert.Throws<Failure>(() => MovieCheck.Clock("1/15360",pts,1800));
        Assert.Throws<Failure>(() => MovieCheck.Clock("1/15360",pts,1799));
        Assert.Throws<Failure>(() => MovieCheck.Clock("1/0",pts,1800));
        Assert.Throws<Failure>(() => MovieCheck.Clock("0/1",pts,1800));
    }

    [Fact]
    public void OnlyTheFirstMediaOrMovieBoxDecidesFaststart()
    {
        string path = Path.Combine(Program.Home,".build","tmp",Path.GetRandomFileName());
        try
        {
            byte[] media = [0,0,0,8,.."mdat"u8];
            byte[] movie = [0,0,0,8,.."moov"u8];
            byte[] extended = [0,0,0,1,.."free"u8,0,0,0,0,0,0,0,16];
            File.WriteAllBytes(path,[..extended,..movie,..media]);
            Assert.True(MovieCheck.Faststart(path));
            File.WriteAllBytes(path,[..extended,..media,..movie]);
            Assert.False(MovieCheck.Faststart(path));
            File.WriteAllBytes(path,extended[..12]);
            Assert.False(MovieCheck.Faststart(path));
            BinaryPrimitives.WriteUInt64BigEndian(extended.AsSpan(8),ulong.MaxValue);
            File.WriteAllBytes(path,[..extended,..movie]);
            Assert.False(MovieCheck.Faststart(path));
            File.WriteAllBytes(path,[0,0,0,0,.."free"u8,..movie]);
            Assert.False(MovieCheck.Faststart(path));
        }
        finally { File.Delete(path); }
    }

    [Fact]
    public void RecoveredDelaysHaveTheSignOfTheDecodedSignal()
    {
        const int length = 1357;
        int[] delays = [-4,-1,2];
        float[] pcm = new float[2*(2048+3*length)];
        float[] decoded = new float[pcm.Length+1024];
        var noise = new Random(91);
        for (int f = 0; f < length*3; f++)
        {
            int start = 1024+f, to = start+delays[f/length];
            for (int ch = 0; ch < 2; ch++)
                decoded[2*to+ch] = pcm[2*start+ch] = noise.NextSingle()-.5f;
        }
        var sync = MovieCheck.Sync(pcm,decoded);
        Assert.Equal(delays,sync.A("pcm_to_aac_delay_samples").Select(Data.Int));
        Assert.Equal(512,sync.I("decoded_samples_including_padding")-sync.I("mix_samples_per_channel"));
        var windows = sync.A("sync_windows").Select(Data.Obj).ToArray();
        Assert.Equal(3,windows.Length);
        for (int i = 0; i < windows.Length; i++)
        {
            Assert.Equal(1024+i*length,windows[i].I("start_sample"));
            Assert.Equal(length,windows[i].I("length"));
            Assert.Equal(1.0,windows[i].N("correlation"),12);
        }
        Assert.Throws<Failure>(() => MovieCheck.Sync(pcm,pcm[..^2050]));
        Assert.Throws<Failure>(() => MovieCheck.Sync(pcm[..2000],decoded[..2000]));
        Assert.Throws<Failure>(() => MovieCheck.Sync(new float[pcm.Length],decoded));
        Assert.ThrowsAny<OperationCanceledException>(() => MovieCheck.Sync(pcm,decoded,new CancellationToken(true)));
        pcm[0] = float.NaN;
        Assert.Throws<Failure>(() => MovieCheck.Sync(pcm,decoded));
    }
}
