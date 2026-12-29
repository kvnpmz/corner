namespace Gia.Tests;

public sealed class AuditCodeTests : IDisposable
{
    readonly string root=Directory.CreateTempSubdirectory("audit-code-").FullName;
    readonly AuditCode audit;

    public AuditCodeTests()
    {
        Files.Write(Path.Combine(root,"gia.toml"),$"[paths]\ncorner = \"{root}/corner\"\narchive = \"{root}/archive\"\n");
        audit=new(new Context(root,["metrics"]));
    }

    public void Dispose() => Directory.Delete(root,true);

    string Source(string relative,string text)
    {
        string path=Files.Inside(root,relative);
        Files.Write(path,text);
        return Path.GetDirectoryName(path)!;
    }

    void Cues(string folder)
    {
        Files.Write(Path.Combine(folder,"cues.json"),"""
            {
              "cameras":{"a":[0,0,0,0,0,0,0],"b":{"to":[1,1,1,1,1,1,1]},"c":"own"},
              "shots":[{"at":0,"camera":"a"},{"at":"line.hook.end","camera":"b"},{"at":90,"camera":"c"}],
              "moments":{"turn":"line.hook.end"},
              "actors":{"M":{"stand":[0,0],"idle":"calm"},"G":{"sit":[1,0]}},
              "actions":[["a","M","look","line.hook.start",{"to":"G"}],["b","G","nod",30,{"pitch":6}]]
            }
            """);
        Files.Write(Path.Combine(folder,"voices.json"),"""{"lines":{"hook":{},"reply":{}}}""");
        Files.Write(Path.Combine(folder,"checks/night/options.json"),"""{"hook":[1,2],"reply":[1,2,3]}""");
    }

    void AssertDirections(string folder)
    {
        var d=audit.Directing(folder);
        Assert.Equal((3,1,2,1,1),(d.Shots,d.NamedShots,d.Actions,d.Named,d.Tuned));
        Assert.Equal((1,1,1),(d.Views["fixed"],d.Views["moving"],d.Views["code"]));
        Assert.Equal((2,2,1,2,5),(d.Actors,d.Placed,d.Idle,d.Lines,d.Takes));
        Assert.Equal(["look","nod"],d.Types.Keys);
        Assert.Equal("moments",Assert.Single(d.Names).Key);
    }

    [Fact]
    public void OriginalMeasureSkipsUnchangedStartersAndCountsTheSixReusedLines()
    {
        const string pose="""
            def pose(who, f):
                lean = f / 30
                turn = lean * 2
                nod = turn - lean
                rest = 0
                return lean, turn, nod, rest
            """;
        Source("tools/corner/templates/directed-v1/prepare.py","number = @N@\n");
        Source("archive/part26/prepare.py","number = 26\n");
        string prior=Source("archive/part25/staging.py","import math\n\n\n"+pose+"\n");
        string folder=Source("archive/part26/staging.py","\"\"\"Own scene.\"\"\"\nimport numpy as np\n# a remark\n\n\n"+pose+
            "\n\n\ndef lamp(n, rate):\n    return np.arange(n) / rate\n");
        Cues(folder);
        AssertDirections(folder);
        var code=audit.Code(folder,26);
        Assert.Equal((10,6,4),(code.Lines,code.Copied,code.Lines-code.Copied));
        Assert.Equal(new AuditCode.Source("staging.py",10,6),Assert.Single(code.Files));
        Assert.Equal(6,code.Sources["part25"]);
        Assert.Equal(6,code.Purposes["movement"]);
        Assert.Equal(0,code.Fresh["movement"]);
        Assert.Equal("np.arange",audit.Functions(folder,26).Single(f=>f.Name=="lamp").Wraps);
        Assert.Equal(7,audit.Code(prior,25).Lines);
    }

    [Fact]
    public void CountOnlyTheHookInsideSceneAndReadTheCompiledCuesWithoutRunningALine()
    {
        string folder=Source("films/31/scene.lua","""
            local scene = {shots={}}
            function scene.camera(shot, f)
                return camera.lens(shot, f)
            end
            error("Never execute film code to measure it.")
            return scene
            """);
        Source("films/31/voices.lua","return {voices={}}\n");
        Source("films/31/sound.lua","local s = require('house.audio')\nfunction s.design() return true end\nreturn s\n");
        Source("films/31/glow.glsl","float glow() {\n  return 1.;\n}\n");
        Cues(Path.Combine(folder,"out"));
        AssertDirections(folder);
        var code=audit.Code(folder,31);
        Assert.Equal((6,3,9,0),(code.Lua,code.Shader,code.Lines,code.Python));
        Assert.Equal(3,code.Purposes["camera"]);
        Assert.Equal(3,code.Purposes["sound"]);
        Assert.Equal(3,code.Purposes["light and shaders"]);
        Assert.Equal("audio",Assert.Single(code.Engine));
        Assert.DoesNotContain(code.Files,s=>s.File=="voices.lua");
        Assert.Equal("camera.lens",audit.Functions(folder,31).Single(f=>f.Name=="camera").Wraps);
    }

    [Fact]
    public void AwardAnOverlappingWindowToItsLatestSourceAndNeverCountAFourLineCoincidence()
    {
        const string old="A=1\nB=2\nC=3\nD=4\nE=5\n";
        Source("archive/part27/prop.py",old+"F=6\n");
        Source("archive/part28/set.py",old);
        Source("archive/part29/lights.glsl","A=1\nB=2\nC=3\nD=4\n");
        string folder=Source("archive/part29/staging.py",old+"F=6\n");
        var code=audit.Code(folder,29);
        Assert.Equal(6,code.Copied);
        Assert.Equal(5,code.Sources["part28"]);
        Assert.Equal(1,code.Sources["part27"]);
        Assert.Equal(4,code.Fresh["light and shaders"]);
    }

    [Fact]
    public void GroupShortHelpersByCallsIgnoringTheHookAndItsLocalVariables()
    {
        Source("corner/engine/hands.py","def grip(p): return p\n");
        Source("archive/part26/blocking.py","def grip(p):\n    p.touch()\n    return hands.palm(p)\n");
        Source("archive/part27/blocking.py","def pick(m):\n    return hands.palm(m)\ndef pose(m):\n    return hands.palm(m)\n");
        var table=audit.Recurring([27],[27]);
        Assert.Contains("| `grip`, `pick` | 26, 27 | 5 | `hands.palm` | `hands.grip` | WRITE |",table);
        Assert.DoesNotContain("pose",table);
        Assert.Equal("Nothing in this batch.",audit.Recurring([26],[26]));
    }

    [Fact]
    public void DecoratedFunctionsIncludeCallsInsideFormattedStringsAndTheirNestedHelpers()
    {
        string folder=Source("archive/part30/staging.py","""
            @cache
            def prop(f):
                def label(m):
                    m.text(f"Ready {b.minute(f)}")
                return label
            """);
        Assert.Equal(5,Assert.Single(audit.Code(folder,30).Blocks).Size);
        Assert.Collection(audit.Functions(folder,30),
            outer=>Assert.Equal(("prop",2,4,"b.minute"),(outer.Name,outer.A,outer.Size,outer.Wraps)),
            inner=>Assert.Equal(("label",3,2,"b.minute"),(inner.Name,inner.A,inner.Size,inner.Wraps)));
    }
}
