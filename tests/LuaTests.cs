using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class LuaTests : IDisposable
{
    static string Root => Environment.GetEnvironmentVariable("GIA_ROOT")
        ?? throw new InvalidOperationException("Run tests through gia.");

    readonly string folder = Path.Combine(Root, ".build", "tmp", Path.GetRandomFileName());
    readonly string film;
    readonly string house;

    public LuaTests()
    {
        film = Directory.CreateDirectory(Path.Combine(folder, "film")).FullName;
        house = Directory.CreateDirectory(Path.Combine(folder, "house")).FullName;
    }

    void Write(string source, string module = "scene") =>
        File.WriteAllText(Path.Combine(film, module + ".lua"), source);

    public void Dispose() => Directory.Delete(folder, true);

    [Fact]
    public void ProbeRunsTheRealHouseFileInAnIsolatedState()
    {
        Assert.Equal("Lua 5.4", FilmLua.Probe(Root));
        File.WriteAllText(Path.Combine(house, "probe.lua"), "return {}");
        Assert.Throws<InvalidDataException>(() => FilmLua.Probe(folder));
    }

    [Theory]
    [InlineData("io.open('film')")]
    [InlineData("os.clock()")]
    [InlineData("debug.getregistry()")]
    [InlineData("load('return 0')()")]
    [InlineData("dofile('module.lua')")]
    [InlineData("loadfile('module.lua')")]
    [InlineData("package.loadlib('module.so', 'init')")]
    [InlineData("math.randomseed()")]
    [InlineData("string.dump(require)")]
    [InlineData("('').dump(require)")]
    [InlineData("require('../other')")]
    [InlineData("require('/other')")]
    [InlineData("require('house/other')")]
    [InlineData("require('scene')")]
    [InlineData("require('other\\000x')")]
    [InlineData("require('os')")]
    [InlineData("require('package')")]
    [InlineData("require('coroutine')")]
    public void RejectsUnsealedCalls(string expression)
    {
        File.WriteAllText(Path.Combine(folder, "other.lua"), "return true");
        Write("return " + expression);
        Write("return {ok = true}", "allowed");
        using var lua = new FilmLua(film, house);
        Assert.Throws<InvalidDataException>(() => lua.Read("scene"));
        Assert.True(lua.Read("allowed")!["ok"]!.GetValue<bool>());
    }

    [Fact]
    public void RefusesBytecodeAndSymbolicLinks()
    {
        File.WriteAllBytes(Path.Combine(film, "bytecode.lua"), [27, 76, 117, 97, 84]);
        using var lua = new FilmLua(film, house);
        var error = Assert.Throws<InvalidDataException>(() => lua.Read("bytecode"));
        Assert.Contains("binary", error.Message);
        File.WriteAllText(Path.Combine(folder, "elsewhere.lua"), "return 0");
        File.CreateSymbolicLink(Path.Combine(film, "link.lua"), Path.Combine(folder, "elsewhere.lua"));
        Assert.Throws<InvalidDataException>(() => new FilmLua(film, house));
        var link = Path.Combine(folder, "folderLink");
        Directory.CreateSymbolicLink(link, house);
        Assert.Throws<InvalidDataException>(() => new FilmLua(link, house));
    }

    [Fact]
    public void CachesModulesOnlyInsideTheirOwnState()
    {
        Write("counter = (counter or 0) + 1 return {counter}", "helper");
        File.WriteAllText(Path.Combine(house, "config.lua"), "return {scale = 2}");
        Write("""
            local a = require("helper")
            local b = require("helper")
            local c = require("config")
            assert(a == b and a[1] == 1)
            return { base = function(frame, actor)
                counter = counter + 1
                return {frame * c.scale, actor, counter, math.random()}
            end, title = "Scene" }
            """);
        using var one = new FilmLua(film, house, 12);
        using var two = new FilmLua(film, house, 12);
        using var three = new FilmLua(film, house, 13);
        Assert.True(one.Has("scene", "base"));
        Assert.False(one.Has("scene", "camera"));
        Assert.False(one.Has("scene", "title"));
        Assert.Throws<InvalidDataException>(() => one.Call("scene", "camera"));
        Assert.Equal("{\"title\":\"Scene\"}", one.Read("scene")!.ToJsonString());
        var result = one.Call("scene", "base", 17, "M")!;
        Assert.Equal(34, result[0]!.GetValue<int>());
        Assert.Equal("M", result[1]!.GetValue<string>());
        Assert.Equal(2, result[2]!.GetValue<int>());
        Assert.True(JsonNode.DeepEquals(result, two.Call("scene", "base", 17, "M")));
        Assert.False(JsonNode.DeepEquals(result, three.Call("scene", "base", 17, "M")));
        Assert.Equal(3, one.Call("scene", "base", 17, "M")![2]!.GetValue<int>());
    }

    [Fact]
    public void KeepsJsonTypesAndStringsInModuleAndHookResults()
    {
        var input = JsonNode.Parse("""
            {"z":[0.12,7,true,false,null,[],{},[null]],"":null,"end":"line.id.end-4","a\u0000b":"\u0000\r\n\\\" 💚 š",
             "bounds":[-9223372036854775808,9223372036854775807,5e-220,1.79e308],"malice":"\"} error('oops')"}
            """)!;
        Write(FilmLua.Encode(input, true));
        Write(FilmLua.Encode(input), "plain");
        Write("""
            return {
                echo = function(value) return value end,
                frame = function(value) return {n = value.n + 1, id = value.id, list = value.list} end,
                empty = function() return nil end
            }
            """, "hooks");
        using var lua = new FilmLua(film, house);
        var ordered = lua.Read("scene")!;
        Assert.True(JsonNode.DeepEquals(input, ordered));
        Assert.Equal(input.AsObject().Select(x => x.Key), ordered.AsObject().Select(x => x.Key));
        Assert.True(JsonNode.DeepEquals(input, lua.Read("plain")));
        Assert.True(JsonNode.DeepEquals(input, lua.Call("hooks", "echo", input)));
        Assert.Null(lua.Call("hooks", "empty"));
        var args = new JsonObject { ["n"] = 9, ["id"] = "x", ["list"] = new JsonArray() };
        Assert.Equal("{\"id\":\"x\",\"list\":[],\"n\":10}", lua.Call("hooks", "frame", args)!.ToJsonString());
    }

    [Theory]
    [InlineData("local t = {} t[1] = t return t")]
    [InlineData("return { [0] = 'a' }")]
    [InlineData("return { [1] = 'a', [3] = 'b' }")]
    [InlineData("return { [1] = 'a', name = 'b' }")]
    [InlineData("return { nested = { x = function() return 1 end } }")]
    [InlineData("return { [false] = 1 }")]
    [InlineData("return 0/0")]
    [InlineData("return 1/0")]
    [InlineData("return ordered{ 'a', 1, 'a', 2 }")]
    [InlineData("return array{ name = 'a' }")]
    [InlineData("local t = {} for i = 1, 80 do t = {t} end return t")]
    public void RejectsAmbiguousOrUnrepresentableResults(string source)
    {
        Write(source);
        using var lua = new FilmLua(film, house);
        Assert.Throws<InvalidDataException>(() => lua.Read("scene"));
    }

    [Theory]
    [InlineData("while true do end", "instruction limit")]
    [InlineData("return string.rep('x', 200000000)", "memory")]
    public void ARunawayModuleStopsAndReleasesTheState(string source, string cause)
    {
        Write(source);
        Write("return 42", "after");
        using var lua = new FilmLua(film, house);
        var error = Assert.Throws<InvalidDataException>(() => lua.Read("scene"));
        Assert.Contains(cause, error.Message);
        Assert.Equal(42, lua.Read("after")!.GetValue<int>());
    }
}
