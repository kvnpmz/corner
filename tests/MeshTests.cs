using System.Runtime.InteropServices;
using System.Security.Cryptography;
using static Gia.Model;

namespace Gia.Tests;

public class MeshTests
{
    [Fact]
    public void NestedFramesRestoreThePreviousPlacementEvenAfterAnException()
    {
        var m = new Mesh();
        var rot = Ry(31);
        using (m.At(X, rot))
        {
            Assert.Throws<InvalidOperationException>((Action)(() =>
            {
                using var next = m.At(Z, Rz(17));
                Assert.Equal(X + rot * Z, m.Pos);
                Assert.Equal(rot * Rz(17), m.Rot);
                throw new InvalidOperationException();
            }));
            Assert.Equal(X, m.Pos);
            Assert.Equal(rot, m.Rot);
        }
        Assert.Equal(O, m.Pos);
        Assert.Equal(Mat.Identity, m.Rot);
    }

    [Fact]
    public void ExplicitCornerAttributesRemainInDrawingOrderEvenWhenCountsMatch()
    {
        var m = new Mesh();
        m.Add([O, X, Y], [new Face(-2, -1, 0)], [(0, 1), (2, 3), (4, 5)], Paint.Corners([Z, Y, X]),
              "mark", .5, new double[] { 2, 4, 6 }, [X, Y, -Z], cornerUv: true, cornerNormals: true);
        Assert.Equal(new float[]
        {
            1, 0, 0, 1, 0, 0, 0, 1, 0, 0, 1, 4,
            0, 1, 0, 0, 1, 0, 2, 3, 0, 1, 0, 6,
            0, 0, 0, 0, 0,-1, 4, 5, 1, 0, 0, 2
        }, m.Pack()["mark"]);
    }

    [Fact]
    public void RemovesOnlyDegenerateQuadHalvesAndPreservesBothDrawOrders()
    {
        var m = new Mesh();
        UV[] chart = Enumerable.Range(0, 12).Select(i => new UV(i, -i)).ToArray();
        m.Add([O, X, X + Y, Y], [new Quad(0, 0, 2, 3), new Quad(0, 1, 2, 2), new Quad(0, 1, 2, 3)], chart, .2);
        m.Add([O, X, Y], [new Face(0, 0, 0)], [(1, 2), (1, 2), (1, 2)], "ff3030", "tile");
        m.Quad([O, O, O, O], .1);
        var packed = m.Pack();
        Assert.Equal(new[] { "grain", "tile" }, packed.Keys);
        Assert.Equal(new float[] { 4, 5, 6, 8, 9, 10, 0, 2, 3, 8, 10, 11 },
                     packed["grain"].Where((_, i) => i % Packed.Stride == 6));
        Assert.Equal(2, m.Batches["grain"].Count);
        Assert.Empty(m.Batches["grain"][1]);
        Assert.Equal(36, packed["tile"].Length);
        packed["tile"][0] = 99;
        Assert.Equal(0f, m.Batches["tile"][0][0]);
    }

    [Fact]
    public void RingSeamsRepeatTheSamePointAndChangeItsMapCoordinate()
    {
        var m = new Mesh();
        Vec[,] points = { { O, X, X + Z, Z }, { Y, X + Y, X + Z + Y, Z + Y } };
        m.Rings(points, new Vec[] { X, Z }, tile: (3, 2), ofs: (.25, -.5));
        float[] vertices = m.Pack()["grain"];
        Assert.Equal(8 * 3 * 12, vertices.Length);
        Assert.Equal(.25f, vertices[6]);
        Assert.Equal(3.25f, vertices[10 * 12 + 6]);
        Assert.Equal(vertices[..3], vertices[(10 * 12)..(10 * 12 + 3)]);
        Assert.Equal(new float[] { 1, 0, 0 }, vertices[8..11]);
        Assert.Equal(new float[] { 0, 0, 1 }, vertices[(2 * 12 + 8)..(2 * 12 + 11)]);
    }

    [Fact]
    public void RigidDelaysRoundingUntilAfterPlacementAndCanBeDrawnTwice()
    {
        var part = new Rigid();
        double offset = 1e8;
        part.Quad(new Vec[] { O, X, X + Y, Y }.Select(v => v + offset * X).ToArray(), .5);
        Assert.Empty(part.Batches);
        var m = new Mesh();
        using (m.At(-offset * X)) part.Draw(m);
        using (m.At(-offset * X + Z)) part.Draw(m);
        Assert.Equal(1f, m.Batches["grain"][0][12]);
        Assert.Equal(0f, m.Batches["grain"][0][2]);
        Assert.Equal(1f, m.Batches["grain"][1][2]);
        using var invalid = part.At(Y);
        Assert.Throws<InvalidOperationException>(() => part.Quad([O, X, X + Y, Y], .5));
    }

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void AllPrimitivesAndMixedLengthLocksMatchTheOriginalVertexBytes(bool native)
    {
        var m = new Mesh(native);
        using (m.At((1.17, -.124, .27), Rx(21) * Ry(-3) * Rz(14)))
        {
            m.Box(X - Z, (.33, .42, .17), "3099bf", scale: 2.4, spec: 5, ofs: (-.127, .1), rot: Rz(-7));
            m.Lathe(Y, [(.12, .1), (.22, .18, .13), (.33, .08, .16, .12, -.08), (.36, 0)], new Vec[] { X, Y, Z, X + Y },
                    sides: 9, soft: .38, spec: 7, tile: (1.4, 2), ofs: (.1, .9), v: [0, .24, .6, 1], phase: .27, power: .43);
            m.Ball(-X, (.13, .3, .64), .37, sides: 15, spec: 11);
            m.Tube([O, Y, Z], [.041, .072, .02], new Vec[] { X, Y, Z }, sides: 7, tile: (1.3, 2), reference: X);
            m.Tube([Y, X, Z], .01, "bf00ab", cap: false);
            var t = new Tubes([([.1, .073, .01], 5, [X, Y, Z]), ([.2, .04], 7, [Y + X, Z])]);
            t.Draw(m, [[O, Y, Z], [X, X + Z, O]], "grain", .8, -12, (2.1, .34));
        }
        var packed = m.Pack()["grain"];
        Assert.Equal(13500, packed.Length);
        Assert.Equal("3561b9d13401137ac5f65c1d3e420db46e7cfb9c6215609198c59c94f1e73349",
                     Convert.ToHexStringLower(SHA256.HashData(MemoryMarshal.AsBytes(packed.AsSpan()))));
    }

    [Fact]
    public void LargeListsUseTheSameCornerAndNormalOrderInBothPaths()
    {
        Vec[] points = [X, Y, Z, -X, -Y, -Z];
        var faces = Enumerable.Range(0, 177).Select(i => new Face(i % 6, (i + 2) % 6, (i * 3 + 5) % 6)).ToArray();
        Vec[] colours = Enumerable.Range(0, faces.Length * 3).Select(i => new Vec(i * .001)).ToArray();
        UV[] chart = Enumerable.Range(0, faces.Length * 3).Select(i => new UV(i * .421, i + .373)).ToArray();
        float[] Draw(bool native)
        {
            var m = new Mesh(native);
            using var placement = m.At((.5, .324, -34), Rz(137) * Rx(12));
            m.Add(points, faces, chart, colours, soft: .71, spec: new double[] { 1, 4, 6, 11, 7, 2 });
            return m.Pack()["grain"];
        }
        Assert.Equal(Draw(false), Draw(true));
    }

    [Fact]
    public void PortableModeIsScopedToTheCurrentThreadAndNestedCountsAccumulate()
    {
        using var outer = Mesh.Measure();
        using (var inner = Mesh.Measure())
        {
            new Mesh().Ball(O, .5, .5, sides: 24);
            Assert.Equal(1, inner.NativeBatches);
        }
        Assert.Equal(1, outer.NativeBatches);
        using (var portable = Mesh.Measure(portable: true))
        {
            using var nested = Mesh.Measure();
            new Mesh().Ball(O, .5, .5, sides: 24);
            Assert.Equal(0, nested.NativeBatches);
            int count = 0;
            var thread = new Thread(() =>
            {
                using var local = Mesh.Measure();
                new Mesh().Ball(O, .5, .5, sides: 24);
                count = local.NativeBatches;
            });
            thread.Start();
            thread.Join();
            Assert.Equal(1, count);
            Assert.Equal(0, portable.NativeBatches);
        }
        new Mesh().Ball(O, .5, .5, sides: 24);
        Assert.Equal(2, outer.NativeBatches);
    }

    [Fact]
    public void MalformedDataDoesNotAppendAnyBatch()
    {
        var m = new Mesh();
        Assert.Throws<ArgumentException>(() => m.Rings([[X, Y], [Z]], .1));
        Assert.Throws<ArgumentException>(() => m.Tube([O, X], [.3, .1, .27], .1));
        Assert.Throws<ArgumentException>(() => m.Lathe(O, new double[][] { [0, 1, 2, 3] }, "aaaaaa"));
        Assert.Throws<ArgumentException>(() => m.Add([O, X, Y], [new Face(0, 1, 2)], [(0, 1)], X));
        Assert.Throws<ArgumentOutOfRangeException>(() => m.Add([O, X, Y], [new Face(-4, 1, 2)], [(0, 1), (0, 1), (0, 1)], X));
        Assert.Throws<ArgumentException>(() => m.Append("grain", new float[13]));
        Assert.Empty(m.Batches);
    }
}
