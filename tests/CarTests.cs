using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using static Gia.Model;

namespace Gia.Tests;

public class CarTests
{
    internal static string Digest(Dictionary<string, float[]> blocks)
    {
        using var hash = IncrementalHash.CreateHash(HashAlgorithmName.SHA256);
        foreach (var (key, values) in blocks)
        {
            hash.AppendData(Encoding.UTF8.GetBytes(key));
            var copy = (float[])values.Clone();
            for (int i = 0; i < copy.Length; i++)
                if (copy[i] == 0) copy[i] = 0;
            hash.AppendData(MemoryMarshal.AsBytes(copy.AsSpan()));
        }
        return Convert.ToHexStringLower(hash.GetHashAndReset());
    }

    [Fact]
    public void HingesWheelRollAndSteeringUseTheCorrectLocalAxes()
    {
        var c = Controls.From(new()
        {
            ["wheel_spin"] = 12, ["front_steer"] = 17, ["door_left"] = 34,
            ["door_right"] = 7, ["boot_angle"] = 24, ["travel"] = 2.34
        });
        Assert.Equal(Ry(-34), c.Rotation("door_L"));
        Assert.Equal(Ry(7), c.Rotation("door_R"));
        Assert.Equal(Rx(24), c.Rotation("boot"));
        Assert.Equal(Ry(17), c.Rotation("brake_front_L"));
        Assert.Equal(Mat.Identity, c.Rotation("brake_rear_R"));
        Assert.Equal(Ry(17) * Rx(12 + Deg(2.34 / .367)), c.Rotation("wheel_front_L"));
        Assert.Equal(Rx(12 + Deg(2.34 / .378)), c.Rotation("wheel_rear_R"));
        Assert.Equal(Rx(23) * Rz(-51) * Rx(-23), c.Rotation("steering"));
        Assert.Equal(Mat.Identity, c.Rotation("body"));
    }

    [Fact]
    public void MovingBodyMatchesTheReferenceWithGlazingAndSelectedPartsRemoved()
    {
        var m = new Mesh();
        using (m.At((.224, .035, -1.732), Ry(39) * Rz(6)))
            PinkCoupe.Draw(m, new Controls(12, 17, 34, 7, 24, 2.34), glass: false, omit: ["boot", "card_R"]);
        var packed = m.Pack();
        Assert.Equal(1155816, packed.Values.Sum(v => v.Length));
        Assert.Equal("4be9a86c47b8d151a1e2af171f4166168b92fed4f29fecffff578a5f228615c1", Digest(packed));
        Assert.DoesNotContain(packed.Values, v => v.Where((_, i) => i % 12 == 11).Contains(41));
        Assert.Empty(PinkCoupe.Make(exterior: false, cabin: false).Batches);
    }

    [Fact]
    public void OccupantsHaveSeparateBindingsAndTheirOwnShaderUniforms()
    {
        var layers = PinkCoupe.Layers();
        Assert.Equal(3, layers.Length);
        Assert.Equal(0, layers[0].Uniforms!["cabin"]);
        Assert.Equal(2, layers[1].Uniforms!["cabin"]);
        Assert.Equal(1, layers[1].Uniforms!["artist"]);
        Assert.Equal(0, layers[2].Uniforms!["artist"]);
        Assert.Equal("Gweave", layers[1].Bind!["cloth"]);
        Assert.Equal("Mweave", layers[2].Bind!["cloth"]);
        Assert.Single(PinkCoupe.Layers(cast: ""));
        var maps = PinkCoupe.Maps();
        Assert.Equal(22, maps.Count);
        Assert.All(maps.Values, map => Assert.Equal(map.Width * map.Height * map.Channels, map.Data.Length));
        Assert.Contains("coupePaint", PinkCoupe.Shader());
        Assert.DoesNotContain("promenade(", PinkCoupe.Shader());
        Assert.Contains("promenade(", PinkCoupe.Shader(studio: true));
    }

    [Fact]
    public void AssembledPartsMatchOriginalCutsProfilesAndPivots()
    {
        static string Parts(Dictionary<string, Mesh> parts) => Digest(parts
            .SelectMany(part => part.Value.Pack().Select(k => (Name: part.Key + " " + k.Key, k.Value)))
            .ToDictionary(k => k.Name, k => k.Value));

        var cabin = Cabin.Build();
        var (shell, pivots, info) = Shell.Exterior();
        Assert.Equal(2500, info.I("vertices"));
        Assert.Equal(5276, info.I("triangles"));
        Assert.Equal(14, pivots.Count);
        foreach (var (key, pivot) in pivots) Assert.Equal(PinkCoupe.Part(key).Pivot, pivot);
        Assert.Equal("9478a36effcb802546bd3c018891698d45d95f40ee16082de62bacafb230dd5b", Parts(cabin));
        Assert.Equal("efea7f0ad0c50aa22eeba98d16777b3ca50075a6c50e0603d6217ff6238e5a22", Parts(shell));
    }

    [Fact]
    public void CutInterpolatesPositionsAndNormalsAtEveryPlane()
    {
        var (outside, inside) = Shell.Cut([[new(O, X), new(X, Y), new(Y, Z)]], [(X, .5), (Y, .25)]);
        Assert.Equal(2, outside.Count);
        var patch = Assert.Single(inside);
        Assert.Equal(4, patch.Length);
        Assert.Contains(new Shell.Surface((.5, 0, 0), (.5, .5, 0)), patch);
        Assert.Contains(new Shell.Surface((.5, .25, 0), (.25, .5, .25)), patch);
    }

    [Fact]
    public void CrossingsRespectEdgesEndpointsAndTheOriginalVehicleMargin()
    {
        Tri[] face = [new(O, X, Y)];
        Tri[] Spike(double x, double length) => [new(new(x, .2, -length), new(x, .2, 1), new(x, .6, 1))];
        Assert.Equal(2, MeshChecks.Hits(face, Spike(.2, 1)));
        Assert.Equal(0, MeshChecks.Hits(face, Spike(0, 1)));
        Assert.Equal(2, MeshChecks.Hits(face, Spike(0, 1), includeEdges: true));
        Assert.Equal(0, MeshChecks.Hits(face, face));
        Assert.Equal(0, MeshChecks.Hits(face, Spike(.2, 0)));
        Assert.Equal(2, MeshChecks.Hits(face, Spike(.2, 1e-7)));
        Assert.Empty(CarClearance.Crossings(face, Spike(.2, 1e-7)));
        Assert.Equal(2, CarClearance.Crossings(Spike(.2, 1), face).Length);
        Assert.Single(MeshChecks.Raised([face[0], Spike(.2, 1)[0]], .7));
        Assert.Throws<ArgumentException>(() => MeshChecks.Triangles(new float[35]));
        Assert.Throws<ArgumentException>(() => MeshChecks.Triangles(new Vec[] { O, X, new(double.NaN) }));
    }

    [Fact]
    public void SharedWindowEdgesUseTheSameThreeTermReductionAsTheClearanceSweep()
    {
        var boot = CarClearance.Triangles("boot");
        var glass = CarClearance.Triangles("glass_boot");
        Assert.Empty(CarClearance.Crossings(boot, glass));
        Assert.Equal(9, MeshChecks.Hits(boot, glass, includeEdges: true));
        Assert.Equal(2, MeshChecks.Hits(CarClearance.Triangles("door_R"), CarClearance.Triangles("glass_R"), includeEdges: true));
        Assert.Empty(CarClearance.Triangles("wheel_front_L", tex: "grain", tags: [40]));
        Assert.NotEmpty(CarClearance.Triangles("wheel_front_L", tex: "grain", tags: [43]));
        var head = CarClearance.Triangles("G", tex: "Ghead");
        var skin = CarClearance.Triangles("G", tex: "Ghead", tags: [11]);
        Assert.InRange(skin.Length, 1, head.Length - 1);
    }
}
