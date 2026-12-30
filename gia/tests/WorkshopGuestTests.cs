namespace Gia.Tests;

public sealed class WorkshopGuestTests
{
    [Fact]
    public void ActorUsesTheSamePerformanceInChecksAndOnCamera()
    {
        using var film = new WorkshopGuestFilm();
        using var play = film.Open();
        play.Staging.Story();
        Assert.Equal("The usher tips her hat.",play.Staging.Test("test_tip"));
        Assert.Equal(4204,play.Actor("V").Design.Seed);
        Assert.Equal([0,12,23],PoseChecks.Samples(play)["V"].ToArray());
        var first = play.Pose("V",0);
        var middle = play.Pose("V",12);
        Assert.NotEqual(first.R["head"],middle.R["head"]);
        Assert.Equal(0,first.Smile);
        Assert.Equal(.6,middle.Smile,12);
        Assert.Equal(0,play.Show.Animation.Row("V",12)[Perform.Index["smile"]]);
        Assert.Equal(0,play.Show.Animation.Row("V",12)[Perform.Index["yaw"]]);
        Assert.Equal(16,middle.Row[Perform.Index["yaw"]],10);
        Assert.NotEmpty(middle.P);
        Assert.Empty(play.Crew.Check(actual:play.Pose));
        var (_,body) = play.Person("V",12);
        var layers = body.Pack();
        Assert.Contains("guest.V.ribbon",layers.Keys);
        Assert.Contains("Vhead",layers.Keys);
        Assert.All(layers.Values,vs => Assert.True(vs.All(float.IsFinite)));
        var row = PoseChecks.Export(play,"V",12,Files.Inside(film.Context.Out,"posed"));
        Assert.Equal(layers.Values.Sum(v => v.Length)/(3*Packed.Stride),row.I("triangles"));
    }
}
