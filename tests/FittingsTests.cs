using static Gia.Model;

namespace Gia.Tests;

public class FittingsTests
{
    [Fact]
    public void WheelGripsAndFeetMoveWithTheCarAndUnreachableSteeringFails()
    {
        var controls = new Controls(FrontSteer: 10);
        Vec pos = new(2, .3, -.5);
        Mat rot = Ry(57);
        var straight = Fittings.Ride(0, true);
        var p = Fittings.Ride(0, true, controls, pos, rot);
        var local = Fittings.Ride(0, true, controls);
        foreach (var (bone, point) in local.P)
            Assert.InRange((p.P[bone] - (pos + rot * point)).Length, 0, 1e-8);
        foreach (var (_, side) in Bones.Sides)
        {
            Vec finger = new Vec(0, .29, 1).Unit * .084;
            Vec radial = straight.P["wrist." + side] + finger - Cabin.Hub;
            Vec expected = Cabin.Hub + controls.Rotation("steering") * radial - finger;
            Assert.InRange((p.P["wrist." + side] - (pos + rot * expected)).Length, 0, 1e-7);
        }
        var passenger = Fittings.Ride(0, false, channels: new Dictionary<string, double> { ["seat"] = 0 });
        Assert.True(passenger.P["root"].X < 0);
        Assert.Equal(1, passenger.Row[Perform.Index["seat"]]);
        var error = Assert.Throws<Failure>(() => Fittings.Ride(0, true, new Controls(FrontSteer: 25)));
        Assert.Contains("out of reach", error.Message);
    }

    [Fact]
    public void SeatBeltUsesTheDressedChestAndFinishesAtTheTransformedPillar()
    {
        Vec pos = new(2, .3, -.5);
        var rot = Ry(57);
        var p = Fittings.Ride(0, true, new Controls(FrontSteer: 10), pos, rot);
        var m = new Mesh();
        Assert.Throws<Failure>(() => Fittings.Belt(m, p, 1, pos, rot));
        Figure.Create("M", adapter: "marv").Draw(m, p, 0);
        Fittings.Belt(m, p, 1, pos, rot);
        Assert.Equal(21, p.Strap.Length);
        Assert.All(p.Strap, point => Assert.True(point.IsFinite));
        Assert.Equal(pos + rot * new Vec(.805, 1.067, -.52), p.Strap[^1]);
    }

    [Fact]
    public void TicketAddsSevenQuadsAndMovesOnlyThePaperWhenItFlutters()
    {
        var plain = new Mesh();
        var parked = new Mesh();
        var windy = new Mesh();
        Fittings.Wipers(plain, false);
        Fittings.Wipers(parked);
        Fittings.Wipers(windy, flutter: .63);
        var baseLayer = plain.Pack()["flat"];
        var withTicket = parked.Pack()["flat"];
        var blown = windy.Pack()["flat"];
        Assert.Equal(42 * Packed.Stride, withTicket.Length - baseLayer.Length);
        Assert.Equal(baseLayer, blown[..baseLayer.Length]);
        Assert.NotEqual(withTicket, blown);
    }
}
