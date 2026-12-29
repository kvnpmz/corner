using System.Text.Json.Nodes;

namespace Gia.Tests;

internal sealed class SceneTrialFilm : IDisposable
{
    internal readonly string Folder = Directory.CreateTempSubdirectory("trials-").FullName;
    internal readonly Context Context;
    internal readonly Performance Show;
    internal readonly SceneChecks Timeline;
    internal readonly Play Play;
    internal JsonArray Events => Show.Plan.Events;
    internal string Mix => Files.Inside(Context.Out,"audio","mix.wav");
    internal string Cases => Files.Inside(Context.Out,"cases.json");
    internal ProbeCases Probe(bool deep = false, bool replay = false) => new(Cases,deep,replay);

    internal SceneTrialFilm(int frames = 1500, bool follow = false, bool silent = false, bool fixedPeak = false)
    {
        Context = new Context(Program.Home,["--project",Folder]) { Episode=33 };
        var scene = JsonNode.Parse("""
            {"version":1,"actors":{"M":{},"G":{}},"cameras":{"wide":[0,1,1,0,1,0,55]},
             "shots":[{"id":"open","at":0,"camera":"wide","visible":["M"]}],
             "actions":[["answer","M","almost","line.say.end+9"]]}
            """).Obj();
        scene["end"] = follow ? $"line.say.end+{frames-41}" : frames;
        if (fixedPeak) scene.A("actions")[0].Arr()[3] = 50;
        string[]? columns = null;
        var events = new JsonArray();
        if (silent)
        {
            columns = ["fric","round","wide","jaw","tail"];
            scene["actions"] = new JsonArray();
            scene.A("shots").Add(new JsonObject { ["id"]="rest", ["at"]=1, ["camera"]="wide", ["visible"]=new JsonArray() });
        }
        else foreach (var (id,speaker,start,end) in new[] { ("ask","G",0,10),("say","M",20,41) })
        {
            int begin = start*1600+40, stop = end*1600-180;
            events.Add(Data.Object(new { id,speaker,start,end,startSample=begin,endSample=stop,samples=stop-begin }));
        }
        Files.Write(Path.Combine(Context.Film,"scene.lua"),FilmLua.Encode(scene,true));
        Directory.CreateDirectory(Path.GetDirectoryName(Mix)!);
        var plan = Directions.Resolve(scene,events,SceneSetup.ReadHouse(Context.House),columns);
        var art = Animation.Silence(plan);
        foreach (var e in events.Select(Data.Obj))
            for (int f = e.I("start"); f < e.I("end"); f++)
                art[e.S("speaker")][f] = [.1,.2,.3,(f+1)*.01];
        Show = new Performance(plan,Directions.Animate(plan,art),art,Directions.CameraFrames(plan),new());
        Play = new Play(Context,Show);
        Timeline = new SceneChecks(Context,Show);
    }

    internal JsonObject Board(JsonArray shifted) =>
        Directions.Resolve(Show.Plan.Setup.Scene,shifted,Show.Plan.Setup.House,Show.Plan.Columns).Board;

    internal void Soundtrack() => Wave.WriteFloat(Mix,new float[Play.Frames*Sound.Spf*2]);

    internal void Pcm(int bits, int sample = 0, int channel = 0, int value = 0)
    {
        using var writer = new BinaryWriter(File.Create(Mix));
        int width = bits/8, count = 1600*2;
        writer.Write("RIFF"u8);
        writer.Write(36+width*count);
        writer.Write("WAVEfmt "u8);
        writer.Write(16);
        writer.Write((short)1);
        writer.Write((short)2);
        writer.Write(48000);
        writer.Write(48000*2*width);
        writer.Write((short)(2*width));
        writer.Write((short)bits);
        writer.Write("data"u8);
        writer.Write(width*count);
        var data = new byte[width*count];
        BitConverter.GetBytes(value).AsSpan(0,width).CopyTo(data.AsSpan(width*(sample*2+channel)));
        writer.Write(data);
    }

    public void Dispose()
    {
        Play.Dispose();
        Directory.Delete(Folder,true);
    }
}
