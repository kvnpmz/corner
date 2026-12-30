using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class HooksTests
{
    static string Root => Environment.GetEnvironmentVariable("GIA_ROOT")
        ?? throw new InvalidOperationException("Run tests through gia.");

    [Fact]
    public void ASceneCanOmitTheSetAndReturnMultipleValues()
    {
        string folder = Directory.CreateDirectory(Path.Combine(Root, ".build", "tmp", Path.GetRandomFileName())).FullName;
        try
        {
            Files.Write(Path.Combine(folder,"scene.lua"), """
                return {
                    camera = function(f, shot) return {0,2,3,1,1,1,35} end,
                    several = function() return 1, nil, false, nil end
                }
                """);
            using var lua = new FilmLua(folder, Path.Combine(Root, "house"));
            var setup = new SceneSetup(Data.Object(new { actors = new { M = new { } } }), new());
            var plan = new ScenePlan(setup, [], new(), new(), new(), []);
            var hooks = new FilmHooks(lua, plan);
            Assert.False(lua.Has("set","prop"));
            Assert.Throws<InvalidDataException>(() => lua.Read("set"));
            Assert.Null(hooks.Base("M", 0, [0,0,0,0]));
            Assert.Equal(new double[]{0,2,3,1,1,1,35}, hooks.Camera(12, new()));
            Assert.Throws<Failure>(() => hooks.Prop("seat", 12));
            Assert.Equal("[1,null,false,null]", lua.CallTuple("scene", "several").ToJsonString());
        }
        finally { Directory.Delete(folder, true); }
    }

    [Fact]
    public void APropCanFollowAnotherPropButCannotCallItselfForever()
    {
        string folder = Directory.CreateDirectory(Path.Combine(Root, ".build", "tmp", Path.GetRandomFileName())).FullName;
        try
        {
            Files.Write(Path.Combine(folder,"scene.lua"), """
                return {prop = function(name, f)
                    if name == "seat" then return vec(3,4,5), ry(90) end
                    if name == "cycle" then return prop_at("cycle", f) end
                    if name == "tooLong" then
                        local position = prop_at("seat", f)
                        while true do position[1] = position[1] + 1 end
                    end
                    local origin, turn = prop_at("seat", f)
                    local left, _, up = spot("stop", f, "R")
                    return origin + turn*Z + left + up, turn
                end}
                """);
            using var lua = new FilmLua(folder, Path.Combine(Root, "house"));
            var setup = new SceneSetup(Data.Object(new { actors = new { M = new { } } }), new());
            var hooks = new FilmHooks(lua, new ScenePlan(setup, [], new(), new(), new(), []));
            hooks.Attach((key, f, side) => (key == "stop" && side == "R" ? new Vec(f,0,0) : Vec.Zero,
                Mat.Identity, Vec.UnitY), hooks.Prop);
            var (at, turn) = hooks.Prop("cup", 9);
            Assert.InRange((at - new Vec(13,5,5)).Length, 0, 1e-12);
            Assert.InRange((turn * Vec.UnitZ - Vec.UnitX).Length, 0, 1e-12);
            Assert.Contains("nested prop", Assert.Throws<InvalidDataException>(() => hooks.Prop("cycle", 7)).Message);
            Assert.Contains("instruction limit", Assert.Throws<InvalidDataException>(() => hooks.Prop("tooLong", 8)).Message);
            Assert.Equal(at, hooks.Prop("cup", 9).Item1);
        }
        finally { Directory.Delete(folder, true); }
    }

    [Fact]
    public void HouseRulesWalkerAndCameraMatchTheAuthor()
    {
        using var lua = new FilmLua(Path.Combine(Root, "films", "56"), Path.Combine(Root, "house"));
        JsonObject Pose(int frame) => lua.Call("blocking", "base", "G", frame, new JsonArray(), new JsonArray()).Obj();
        Assert.Null(lua.Call("blocking", "base", "M", 7, new JsonArray(), new JsonArray()));
        Assert.Equal(32, Pose(793).N("yaw"));
        Assert.Equal(167, Pose(794).N("yaw"));
        Assert.Equal(-3.5131565447938096, Pose(854).N("gazeY"), 12);
        Assert.Equal(-.976094353579354, Pose(1491).N("brow"), 12);
        var ankles = lua.Call("blocking", "ankles", 872).Obj();
        Assert.Equal(.08530810546875, ankles["R"]![0]![0].Num(), 12);
        Assert.Equal(-1.261, ankles["L"]![0]![2].Num(), 12);
        var ride = lua.CallTuple("blocking", "camera", 1790, new JsonObject());
        Assert.Equal(10.023321409877106, ride[0]![2].Num(), 12);
        Assert.Equal(4.0071, ride[1]![2].Num(), 12);
        Assert.Equal(41.99452378243059, ride[2].Num(), 12);
    }
}
