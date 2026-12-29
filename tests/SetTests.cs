using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class SetTests : IDisposable
{
    private static string Root => Environment.GetEnvironmentVariable("GIA_ROOT")
        ?? throw new InvalidOperationException("Run tests through gia.");
    private readonly string folder = Directory.CreateDirectory(Path.Combine(Root, ".build", "tmp", Path.GetRandomFileName())).FullName;
    private FilmLua Script(string? set = null, string? checks = null)
    {
        if (set != null) Files.Write(Path.Combine(folder, "set.lua"), set);
        if (checks != null) Files.Write(Path.Combine(folder, "checks.lua"), checks);
        return new FilmLua(folder, Path.Combine(Root, "house"));
    }

    private static LuaSet Scene(FilmLua lua, double x = 0, bool prop = false, CameraRow[]? cameras = null)
    {
        var setup = new SceneSetup(Data.Object(new { actors = new { G = new { } } }), new());
        var board = Data.Object(new { frames = 3, shots = new[] { new { start = 0, end = 3, set = "shop", visible = new[] { "G" } } } });
        if (prop) board["stage"] = Data.Object(new { props = new { case1 = new { at = "lua" }, case2 = new { at = "lua" } } });
        var plan = new ScenePlan(setup, [], board, new(), new(), Perform.Columns);
        var tracks = Enumerable.Range(0, 3).Select(f => Perform.Row(("x", x + f), ("y", .96), ("seat", 0), ("yaw", f * 9))).ToArray();
        var art = new Animation(Perform.Columns, new() { ["G"] = tracks }, new() { ["G"] = [0, .2, 0] });
        var show = new Performance(plan, art, [], cameras ?? [], new());
        var crew = Performance.Playback(plan, art, new FilmHooks(lua, plan));
        return new LuaSet(lua, show, crew);
    }

    public void Dispose() => Directory.Delete(folder, true);

    [Fact]
    public void AStoryTestCanSeeWhichWalkersAreHidden()
    {
        using var lua=Script(checks:"""
            local function street(m,f)
                m:walker(1,f,{-.6,0,0},0,true)
                m:walker(3,f,{.6,0,0},0,true)
                if f==1 then m:box({-.55,1,1},{.95,2.4,.2},"ffffff") end
            end
            local function check(play)
                assert(play.crowd(0,street)==2,"clear street")
                assert(play.crowd(1,street)==1,"behind the wall")
                assert(play.crowd(0,street,200000)==0,"too few pixels")
            end
            local function test_past(play) play.crowd(3,street) end
            local function test_small(play) play.crowd(1,street,0) end
            return {check=check,test_past=test_past,test_small=test_small}
            """);
        var lens=new CameraRow("lane",(0,1.4,5),(0,.9,0),48);
        var scene=Scene(lua,cameras:[lens,lens,lens]);
        Assert.Null(scene.Test("check"));
        Assert.Contains("choose a frame",Assert.Throws<Failure>(()=>scene.Test("test_past")).Message);
        Assert.Contains("pixel minimum",Assert.Throws<Failure>(()=>scene.Test("test_small")).Message);
        Assert.Null(scene.Test("check"));
        using var after=new HeadlessGL();
        after.Check("drawing after a crowd check");
    }

    [Fact]
    public void AFilmWithOnlyAnEditUsesTheCrewAndDaylight()
    {
        using var lua = Script(checks: """
            local d = require("house.drawing")
            return {hand=function() return d.pose("G",1).P["wrist.R"] end}
            """);
        var scene = Scene(lua);
        var p = scene.Pose("G", 1);
        Assert.False(scene.HasPose);
        Assert.False(scene.HasCar);
        Assert.True(scene.Shadows);
        Assert.Null(scene.Paint);
        Assert.Equal("day", scene.Light("shop").Str());
        Assert.Null(scene.Car(1));
        Assert.Empty(scene.Values(1));
        Assert.Empty(scene.Extra(1));
        Assert.Empty(scene.Maps());
        Assert.Empty(scene.Build("shop").Batches);
        Assert.Equal(.2, p.Talk, 12);
        Assert.Equal(p.P["wrist.R"], Vec.From(scene.Call("checks", "hand")));
    }

    [Fact]
    public void AJointLookupFollowsTheNewSolveAndDoesNotLeakIntoAnotherCallOrFilm()
    {
        const string source = """
            local d = require("house.drawing")
            local saved
            local function pose(key,f)
                local p = d.body(key,f)
                local a = d.hang(p,-1)
                local before = p.P["wrist.R"]
                d.repose(p,{R=a},nil,.38)
                assert(p.P.absent == nil and p.R.absent == nil)
                assert(length(before-p.P["wrist.R"]) > .001)
                local old = p.P.root
                old[1] = -300
                assert(p.P.root.x == p.origin.x)
                assert(not pcall(function() p.R.head = identity() end))
                assert(not pcall(function() p.P.root = O end))
                assert(getmetatable == nil and setmetatable == nil and rawset == nil)
                p.grip_error = {length(p.P["wrist.R"]-a.wrist),p.P.root.x}
                p.smile = .48
                if saved then
                    local ok,err = pcall(function() return saved.head end)
                    assert(not ok and err:find("another drawing call"))
                end
                saved = p.R
                return p
            end
            return {pose=pose}
            """;
        using var first = Script(source);
        using var second = Script(source);
        var a = Scene(first, 10);
        var b = Scene(second, -10);
        Assert.True(a.HasPose);
        foreach (int frame in new[] { 0, 2, 1 })
        {
            var left = a.Pose("G", frame);
            var right = b.Pose("G", frame);
            Assert.Equal(.38, left.Talk);
            Assert.Equal(.48, right.Smile);
            Assert.Equal(10 + frame, LuaSet.Fields(left).A("grip_error")[1].Num());
            Assert.Equal(-10 + frame, LuaSet.Fields(right).A("grip_error")[1].Num());
            Assert.Equal(20, left.P["wrist.R"].X - right.P["wrist.R"].X, 10);
            Assert.Equal(left.R["head"], right.R["head"]);
        }
        Assert.Equal(5, Scene(first, 4).Pose("G", 1).Origin.X);
        Assert.Throws<InvalidDataException>(() => first.Call("set", "pose", "G", 1));
    }

    [Fact]
    public void DynamicMeshCallbacksRestoreEveryPlacementAndCacheLocalShapes()
    {
        using var lua = Script("""
            local built = 0
            local function make(m)
                built = built+1
                m:box({0,0,0},{1,2,3},"ff0000","panel",1,11)
            end
            local function moving(m,f)
                if f == 0 then
                    m:at(X,ry(40),function() m:part("broken",function() error("failed drawing") end) end)
                end
                if f == 1 then
                    m:part("broken",function() end)
                    m:at(X,function() m:part("panel",make) end)
                    m:at(Y,function() m:part("panel",make) end)
                end
                if f == 2 then m:ball(X,1,"ff0000","panel",100000) end
            end
            return {moving=moving, values=function() return {built=built} end}
            """);
        var scene = Scene(lua);
        var mesh = new Mesh { Pos = new Vec(4, 5, 6), Rot = Model.Rz(90) };
        Assert.Contains("failed drawing", Assert.Throws<InvalidDataException>(() => scene.Moving(mesh, 0)).Message);
        Assert.Equal(new Vec(4, 5, 6), mesh.Pos);
        Assert.Equal(Model.Rz(90), mesh.Rot);
        Assert.Throws<InvalidDataException>(() => scene.Moving(mesh, 2));
        scene.Moving(mesh, 1);
        Assert.Equal(1, scene.Values(1).I("built"));
        Assert.Equal(2, mesh.Batches["panel"].Count);
        var expected = new Mesh { Pos = mesh.Pos, Rot = mesh.Rot };
        foreach (var p in new[] { Model.X, Model.Y })
            using (expected.At(p)) expected.Box(Vec.Zero, (1,2,3), "ff0000", "panel", 1, 11);
        Assert.Equal(expected.Pack()["panel"], mesh.Pack()["panel"]);
    }

    [Fact]
    public void PaintersUseTheSameCrewAsTheEditAndSupportNestedPropHooks()
    {
        using var lua = Script("""
            local d = require("house.drawing")
            local function prop(name,f)
                if name == "case1" then return vec(1,2,3),ry(90) end
                local o,r = prop_at("case1",f)
                return o+r*Z,r
            end
            local function paint(m,f)
                local p = d.crew("G",f)
                m:box(O,{1,1,1},"ffffff","case",1,p.origin.x)
            end
            return {prop=prop,props={case1=paint,case2=paint}}
            """);
        var scene = Scene(lua, 4, true);
        Assert.Equal(new[] { "case1", "case2" }, scene.Painters);
        var mesh = new Mesh();
        scene.DrawProps(mesh, 1, new HashSet<string> { "case2" });
        var expected = new Mesh();
        using (expected.At((2,2,3), Model.Ry(90))) expected.Box(Vec.Zero, Vec.One, "ffffff", "case", 1, 5);
        Assert.Equal(expected.Pack()["case"], mesh.Pack()["case"]);
        scene.DrawProps(mesh, 2);
        Assert.Equal(3, mesh.Batches["case"].Count);
        Assert.Throws<Failure>(() => Scene(lua));
    }

    [Fact]
    public void StaticSetShapesCanShareAMapAndChangeLightAndCarBySet()
    {
        using var lua = Script("""
            local d = require("house.drawing")
            local function shop(m)
                m:lathe(O,{{0,1},{1,1},{2,.5}},"aaaaaa","lamp",6,.5,4)
                m:rings({{O,X,Z},{Y,Y+X,Y+Z}},"aabbcc","shade")
                m:quad({O,X,X+Y,Y},"ffffff","label")
                m:tube({O,Y,Y+X},{.1,.2,.3},"ccaa00","metal")
            end
            local function maps()
                local page = d.page(8,6,"ffffff")
                page:rectangle({0,1,4,4},"006633")
                page:line({4,4,5,4},"000000",1)
                return {label=page:image()}
            end
            return {maps=maps,sets={shop=shop,yard=shop},light={shop="night"},car={shop=true},shadows=false}
            """);
        var scene = Scene(lua);
        Assert.False(scene.Shadows);
        Assert.True(scene.HasCar);
        Assert.Equal("night", scene.Light("shop").Str());
        Assert.Equal("day", scene.Light("yard").Str());
        Assert.Empty(scene.Car(0)!);
        var mesh = scene.Build("shop");
        Assert.Equal(new[] { "lamp","shade","label","metal" }, mesh.Batches.Keys);
        var page = scene.Maps()["label"];
        Assert.Equal((8,6), (page.Width,page.Height));
        Assert.Equal(new[] { 0f, .4f, .2f }, page.Data[24..27]);
        Assert.Equal(new[] { 0f, 0f, 0f }, page.Data[108..111]);
        Assert.Throws<InvalidDataException>(() => scene.Build("missing"));
    }

    [Theory]
    [InlineData("return {paint='../wrong.glsl'}")]
    [InlineData("return {paint='/other/film.glsl'}")]
    [InlineData("return {paint='scene.lua'}")]
    [InlineData("return {paint='.hidden.glsl'}")]
    [InlineData("return {paint='media/light.glsl'}")]
    public void PaintNamesStayInsideTheFilm(string source)
    {
        using var lua = Script(source);
        Assert.Throws<Failure>(() => Scene(lua));
    }

    [Fact]
    public void PageHandlesExpireAndOversizedShapesCannotAllocate()
    {
        using var lua = Script("""
            local d = require("house.drawing")
            local saved
            local function maps()
                local fresh = d.page(5,5)
                if saved then return {bad=saved:image()} end
                saved = fresh
                return {ok=fresh:image()}
            end
            return {
                maps=maps,
                extra=function() return d.page(8192,8192) end,
                sets=function(m)
                    m:at(X,function() m:ball(O,1,"00ff00","large",8192) end)
                end
            }
            """);
        var scene = Scene(lua);
        Assert.Equal(5, scene.Maps()["ok"].Width);
        Assert.Contains("another drawing call", Assert.Throws<InvalidDataException>(() => scene.Maps()).Message);
        Assert.Contains("pixels", Assert.Throws<InvalidDataException>(() => scene.Extra(0)).Message);
        Assert.Contains("vertices", Assert.Throws<InvalidDataException>(() => scene.Build("shop")).Message);
    }

    [Fact]
    public void AStreetCanSupplyCurvedAndStationaryWalksAndPassingVehicles()
    {
        using var lua = Script("""
            local function lateral(f) return .2*sin(f*.074) end
            local function road(m)
                m:at({3,0,1},ry(15),function() m:vehicle("van",4) end)
                m:walker(13,49.75,{-1,0,.75},-30,false,37,lateral)
                m:walker(2,18,{1,0,-4},55,true,32,lateral)
                m:walker(4,12,{1,0,5})
            end
            return {sets=road,street=true}
            """);
        var scene = Scene(lua);
        Assert.True(scene.Street);
        Assert.True(scene.Single);
        var got = scene.Build("shop").Pack();
        var expected = new Mesh();
        double Lateral(double f) => .2*Math.Sin(f*.074);
        using (expected.At((3,0,1), Model.Ry(15))) StreetLife.Vehicle(expected, "van", 4);
        StreetLife.Walker(expected, 13, 49.75, (-1,0,.75), -30, false, 37, Lateral);
        StreetLife.Walker(expected, 2, 18, (1,0,-4), 55, true, 32, Lateral);
        StreetLife.Walker(expected, 4, 12, (1,0,5));
        Assert.Equal(expected.Batches.Keys, got.Keys);
        foreach (var (key, data) in expected.Pack()) Assert.Equal(data, got[key]);
    }

    [Fact]
    public void TheFilmCanChoosePainterOrderAndFlashTiming()
    {
        using var lua = Script("""
            local d = require("house.drawing")
            local function prop(name,f) return O, identity() end
            local function mark(m,f)
                local muzzle = d.muzzle()
                m:box(muzzle,{.01,.01,.01},"ffff00")
            end
            return {prop=prop,props={{"case2",mark},{"case1",d.pistol({1,10},.69)}}}
            """);
        var scene = Scene(lua, prop: true);
        Assert.Equal(new[] { "case2","case1" }, scene.Painters);
        foreach (int frame in new[] { 0, 1, 2 })
        {
            var got = new Mesh();
            var expected = new Mesh();
            scene.DrawProps(got, frame);
            expected.Box(MarvPistol.Muzzle, (.01,.01,.01), "ffff00");
            MarvPistol.Show(expected, frame, [1,10], .69);
            var batches = got.Pack();
            Assert.Equal(expected.Batches.Keys, batches.Keys);
            foreach (var (key, data) in expected.Pack()) Assert.Equal(data, batches[key]);
        }
    }
}
