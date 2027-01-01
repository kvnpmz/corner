using System.Text.Json.Nodes;

namespace Gia.Tests;

internal sealed class ReviewProject : IDisposable
{
    public readonly Context Ctx;
    public string Movie => Local($"candidate_{Ctx.Episode}.mp4");
    public string Sha => Files.Sha(Movie);
    public string CardPath => Files.Inside(Ctx.Film,"card.md");
    public string NotesPath => Files.Inside(Ctx.Film,"notes.md");
    public string Draft => Card.Heading(Ctx,26,"Late Bus")+"\n\n"+
        "Story • Two men, one bus stop: neither will sit first.\nCast • Marv (M), Gus (G)\n"+
        "Wardrobe • Tux • plum check\nEnding • The bus passes them\n"+
        "Worth copying • bus stop, shelter (set.lua shelter); sideways look, side-eye (sound.lua glance)\n";

    internal ReviewProject()
    {
        string folder=Files.Inside(Program.Home,".build","tmp",Path.GetRandomFileName());
        Directory.CreateDirectory(folder);
        Files.Write(Path.Combine(folder,"gia.toml"),"[series]\nname = \"Goon Intelligence Agency\"\n[paths]\ncorner = \"\"\n");
        Ctx=Command("review","26");
        Ctx.Episode=26;
        Files.Write(CardPath,Draft);
        Files.Write(Files.Inside(Ctx.Film,"set.lua"),"local function shelter() return 2 end\nreturn {shelter=shelter}\n");
        Files.Write(Files.Inside(Ctx.Film,"sound.lua"),"return {glance=function() end}\n");
        Files.Write(Files.Inside(Ctx.Film,"checks.lua"),"return {test_cat=function() end}\n");
        Contracts.Provision(Ctx,26);
        Directory.CreateDirectory(Check("."));

        Context Command(params string[] args)=>new(Program.Home,["--project",folder,..args]);
    }

    public void Dispose() => Directory.Delete(Ctx.Root,true);
    public string Local(string name) => Files.Inside(Ctx.Out,name);
    public string Check(string name) => Files.Inside(Ctx.Out,"checks",name);
    public Context Command(params string[] args)=>new(Program.Home,["--project",Ctx.Root,..args]);
    public Result Review(params string[] args) => ReviewCommand.Run(Command(["review","26",..args]));
    public string Tone(string name,double volume=.2,int seconds=1)
    {
        string file=Ctx.PathTo(name);
        Directory.CreateDirectory(Path.GetDirectoryName(file)!);
        Wave.WriteMono(file,Enumerable.Range(0,48000*seconds).Select(i=>(float)(volume*Math.Sin(2*Math.PI*i/120))).ToArray());
        return file;
    }

    public void MovieFile(string colour="red",int width=720,int frames=80,bool sound=false,string? target=null)
    {
        string[] audio=sound ? ["-f","lavfi","-i","sine=sample_rate=48000:duration=1","-ac","2"] : [];
        ProcessTool.Run("ffmpeg",["-v","error","-nostdin","-y","-f","lavfi","-i",$"color=c={colour}:s={width}x{width*16/9}:r=30:d={frames/30d:R}",
            ..audio,"-threads","1","-preset","ultrafast",target ?? Movie]).Require("synthetic comparison movie");
        if (target!=null) return;
        var shots=frames==80 ? new[] {new {id="wall",start=0,end=20},new {id="charge",start=20,end=65},new {id="desk",start=65,end=80}}
            : [new {id="wide",start=0,end=frames}];
        Files.Save(Local("shots.json"),new {frames,shots});
        Prepare(frames,shots.Length);
    }

    public void Prepare(int frames=30,int shots=1)
    {
        if (!File.Exists(Movie)) Files.Write(Movie,"candidate");
        if (!File.Exists(Local("shots.json"))) Files.Save(Local("shots.json"),new {frames,shots=new[] {new {id="wide",start=0,end=frames}}});
        string sha=Sha,rel=Path.GetRelativePath(Ctx.Root,Movie);
        Files.Write(Local("candidate.sha256"),$"{sha}  {rel}\n");
        var (checks,render)=RatchetTests.Sample();
        checks=checks.Merge(Data.Object(new
        {
            sha256=sha,bytes=new FileInfo(Movie).Length,file=rel,frames,shots,voices=3,camera_frames=frames,
            mix_samples_per_channel=frames*1600,duration_seconds=frames/30d,
            noncut_extrema_frame_value=new {motion=new[] {new[] {1,2},new[] {frames-1,7}}},
            intentional_holds=new[] {new {shot="wide",start=2,end=9,why="nobody answers."}},offscreen_lines=new[] {"daddy","song"}
        }));
        render["frames"]=frames;
        render["movie"]=sha;
        Files.Save(Check("checks.json"),checks);
        Files.Save(Check("render.json"),render);
        var what=new {id="what",text="What <drop>?",heard="What D R O",startSample=0,endSample=12000,wordsMatch=false,internalQuietMs=0};
        Files.Save(Check("audio-review.json"),new
        {
            sha256=sha,inspect=new[] {"what"},lines=new[] {what,what with {id="daddy",wordsMatch=true,internalQuietMs=480},
                what with {id="song",wordsMatch=true}}
        });
        Files.Save(Check("matched.json"),new {frames=new Dictionary<string,int> {["0"]=0,["15"]=0},still=new[] {new {shot="wide",start=2,end=9}}});
        Files.Save(Check("eyes.json"),new {measurements=new {wide=new int[3]},watched=new {wide="M"},covered=new[] {"vent"},
            unwatched=new {home=new[] {"M","G"}}});
        Files.Save(Check("performance.json"),new {lines=new {what=new {samples=9}},hidden=new {street="Too far."},covered=new[] {"daddy"}});
        Files.Save(Check("sightlines.json"),new {samples=new[] {new {actor="G",at="M",frame=12,angle=5.23,limit=8}}});
        Files.Save(Check("subtitles.json"),new {cues=new int[16]});
        Files.Save(Check("poses/validation.json"),new {poses=8});
        Files.Write(Local("direction.json"),"{}");
        Files.Save(Check("clearance.json"),Sweep());
    }

    public JsonObject Sweep(params object[] cases) => Data.Object(new
    {
        direction=Files.Sha(Local("direction.json")),cases,frames=30,floor="function",
        figures=new {M=new {frames=30,on=new[] {new[] {0,29}}}},
        visible=new {cat=true,dog=true,M=true},skipped=new {cat="see test_cat",dog="test_dog covers it."},
        declared=new[] {new {first="G hand",second="mug",on=new[] {new[] {12,20}},allow=new[] {0d,.004}}}
    });

    public JsonObject Index(JsonArray? warnings=null)
    {
        var index=Data.Object(new
        {
            sha256=Sha,verified="2026-12-24T09:00:00Z",passed=new[] {"engine-check","test_cat",Attempts.Gates},
            warnings=warnings ?? []
        });
        Files.Save(Check("evidence-index.json"),index);
        return index;
    }

    public void Prior(int n,bool valid=true)
    {
        string path=Ctx.PathTo("masters",$"part{n}.mp4");
        Files.Write(path,"candidate");
        var (checks,render)=RatchetTests.Sample();
        string sha=Files.Sha(path);
        checks["file"]=Path.GetRelativePath(Ctx.Root,path);
        Files.Save(Ctx.PathTo("masters",$"part{n}.checks.json"),new
        {
            episode=n,checks,render,
            verified=new {status="ok",master_sha256=sha},
            approval=new {episode=n,approved_sha256=valid ? sha : "wrong",candidate_sha256=sha}
        });
    }
}
