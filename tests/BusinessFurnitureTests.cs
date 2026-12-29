using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class BusinessFurnitureTests
{
    [Fact]
    public void ACoatClearsTheTableLipWithoutLiftingClothAtTheWaist()
    {
        Surface table = new(.4, .6, 1, .8, .76);
        Surface seat = new(.4, 0, .5, .5, .46);
        var pose = Furniture.Hooks(new(), table, seat);
        Vec[] coat = [new(.4, .59, 0), new(.3, .60, .3), new(.5, .7, .3)];
        pose.PressCoat!(coat, [new Face(0, 1, 2)]);
        var heights = Furniture.ClippedY(coat, .1985);
        Assert.Equal(4, heights.Length);
        Assert.True(heights.Min() >= table.Height);
        Assert.Equal(.59, coat[0].Y);
        Assert.Equal(.59, Furniture.ClippedY(coat, .1985, false).Min());
        Assert.Equal(.7607, heights.Min(), 12);
    }

    [Theory]
    [InlineData(.18, .75225)]
    [InlineData(.1959, .7468070539419087)]
    [InlineData(.1961, .7605)]
    public void TheSkinBetweenTwoHandPointsCanStillCutTheTableEdge(double approach, double atLip)
    {
        Surface table = new(.4, .6, 1, .8, .76);
        var pose = Furniture.Hooks(new(), table, new(.4, 0, .5, .5, .46));
        var wood = new Mesh();
        wood.Box((.4, .72, .6), (1, .08, .8), "ffffff");
        var top = MeshChecks.Triangles(wood);
        foreach (var height in new[] { .744, .7605 })
        {
            Vec[] hand = [new(.4, height, approach), new(.39, .744, .22), new(.41, .744, .22)];
            pose.Touch!("L", hand);
            Assert.All(hand.Where(p => p.Z >= .2), p => Assert.Equal(.7605, p.Y, 12));
            var cut = Furniture.ClippedY(hand, .2);
            Assert.Equal(4, cut.Length);
            double expected = Math.Max(height, atLip);
            Assert.Equal(expected, cut.Min(), 12);
            var skin = MeshChecks.Triangles(hand);
            Assert.Equal(expected < table.Height, MeshChecks.Penetration(skin, top) != null);
        }
    }

    [Fact]
    public void OnlyTheOverlappingHandAndClothesMoveAndTheShinStaysBelowTheSeat()
    {
        Surface table = new(.4, .6, 1, .8, .76);
        Surface seat = new(.4, 0, .5, .5, .46);
        var pose = Furniture.Hooks(new(), table, seat);
        Vec[] original = [new(.4, .4, .22), new(.4, .4, 1.5), new(2, .4, .22), new(.4, .1, .05)];
        foreach (var (run, target) in new (Action<Vec[]>, double)[]
        {
            (pose.Press!, .762), (q => pose.Touch!("R", q), .7605), (pose.Cushion!, .46)
        })
        {
            var q = (Vec[])original.Clone();
            run(q);
            Assert.Equal(target, q[0].Y, 12);
            Assert.Equal(original[1..], q[1..]);
        }
        Assert.NotEqual(pose.SeatKey, Furniture.Hooks(new(), table, new Surface(.4, 0, .5, .3, .46)).SeatKey);
        Assert.Throws<Failure>(() => new Surface(0, 0, 1, 0, .7));
    }

    [Fact]
    public void TurningTheTableCarriesItsSoftAndHardEdgesWithIt()
    {
        Vec centre = new(1, 0, -2);
        Surface table = new(1, -2, 1.1, .84, .77);
        Surface turned = new(1, -2, 1.1, .84, .77, 71);
        Surface seat = new(0, 0, 1, 1, .4);
        var first = Furniture.Hooks(new(), table, seat, facing: 3);
        var second = Furniture.Hooks(new(), turned, seat, facing: 74);
        Vec[] a = [centre + new Vec(.18, .55, -.51), centre + new Vec(.56, .5, .1), centre + new Vec(-.4, .72, .25)];
        Vec[] b = a.Select(p => centre + Model.Ry(71) * (p - centre)).ToArray();
        first.Press!(a);
        second.Press!(b);
        Assert.InRange(a[0].Y, .551, .771);
        for (int i = 0; i < a.Length; i++) Assert.True((turned.Local(b[i]) - a[i]).Length < 1e-12);
    }

    [Fact]
    public void NearbyTablesAllConstrainHandsAndNoGhostTableAppearsBesideASeat()
    {
        static Pose Body() => new() { R = new() { ["root"] = Mat.Identity }, P = new() { ["root"] = Vec.Zero } };
        var p = Furniture.Around(Body(), [new(-.5, 0, .6, .8, .7), new(.5, 0, .6, .8, .8), new(3, 0, 1, 1, .98)]);
        Vec[] points = [new(-.5, .4, 0), new(.5, .4, 0), new(3, .4, 0)];
        p.Touch!("L", points);
        Assert.Equal(.7005, points[0].Y, 12);
        Assert.Equal(.8005, points[1].Y, 12);
        Assert.Equal(.4, points[2].Y);
        Assert.Null(p.SeatKey);
        var seated = Furniture.Around(Body(), [], new Surface(0, 0, .4, .45, .43));
        Assert.NotNull(seated.Cushion);
        Assert.NotNull(seated.SeatKey);
        Assert.Null(seated.Touch);
        Assert.Null(seated.PressCoat);
    }

    [Fact]
    public void CylinderContactsRespectAnOffsetAndGiveInTheSkin()
    {
        var solid = JsonNode.Parse("""{"at":[0,0.5,0],"cylinder":[0.04,0.1]}""").Obj();
        Vec[] points = [new(.03, .55, 0), new(.005, .595, 0), new(.003, .51, 0), new(.08, .56, 0)];
        Business.KeepOut(solid, points, .004);
        Assert.Equal(.036, points[0].X, 12);
        Assert.Equal(.596, points[1].Y, 12);
        Assert.Equal(.504, points[2].Y, 12);
        Assert.Equal(new Vec(.08, .56, 0), points[3]);
        Assert.Equal(.6, Business.Reaches(solid, Vec.UnitY), 12);
        Assert.Equal(new Vec(.04, .6, 0), Business.Nearest(solid, "rim", Vec.UnitX).At);
        Assert.Equal(.04, Business.Nearest(solid, "axis", Vec.UnitX).Thick);
    }

    [Fact]
    public void ABoxPushesEachPointToItsClosestFace()
    {
        var box = JsonNode.Parse("""{"box":[0.6,0.6,0.4]}""").Obj();
        Vec[] points = [new(-.26, .3, 0), new(.28, .3, 0), new(0, .1, 0), new(0, .58, 0), new(0, .3, -.12), new(0, .3, .16)];
        Business.KeepOut(box, points);
        Assert.Equal(new Vec[] { new(-.3,.3,0), new(.3,.3,0), new(0,0,0), new(0,.6,0), new(0,.3,-.2), new(0,.3,.2) }, points);
        Assert.Equal(.27, Business.Nearest(box, "under", Vec.UnitX, true).At.X, 12);
        Assert.Equal(-.18, Business.Nearest(box, "top", -Vec.UnitZ, true).At.Z, 12);
        Assert.Equal(.2, Business.Reaches(box, -Vec.UnitZ), 12);
    }
}
