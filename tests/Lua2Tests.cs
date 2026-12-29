using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class Lua2Tests : IDisposable
{
    static string Root => Environment.GetEnvironmentVariable("GIA_ROOT")
        ?? throw new InvalidOperationException("Run tests through gia.");
    readonly string folder = Directory.CreateDirectory(Path.Combine(Root, ".build", "tmp", Path.GetRandomFileName())).FullName;

    public void Dispose() => Directory.Delete(folder, true);

    FilmLua Scene(string code, int seed = 0)
    {
        File.WriteAllText(Path.Combine(folder, "scene.lua"), code);
        return new FilmLua(folder, Path.Combine(Root, "house"), seed);
    }

    static void Near(double[] expected, JsonNode? actual)
    {
        Assert.Equal(expected.Length, actual!.AsArray().Count);
        for (int i = 0; i < expected.Length; i++)
            Assert.InRange(Math.Abs(actual[i]!.GetValue<double>() - expected[i]), 0, 1e-12);
    }

    [Fact]
    public void MixedLuaDrawsMatchNumPyBitForBit()
    {
        using var lua = Scene("""
            local r = rng(34)
            local first = r:random()
            local uniform = r:uniform(-4, 2)
            local normal = r:normal(-3, 5)
            local z = r:standard_normal(3)
            local n = r:integers(4, 9, 4)
            local words = r:choice({"fern","door","chair","plant"}, 3, false)
            local b = r:beta(1.2,.8,{2,2})
            return {{first, uniform, normal, z[1], z[2], z[3], b[1][1], b[1][2], b[2][1], b[2][2]},
                n, words, math.random(), r:random(0)}
            """, 34);
        var result = lua.Read("scene")!;
        double[] reference = [
            .004028243493043537, 1.2330614856232538, 9.870115949818725,
            .48179797619192904, .6435466245355551, -.2079266799144402,
            .9237703699928743, .08230314299027032, .2631564266195337, .5614561380745612
        ];
        Assert.Equal(reference.Select(BitConverter.DoubleToInt64Bits),
            result[0]!.AsArray().Select(v => BitConverter.DoubleToInt64Bits(v!.GetValue<double>())));
        Assert.Equal("[4,8,5,8]", result[1]!.ToJsonString());
        Assert.Equal("[\"door\",\"fern\",\"chair\"]", result[2]!.ToJsonString());
        Assert.Equal(reference[0], result[3]!.GetValue<double>());
        Assert.Empty(result[4]!.AsArray());
    }

    [Fact]
    public void OperatorsAndRotationsMatchNumPyAndSciPy()
    {
        using var lua = Scene("""
            local a, b = vec(.2,3,-7), vec{.3,-2,8}
            local m = ry(32) * rx(-19) * rz(70)
            local n = slerp(m, rz(-90), .38)
            return {a+b, a-b, a*b, a/b, a:cross(b), a:dot(b), a.length, m*a, a*m, n*a,
                    (m.T*m):col(3), -a+2*a, (m+m)/2*a, 2-b, a.x, a.y, a.z,
                    slerp(identity(), mat({1,0,0}, {0,-1,0}, {0,0,-1}), .5)*Y}
            """);
        var data = lua.Read("scene")!;
        Near([.5,1,1], data[0]);
        Near([-.1,5,-15], data[1]);
        Near([.06,-6,-56], data[2]);
        Near([.6666666666666667,-1.5,-.875], data[3]);
        Near([10,-3.7,-1.3], data[4]);
        Assert.Equal(-61.94, data[5]!.GetValue<double>(), 12);
        Assert.Equal(7.618398781896364, data[6]!.GetValue<double>(), 12);
        Near([-6.049488234632784, -1.1311185193080788, -4.490463561183618], data[7]);
        Near([5.7759049449801925, -2.0257354262866434, -4.536002430471203], data[8]);
        Near([-3.6568549011414584, 2.9703767360803557, -5.98700879218916], data[9]);
        Near([0,0,1], data[10]);
        Near([.2,3,-7], data[11]);
        Near([-6.049488234632784, -1.1311185193080788, -4.490463561183618], data[12]);
        Near([1.7,4,-6], data[13]);
        Assert.Equal(.2, data[14]!.GetValue<double>());
        Assert.Equal(3, data[15]!.GetValue<int>());
        Assert.Equal(-7, data[16]!.GetValue<int>());
        Near([0,0,1], data[17]);
    }

    [Fact]
    public void HooksCanAskForTheClockAndBodyTransforms()
    {
        using var lua = Scene("""
            return {pose = function(actor, f, v, m)
                local point = body(actor, f)
                local head, chin = keys(f, {{"line.greet.start",3,4}, {"line.greet.end",5,8}})
                return {mat(m)*vec(v)+vec(point), head, chin, ease(f,"line.greet.start","line.greet.end"),
                        pulse(f, "line.greet.end", 10), gia("hand", actor, f)}
            end}
            """);
        lua.Bind("when", args => args[0]!.GetValue<string>() == "line.greet.start" ? 4 : 24);
        lua.Bind("body", args => new JsonArray(args[0]!.GetValue<string>() == "G" ? 1 : 0, args[1]!.GetValue<int>(), -1));
        lua.Bind("hand", _ => JsonValue.Create(new double[] { 6.125, 4, -9 }));
        var result = lua.CallValues("scene", "pose", "G", 14, new double[] { 3, 4, -5 }, Mat.Identity)!;
        Near([4,18,-6], result[0]);
        Assert.Equal(4, result[1]!.GetValue<int>());
        Assert.Equal(6, result[2]!.GetValue<int>());
        Assert.Equal(.5, result[3]!.GetValue<double>());
        Assert.Equal(Math.Exp(-1), result[4]!.GetValue<double>(), 12);
        Near([6.125,4,-9], result[5]);
    }

    [Fact]
    public void RangesAndEndpointInterpolationFollowTheFilmConventions()
    {
        using var lua = Scene("""
            return {clip(vec(-1,.5,5)), linspace(.5,1.5,3), linspace(1,4,3,false),
                    arange(3,-2,-2), arange(3), arange(0),
                    interp({-2,-1,0,1,2,3}, {-1,1,2}, {0,3,4}, -9, 10),
                    mix({1,4,7}, {4,7,10}, .5), sin(vec(0,pi/2,pi)), col("ff0080"),
                    steady({{1,2,3},{2,3,4},{3,4,5}}, 8)[2]}
            """);
        var result = lua.Read("scene")!;
        Near([0,.5,1], result[0]);
        Near([.5,1,1.5], result[1]);
        Near([1,2,3], result[2]);
        Near([3,1,-1], result[3]);
        Near([0,1,2], result[4]);
        Near([], result[5]);
        Near([-9,0,1.5,3,4,10], result[6]);
        Near([2.5,5.5,8.5], result[7]);
        Near([0,1,0], result[8]);
        Near([1,0,128d/255], result[9]);
        Near([2,3,4], result[10]);
    }

    [Theory]
    [InlineData("gia('os.clock')")]
    [InlineData("gia('mm',1,2)")]
    [InlineData("gia('dot', {}, {})")]
    [InlineData("gia('integers', -1, 2, 3)")]
    [InlineData("rng(42):random({65536, 65536})")]
    [InlineData("rng(-1)")]
    [InlineData("gia('fail')")]
    public void BadNativeCallsAreOrdinaryRecoverableLuaFailures(string expression)
    {
        using var lua = Scene("return {bad=function() return " + expression + " end, ok=function() return 23 end}");
        lua.Bind("fail", _ => throw new ArgumentException("bad input"));
        Assert.Throws<InvalidDataException>(() => lua.Call("scene","bad"));
        Assert.Equal(23, lua.Call("scene","ok")!.GetValue<int>());
    }
}
