namespace Gia.Tests;

public sealed class NoisePrecisionTests
{
    [Theory]
    [InlineData(false,130)]
    [InlineData(true,128)]
    public void QuantizeNoiseBeforeLosingTheDoublePrecisionOfTheSource(bool clip,int bright)
    {
        var page = new Page(2,2,"f37106");
        var image = page.Noise(new Rng(1541),.042,clip);
        Assert.Equal((float).9843137202100831,image.Data[3]);
        byte[] expected = [124,58,3,(byte)bright,60,3,117,54,3,125,58,3];
        Assert.Equal(expected,Art.Pixels(image));
        Assert.Equal(new byte[]{125,58,3},Art.Pixels(image.Crop(1,0,1,1)));
        image.Data[3] = 0;
        Assert.Equal(0,Art.Pixels(image)[9]);
    }
}
