namespace Gia.Tests;

public sealed class LookTests
{
    static float[] Ramp(int width)
    {
        int height = width*16/9;
        var rgb = new float[width*height*3];
        for (int y=0; y<height; y++)
            for (int x=0; x<width; x++)
            {
                int i = (y*width+x)*3;
                rgb[i] = (float)(Half)(.05 + .9*y/height);
                rgb[i+1] = (float)(Half)((x/24)%2 == 0 ? .48 : .6);
                rgb[i+2] = (float)(Half)(.05 + .55*x/width);
            }
        return rgb;
    }

    [Fact]
    public void PreservePixelOrderWhenReadingSeveralFramesInFlight()
    {
        using var stage = new Look(180);
        var input = Ramp(180);
        stage.Load(input);
        Assert.True(stage.Raw().AsSpan().SequenceEqual(input));
        stage.Finish();
        var first = stage.Full();
        Assert.True(first[0] < first[^3]);
        stage.Queue(2);
        Assert.Throws<Failure>(() => stage.Queue(2));
        Assert.Throws<ArgumentOutOfRangeException>(() => stage.Queue(6));
        System.Array.Fill(input,.2f);
        stage.Load(input);
        stage.Finish();
        var second = stage.Read();
        Assert.False(second.AsSpan().SequenceEqual(first));
        Assert.True(stage.Receive(2).AsSpan().SequenceEqual(first));
        Assert.Throws<Failure>(() => stage.Receive(2));
    }

    [Theory]
    [InlineData(720)]
    [InlineData(1080)]
    public void ComputeFinishAndRegularPassesDrawTheSameRamp(int width)
    {
        var picture = Ramp(width);
        byte[] expected;
        using (var plain = new Look(width,4,portable:true))
        {
            Assert.False(plain.Native);
            plain.Load(picture);
            plain.Finish();
            expected = plain.Read();
        }
        using var tiled = new Look(width,4,tiled:true);
        if (tiled.Device.Contains("Iris") && tiled.Device.Contains("Xe")) Assert.True(tiled.Tiled);
        tiled.Load(picture);
        tiled.Finish();
        var drawn = tiled.Read();
        Assert.Equal(expected.Length,drawn.Length);
        long sum = 0;
        int maximum = 0;
        for (int i=0; i<drawn.Length; i++)
        {
            int d = Math.Abs(drawn[i]-expected[i]);
            maximum = Math.Max(maximum,d);
            sum += d;
        }
        Assert.True(maximum <= 1 && sum < drawn.Length/100,$"Peak {maximum}, summed difference {sum} in {drawn.Length} bytes");
    }

    [Fact]
    public void TheDeliveryPassDoesNotChangeTheLargerPicture()
    {
        using var stage = new Look(360,deliver:180);
        stage.Load(Ramp(360));
        stage.Finish();
        var before = stage.Full();
        var delivered = stage.Read();
        Assert.Equal(180*320*3,delivered.Length);
        Assert.Equal(360*640*3,before.Length);
        Assert.True(before.AsSpan().SequenceEqual(stage.Full()));
        Assert.True(delivered[0] < delivered[^3]);
        Assert.Throws<Failure>(() => stage.Load(new float[16]));
    }
}
