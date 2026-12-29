namespace Gia.Tests;

public sealed class PrintedTests
{
    [Theory]
    [InlineData("M")]
    [InlineData("G")]
    public void JerseyComesAfterTheSleevesWithoutMutatingTheSharedFront(string key)
    {
        var pose = new Pose { S = new(1,2,3), C = Mat.Identity };
        float[] front = [1.125f,2.0625f,3.25f,0,0,1,0,0,0,0,1,17, 1,2,3,0,0,1,0,0,0,0,1,18];
        var source = new Dictionary<string,float[]>
        {
            ["head"] = [], [key+"front"] = front, [key+"weave"] = [], ["elm"] = [], ["metal"] = []
        };
        var layers = Shirts.Printed(key,pose,source,.25,1.05);
        Assert.Equal(["head",key+"weave","elm","metal","jersey"+key],layers.Keys);
        Assert.Equal(["head",key+"front",key+"weave","elm","metal"],source.Keys);
        var print = layers["jersey"+key];
        Assert.NotSame(front,print);
        Assert.Equal([1f,1.55f,.176f,.0625f,1f,-23f],print[6..12]);
        Assert.Equal([.5f,1.05f,-.08f,0f,1f,-23f],print[18..24]);
        Assert.Equal([0f,0f,0f,0f,1f,17f],front[6..12]);
        Assert.Equal([0f,0f,0f,0f,1f,18f],front[18..24]);
    }
}
