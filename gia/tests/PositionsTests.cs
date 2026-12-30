using System.Text.Json.Nodes;

namespace Gia.Tests;

internal sealed class PositionsFilm : IDisposable
{
    internal readonly string Folder = Directory.CreateTempSubdirectory("positions-").FullName;
    internal readonly Context Context;
    internal readonly ScenePlan Plan;
    internal readonly Play Play;
    internal readonly string Audio;
    internal PositionsFilm()
    {
        Context = new Context(Program.Home,["--project",Folder,"direct","33","where","0"]) { Episode = 33 };
        Files.Write(Path.Combine(Context.Film,"scene.lua"),"return {}");
        Files.Write(Path.Combine(Context.Film,"set.lua"),"""
            local d = require("house.drawing")
            local function pose(k,f)
                local p = d.body(k,f)
                p.gun = {{.1,1,0},identity()}
                return p
            end
            return {pose=pose}
            """);
        Files.Write(Path.Combine(Context.Film,"checks.lua"),"""
            local prior
            local function landmarks(k,f,p)
                assert(p.frame == f and p.gun[1][1] == .1)
                assert(p.P["wrist.R"] and p.R.head)
                if prior then assert(not pcall(function() return prior.P.head end)) end
                prior = p
                local x = k == "G" and -.3 or .3
                local out = k == "G" and f >= 4 and f < 6 and 5 or 0
                return {centre={x,1,0},ray={1,0,0},eyes={{x,1.02,0},{x,1.02,0}},
                        mouth={x,.95-out,0},blink=0,talk=0}
            end
            return {landmarks=landmarks}
            """);
        var board = Data.Object(new
        {
            frames=20,
            shots = new[]
            {
                new { id="near",start=0,end=10,duration=10,visible=new[] { "G","M" } },
                new { id="far",start=10,end=20,duration=10,visible=new[] { "M" } }
            }
        });
        var source = new SceneSetup(Data.Object(new { actors = new { G = new { },M = new { } } }),SceneSetup.ReadHouse(Path.Combine(Program.Home,"house")));
        var lines = Data.Array(new[] { new { id="hook",speaker="G",start=2,end=8 } });
        Plan = new ScenePlan(source,lines,board,new(),new(),Perform.Columns);
        var cameras = Enumerable.Range(0,20).Select(f => new CameraRow(f < 10 ? "near" : "far",(0,1,3),(0,1,0),40)).ToArray();
        var tracks = new Animation(Perform.Columns,[],[]);
        foreach (string id in source.Actors.Keys())
        {
            tracks.Actors[id] = Enumerable.Range(0,20).Select(_ => Perform.Row(("y",.96),("seat",0))).ToArray();
            tracks.Silent[id] = new double[20];
        }
        Play = new Play(Context,new Performance(Plan,tracks,[],cameras,new()));
        Audio = Directory.CreateDirectory(Path.Combine(Context.Out,"audio")).FullName;
    }

    internal void Tone()
    {
        foreach (var key in Mixer.Stems.Append("premix"))
        {
            double scale = key switch { "dialogue" => .2,"music" => .02,"premix" => .22,_ => 0 };
            var layer = new float[20*1600*2];
            for (int i = 0; i < layer.Length; i += 2) layer[i] = layer[i+1] = (float)(scale*Math.Sin((i/2)/20d));
            Wave.WriteFloat(Path.Combine(Audio,key+".wav"),layer);
        }
    }

    public void Dispose()
    {
        Play.Dispose();
        Directory.Delete(Folder,true);
    }
}

public sealed class PositionsTests
{
    [Fact]
    public void TheSceneReportsMetresPixelsGazeAndCarriedItems()
    {
        using var film = new PositionsFilm();
        var rows = Positions.Where(film.Play,"0,12",at:["0,1,0","9,1,0"],bones:["wrist.L","absent"]);
        Assert.Equal([(0,"G"),(0,"M"),(0,"@1"),(0,"@2"),(12,"M"),(12,"@1"),(12,"@2")],
            rows.Select(Data.Obj).Select(r => (r.I("frame"),r.S("actor",r.S("point")))));
        var g = rows[0].Obj();
        var m = rows[1].Obj();
        Assert.Equal([-.3,1,0],g["eyes"].Doubles());
        Assert.Equal(0,g.O("looks").N("M"));
        Assert.Equal(180,m.O("looks").N("G"));
        Assert.Equal([360,640],rows[2].Obj().A("px").Select(Data.Int));
        Assert.Null(rows[3].Obj()["px"]);
        Assert.True(g.A("px")[0].Int() < 360);
        Assert.Equal([.1,1,0],g.O("carries").O("gun")["at"].Doubles());
        Assert.Equal(["wrist.L"],g.O("bones").Keys());
        Assert.Equal(["L","R"],g.O("hands").Keys());
        Assert.Equal("G",Positions.Where(film.Play,"12",["G"]).Single().Obj().S("actor"));
    }

    [Fact]
    public void EyesAndSpeechStayInTheFrame()
    {
        using var film = new PositionsFilm();
        var error = Assert.Throws<Failure>(() => Eyes.Opened(film.Play,film.Play.Shots[0]));
        Assert.Equal("near: G's mouth in hook outside the picture on frames 4 to 5",error.Message);
        var (actor,open) = Eyes.Opened(film.Play,film.Play.Shots[1]);
        Assert.Equal("M",actor);
        Assert.Equal([10,11,12,13,14,15,16,17,19],open);
        var face = Eyes.Face(film.Play,"M",14);
        Assert.Throws<Failure>(() => Eyes.Sightline(face,face.Centre));
        Assert.Null(Eyes.Project(film.Play.Show.Cameras[0],(0,1,10)));
    }

    [Fact]
    public void EachEyeMustRetainTheSeriesColourOnOpenFrames()
    {
        var samples = Enumerable.Range(0,6).Select(f => new EyeSample(f,0,50,9,23,16,23)).ToList();
        samples.Add(new EyeSample(6,.15,0,0,0,0,0));
        var rows = new Dictionary<string,List<EyeSample>> { ["far"] = samples };
        var checks = Data.Object(new { contrast = new[] { "far" },blue = new[] { "far" } });
        var result = Eyes.Stats(rows,checks).O("far");
        Assert.Equal(6,result.I("openFrames"));
        Assert.Equal([16,23],result["redPerEye"].Doubles());
        rows["far"] = samples.Select(s => s with { Left=15 }).ToList();
        Assert.Contains("each eye",Assert.Throws<Failure>(() => Eyes.Stats(rows,checks)).Message);
        rows["far"] = samples.Select(s => s with { Blue=4 }).ToList();
        Assert.Contains("iris",Assert.Throws<Failure>(() => Eyes.Stats(rows,checks)).Message);
        rows["far"] = samples.Select(s => s with { Contrast=20 }).ToList();
        Assert.Contains("contrast",Assert.Throws<Failure>(() => Eyes.Stats(rows,checks)).Message);
        rows["far"] = [samples[0]];
        Assert.Contains("insufficient",Assert.Throws<Failure>(() => Eyes.Stats(rows,checks)).Message);
        Assert.Equal(1,Eyes.Stats(rows,checks,(_,a) => Assert.Single(a)).O("far").I("openFrames"));
        rows.Clear();
        Assert.Contains("missing",Assert.Throws<Failure>(() => Eyes.Stats(rows,checks)).Message);
    }

    [Fact]
    public void SpeechLeadsTheOtherStemsMeasuredOverTheSameSpan()
    {
        using var film = new PositionsFilm();
        film.Tone();
        JsonArray Read(string? spec) => Positions.Levels(film.Plan,spec,film.Audio);
        var all = Read(null).Concat(Read("near,3:9")).Select(Data.Obj).ToArray();
        Assert.Equal([("hook",2,8),("near",0,10),("3:9",3,9)],all.Select(r => (r.S("name"),r.I("start"),r.I("end"))));
        Assert.Equal(20,all[0].N("leads"),1);
        Assert.Equal(-13.2,all[0].N("peak"),1);
        Assert.Equal(-160,all[0].N("foley"));
        Assert.Contains("START:END",Assert.Throws<Failure>(() => Read("nobody")).Message);
        Assert.Throws<Failure>(() => Read("10:2"));
    }

    [Fact]
    public void EncodeTheRequestedOpenFramesAndVerifyCoverage()
    {
        using var film = new PositionsFilm();
        var tracking = new SubtitleTrack([],film.Plan.Board.A("shots"));
        var owner = Enumerable.Range(10,6).ToDictionary(i => i,i => ("far","M"));
        var image = new byte[720*1280*3];
        for (int i = 0; i < image.Length; i += 3)
        {
            image[i] = 237;
            image[i+1] = 26;
            image[i+2] = 80;
        }
        var rows = Eyes.Samples(film.Play,tracking,owner,frames => frames.Select(f => (f,image)));
        var result = rows.Single().Obj();
        Assert.Null(result["raw"]);
        Assert.Null(result["warning"]);
        Assert.Empty(result.A("covered"));
        Assert.Equal([3520,3520],result["redPerEye"].Doubles());
        Assert.Empty(Eyes.Samples(film.Play,tracking,owner,frames => frames.Select(f => (f,image)),true));
        Assert.Throws<Failure>(() => Eyes.Samples(film.Play,tracking,owner,frames => frames.Select(f => (f+1,image))));
    }
}
