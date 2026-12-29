namespace Gia.Tests;

public sealed class ArticulationTests
{
    static void Near(double[] expected, double[] result, double tolerance = 1e-12)
    {
        Assert.Equal(expected.Length, result.Length);
        for (int i = 0; i < result.Length; i++)
            Assert.InRange(Math.Abs(result[i] - expected[i]), 0, tolerance);
    }

    [Fact]
    public void ButterworthAndReflectingGaussianMatchReference()
    {
        var input = Enumerable.Range(0, 17).Select(i => (i*.3 - 1.7) * (i*.3 - 1.7)).ToArray();
        static double[] Sample(double[] x) => [x[0], x[4], x[9], x[10], x[16]];
        Near([2.8686791485651844, .15117789067453186, .8854892101711986, 1.5565346533101891, 9.034927108593273],
            Sample(Sound.Filt(input, 80, "highpass")));
        Near([.4392517012541263, 1.002967640628844, .39086165396272743, .8610930102071257, 7.43628186975104],
            Sample(Sound.Filt(input, 7900, "lowpass")));
        var band = Sound.Filt(input, 240, 1200);
        Near([.010466659578143767, .22989498606515668, .35520412095180465, .36714916140397064, 1.047681805671417],
            Sample(band));
        Near([.4273976611604914, -.28273705630532303, -.0768489389483703, .10671215558071795, -.0033161371665706776],
            Sample(Sound.Filt(input, 13000, 20765)));
        var stereo = Sound.Filt(input.SelectMany(d => new[] { d, -2*d }).ToArray(), 240, 1200, 2);
        Near(band.SelectMany(d => new[] { d, -2*d }).ToArray(), stereo);
        Near([1.0423179388679193, .19132175150574093, -1.0161621805302659, -.7174775098433945],
            Dsp.Gaussian([1, 2, -4, .5], .95));
        Assert.Throws<Failure>(() => Dsp.HighPass(0));
        Assert.Throws<Failure>(() => Dsp.LowPass(24000));
        Assert.Throws<Failure>(() => Sound.Filt(input, 240, 120, 2));
        Assert.Throws<Failure>(() => Sound.Filt(input, 240, 1200, 2));
    }

    static float[] Example()
    {
        int[] periods = [128, 160, 32, 20, 10, 65, 200];
        int[] gains = [4, 7, 2, 1, 3, 12, 5];
        float[] x = new float[Sound.Spf*6 + 377];
        for (int i = 0; i < x.Length; i++)
        {
            int frame = i / Sound.Spf, p = periods[frame];
            x[i] = (2*(i % p) - p)*gains[frame]/4096f;
        }
        return x;
    }

    [Fact]
    public void SpeechBandsIncludeThePaddedLastFrame()
    {
        double[][] expected =
        [
            [.48205602647, .46021356213, .13199994834, .07187885489],
            [.60424075285, .53077835064, .17907044859, .08901054328],
            [.14810311993, .36414755264, .16963479386, .09295743353],
            [.04384544142, .09904122981, .07709440050, .05316677136],
            [.09863871359, .18738358014, .01381895147, .04879474710],
            [.44109946851, .76908767748, .00088806715, .07158096515],
            [.46556714836, .32194024637, .00001958520, .04827208851]
        ];
        var result = Sound.Shapes(Example());
        Assert.Equal(expected.Length, result.Length);
        for (int i = 0; i < result.Length; i++) Near(expected[i], result[i], 1e-6);
        Assert.Throws<Failure>(() => Sound.Shapes([]));
        Assert.Throws<Failure>(() => Sound.Shapes(new float[1600]));
    }

    [Fact]
    public void TrimKeepsPairedFaintEndsButNotAnIsolatedNoise()
    {
        const int tick = 480;
        float[] x = new float[40*tick + 77];
        x.AsSpan(11*tick, 5*tick).Fill(1);
        x.AsSpan(4*tick, 2*tick).Fill(.01f);
        x.AsSpan(28*tick, 2*tick).Fill(.01f);
        x.AsSpan(36*tick, tick).Fill(.01f);
        Assert.Equal((9*tick, 20*tick), Sound.TrimBounds(x, SpeechTrim.Core));
        Assert.Equal((3*tick, 31*tick), Sound.TrimBounds(x));
        x[0] = x[^78] = 1;
        Assert.Equal((0, x.Length), Sound.TrimBounds(x));
        x[^1] = float.NaN;
        Assert.Throws<Failure>(() => Sound.TrimBounds(x));
        Assert.Throws<Failure>(() => Sound.TrimBounds([1]));
        Assert.Throws<Failure>(() => Sound.TrimBounds(new float[tick]));
    }

    [Fact]
    public void PauseCutsFadeAndPreserveBothSyllables()
    {
        const int spf = Sound.Spf;
        var x = Enumerable.Repeat(.001f, 9*spf).ToArray();
        x.AsSpan(0, spf).Fill(1);
        x.AsSpan(8*spf).Fill(-1);
        var result = Sound.Shorten(x, 2, 5);
        Assert.Equal(6*spf, result.Length);
        Assert.Equal(x[..spf], result[..spf]);
        Assert.Equal(x[^spf..], result[^spf..]);
        Assert.Equal(0, result[2*spf - 1]);
        Assert.Equal(0, result[2*spf]);
        Assert.Equal(.001f, result[2*spf - 96]);
        Assert.Equal(.001f, result[2*spf + 95]);
        Assert.Equal(.001f, x[2*spf]);
        Assert.Throws<Failure>(() => Sound.Shorten(x, 0, 1));
        Assert.Throws<Failure>(() => Sound.Shorten(x, 5, 9));
        Assert.Throws<Failure>(() => Sound.Trim(x, edits: [(1, 4)]));
        var twice = Sound.Trim(x, edits: [(4, 8), (13, 16)]);
        Assert.Equal(x.Length - 7*480, twice.Length);
        Assert.Equal(0, twice[4*480]);
        Assert.Equal(0, twice[9*480]);
    }

    [Fact]
    public void AStartBetweenFramesPadsTheMouthTrackAndLeavesOtherActorsSilent()
    {
        var setup = new SceneSetup(Data.Object(new { actors = new { M = new { }, G = new { } } }), new());
        float[] x = Example();
        var events = Data.Array(new[] { new { id = "line", speaker = "M", startSample = 2410,
            endSample = 2410 + x.Length, start = 1, end = 8, samples = x.Length } });
        var plan = new ScenePlan(setup, events, Data.Object(new { frames = 12 }), new(), new(), []);
        var art = Articulation.Speech(plan, _ => x);
        var padded = Sound.Shapes([..new float[810], ..x]);
        for (int i = 0; i < plan.Frames; i++)
        {
            Near(new double[4], art["G"][i]);
            Near(i is >= 1 and < 8 ? padded[i-1] : new double[4], art["M"][i]);
        }
        Assert.Throws<Failure>(() => Articulation.Speech(plan, _ => x[1..]));
        events.Add(events[0]!.DeepClone());
        Assert.Throws<Failure>(() => Articulation.Speech(plan, _ => x));
    }

    [Fact]
    public void DecodingProtectsTheCacheFromEditsAndInvalidatesChangedRecordings()
    {
        string root = Environment.GetEnvironmentVariable("GIA_ROOT")!;
        string dir = Directory.CreateDirectory(Path.Combine(root, ".build", "tmp", Path.GetRandomFileName())).FullName;
        string path = Path.Combine(dir, "test take.wav");
        void Write(int amp)
        {
            using var writer = new BinaryWriter(File.Create(path));
            writer.Write("RIFF"u8);
            writer.Write(36 + 9600);
            writer.Write("WAVEfmt "u8);
            writer.Write(16);
            writer.Write((short)1);
            writer.Write((short)1);
            writer.Write(48000);
            writer.Write(96000);
            writer.Write((short)2);
            writer.Write((short)16);
            writer.Write("data"u8);
            writer.Write(9600);
            for (int i = 0; i < 4800; i++) writer.Write((short)(i % 2 == 0 ? amp : -amp));
        }
        try
        {
            Write(16384);
            var take = Sound.Wav(path);
            Assert.Equal(4800, take.Length);
            Assert.Equal(.5f, take[0]);
            take[0] = 0;
            Assert.Equal(.5f, Sound.Wav(path)[0]);
            Write(8192);
            Assert.Equal(.25f, Sound.Wav(path)[0]);
            File.WriteAllText(path, "invalid");
            Assert.Throws<Failure>(() => Sound.Wav(path));
        }
        finally { Directory.Delete(dir, true); }
    }
}
