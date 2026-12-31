using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

public sealed class AuditionFilm : IDisposable, IVoice, IListener
{
    public string Folder { get; } = Directory.CreateTempSubdirectory("readings-").FullName;
    public Context Context { get; }
    public string Version => "pocket-tts 3.3.0";
    public string Backend => "fixture";
    public int Calls { get; private set; }
    public int Recorded { get; private set; }
    public string Script = "**M / greeting** Hello there.";
    public JsonObject Voices = Data.Object(new
    {
        lines = new
        {
            greeting = new
            {
                direction="quiet", reads=new[] { "Hello ... there.", "Hello there." },
                pick=0, why="The quieter one."
            }
        }
    });

    public AuditionFilm()
    {
        Context = new Context(Program.Home, ["--project",Folder,"build","33","voices"]);
        Context.Select("33");
        Files.Write(Path.Combine(Context.Film,"scene.lua"),"""
        return {version=1, actors={M={}}, shots={{id="start",at=0,camera="camera",visible={"M"}}},
          cameras={camera={0,1,3,0,1,0,40}}, actions=array{}, ["end"]=1500}
        """);
        Write();
    }

    public void Write()
    {
        Files.Write(Path.Combine(Context.Film,"script.md"),Script);
        Files.Write(Path.Combine(Context.Film,"voices.lua"),FilmLua.Encode(Voices,true));
    }

    public string[] List(Context ctx) => ["marv","javert","jean"];

    public static float[] Pause(double frequency = 190)
    {
        var x = new float[28 * 1600];
        for (int i = 0; i < x.Length; i++)
            if (i < 6 * 1600 || i >= 20 * 1600) x[i] = (float)(.12 * Math.Sin(frequency * i * Math.Tau / 48000));
        return x;
    }

    public void Record(Context ctx, string voice, string delivery, string path, uint seed)
    {
        Assert.StartsWith(Folder + "/library/vo/cache/",path);
        Assert.Equal("marv",voice);
        Wave.WriteMono(path,Pause(180 + ++Recorded * 10));
    }

    public Transcript Hear(float[] mono48000)
    {
        Calls++;
        Assert.All(mono48000[..4800], x => Assert.Equal(0,x));
        return new("Hello there.",[new("Hello",.1,.31),new("there",.78,.98)]);
    }

    public FilmLua Lua() => new(Context.Film,Context.House);
    public Voicebank.Session Audition()
    {
        using var lua = Lua();
        return Voicebank.Audition(Context,lua,this,this);
    }

    public JsonArray Lock(bool approve = true)
    {
        using var lua = Lua();
        return Voicebank.Conform(Context,lua,approve);
    }

    public void Dispose()
    {
        if (Directory.Exists(Folder)) Directory.Delete(Folder,true);
    }
}

[Binding]
[Scope(Feature = "Lock dialogue and turn a scene into a timed performance")]
public sealed class VoiceSteps : IDisposable
{
    readonly AuditionFilm film = new();
    readonly Dictionary<int,(double Duration, int Crossings)> marv = [];
    Dictionary<string, Voicebank.Reading> lines = null!;
    JsonObject config = null!;
    JsonObject scene = null!;
    JsonObject shortened = null!;
    string original = "";
    string committed = "";
    string chosen = "";

    public void Dispose() => film.Dispose();

    [Given("Marv and Gus speak and a guest has a listed alternate voice")]
    public void Cast()
    {
        scene = Data.Object(new { actors = new { M = new { }, G = new { }, C = new { } } });
        config = Data.Object(new { voices = new { C = "Harper" }, lines = new
        {
            first=new {direction="Greeting"}, next=new {direction="Reply"},
            last=new {direction="Departing",reads=new object[] { new { }, new { voice="Zoey" } }}
        } });
    }

    [When("their readings are resolved")]
    public void Resolve()
    {
        lines = Voicebank.Lines(film.Context,scene,config,"**M / first** Hello!\n**G / next** Hello!\n**C / last** Goodbye!",["Harper","Zoey"]);
    }

    [Then("Marv uses marv and Gus uses javert")]
    public void Voices()
    {
        Assert.All(lines["first"].Variants,v => Assert.Equal("marv",v.S("voice")));
        Assert.All(lines["next"].Variants,v => Assert.Equal("javert",v.S("voice")));
        foreach (var v in new[] { "marv","jean","javert" }) Assert.Equal("pocket",Voicebank.Speaker(v));
    }

    void Finish()
    {
        string root = film.Folder;
        string tools = Path.Combine(root,"tools/pocket-tts");
        string engine = Path.Combine(root,"archive/python-corner/corner/engine");
        Directory.CreateDirectory(tools);
        Directory.CreateDirectory(engine);
        string source = Path.GetDirectoryName(film.Context.Settings.Text("paths.pocket_tts"))!;
        foreach (var name in new[] { "marv.py","marv_tone.py" }) File.Copy(Path.Combine(source,name),Path.Combine(tools,name));
        File.Copy(Path.Combine(film.Context.Settings.Text("paths.corner"),"engine","sound.py"),Path.Combine(engine,"sound.py"));
        string raw = Path.Combine(root,"raw.wav"), output = Path.Combine(root,"result.wav");
        var x = new float[72000];
        for (int i = 12000; i < 60000; i++) x[i] = (float)Math.Round(8000 * Math.Sin(i % 240 * Math.Tau / 240)) / 32768;
        File.WriteAllBytes(raw, Voicebank.Pcm16(x,24000));
        foreach (int count in new[] { 4,11,12 })
        {
            string text = "don't thirty-five " + string.Join(" ",Enumerable.Repeat("word",count-2));
            ProcessTool.Run("/workspace/venv/bin/python3",["-IB",Path.Combine(tools,"marv.py"),raw,output,text],root,120).Require("Marv finish");
            var y = Wave.Decode(output,1,24000);
            int crossings = Enumerable.Range(18000,23999).Count(i => y[i] <= 0 && y[i+1] > 0);
            marv[count] = (y.Length / 24000d, crossings);
        }
    }

    [Then(@"^the launcher speeds up Marv's slower reads by at most 7% before caching$")]
    public void Tighten()
    {
        Finish();
        Assert.InRange(Math.Abs(marv[4].Duration - (.60 + 2.06/1.07)),0,.002);
        Assert.InRange(Math.Abs(marv[11].Duration - 2.60),0,.002);
    }

    [Then(@"^Marv's quick reads keep their original timing$")]
    public void Original() => Assert.InRange(Math.Abs(marv[12].Duration-2.66),0,.002);

    [Then("both quick and slow Marv reads get the deadpan pitch and tone before caching")]
    public void Tone() => Assert.All(marv.Values,p => Assert.InRange(p.Crossings,91,93));

    [Then("the mix skips the speech treatment already applied to these takes")]
    public void Treated()
    {
        var raw = AuditionFilm.Pause();
        foreach (var name in new[] { Voicebank.TakePath("marv","Hello.","hello-0"), "pocket-marv-deadpan-tone-v1-prev.wav" })
        {
            Assert.True(Sound.Finished(name));
            var clip = SoundClip.From(raw,finished:Sound.Finished(name));
            Assert.Equal(clip.Samples,Sound.Speech(clip).Samples);
        }
        foreach (var name in new[] { "pocket-marv-eb2f051dacbebd3a01de1e01.wav",Voicebank.TakePath("jean","Hello.","hello-0") })
        {
            Assert.False(Sound.Finished(name));
            var clip = SoundClip.From(raw,finished:Sound.Finished(name));
            Assert.False(clip.Samples.SequenceEqual(Sound.Speech(clip).Samples));
        }
    }

    [Then(@"^the cache keeps Marv's earlier takes separate and reuses unchanged Gus takes$")]
    public void Keys()
    {
        Assert.Equal("library/vo/cache/pocket-marv-atlanta-clear-v1-73d1e5ae33a2fabb1b8c75f4.wav", Voicebank.TakePath("marv","Hello.","hello-0"));
        Assert.Equal("library/vo/cache/pocket-javert-2ba669487584efaa344c8c00.wav",Voicebank.TakePath("javert","Hello.","hello-0"));
        Assert.StartsWith("library/vo/cache/pocket-jean-",Voicebank.TakePath("jean","Hello.","hello-0"));
    }

    [Then("the guest can audition a different supported guest voice")]
    public void Alternate()
    {
        Assert.Equal(new[] { "Harper","Zoey" },lines["last"].Variants.Select(v => v.S("voice")));
        Assert.All(lines["last"].Variants,v => Assert.Equal("phonon",Voicebank.Speaker(v.S("voice"))));
    }

    [Given("the filmmaker locked a measured reading with a reason")]
    public void Lock()
    {
        var first = film.Audition();
        Assert.Equal((2,0,2),(first.Measured,first.Reused,first.Asked));
        var second = film.Audition();
        Assert.Equal((0,2,0),(second.Measured,second.Reused,second.Asked));
        var answer = film.Lock();
        Assert.Equal(2,film.Calls);
        Assert.Equal(2,film.Recorded);
        Assert.Equal("Hello there.",answer[0].Obj().S("text"));
        Assert.Equal("Hello ... there.",answer[0].Obj().S("delivery"));
        Assert.Equal(2,answer[0].Obj().A("words").Count);
        Assert.True(JsonNode.DeepEquals(answer,film.Lock(false)));
        chosen = Voicebank.Recording(film.Context,answer[0].Obj());
        Assert.StartsWith(film.Folder+"/", chosen);
        committed = Files.Sha(Path.Combine(film.Context.Out,"approved.json"));
    }

    [When("the chosen recording is replaced under the same name")]
    public void Replaced() => Wave.WriteMono(chosen,AuditionFilm.Pause(220));

    [Then("the old selection no longer suffices for preparation")]
    public void Stale()
    {
        Assert.Contains("take changed",Assert.Throws<Failure>(() => Directed.Compile(film.Context)).Message);
        Assert.Equal(committed,Files.Sha(Path.Combine(film.Context.Out,"approved.json")));
    }

    [Then("no movie release is approved by locking takes")]
    public void Separate()
    {
        Assert.False(File.Exists(Path.Combine(film.Context.Out,"release.json")));
        Assert.False(Directory.Exists(Path.Combine(film.Folder,"masters")));
        var row = Files.Load(Path.Combine(film.Context.Out,"approved.json")).Obj();
        Assert.Equal(new[] { "greeting" },row.Keys());
        Assert.Equal(3,row.A("greeting").Count);
    }

    [Given("an audition with silence between take frames 8 and 17")]
    public void Pause()
    {
        var first = film.Audition();
        original = Voicebank.Recording(film.Context,first.Bank.A("greeting")[0].Obj().O("event"));
        committed = Files.Sha(original);
    }

    [When(@"^a read requests shorten \[8,17\]$")]
    public void Shorten()
    {
        var reads = film.Voices.O("lines").O("greeting").A("reads");
        reads[0] = Data.Object(new { delivery=reads[0].Str(), shorten=new[] { 8,17 } });
        film.Write();
        shortened = film.Audition().Bank.A("greeting")[0].Obj().O("event");
    }

    [Then("the variant is nine picture frames shorter and the original recording is unchanged")]
    public void Shorter()
    {
        Assert.Equal(9*Sound.Spf,Sound.Wav(original).Length-shortened.I("samples"));
        Assert.Equal(committed,Files.Sha(original));
        Assert.NotEqual(original, Voicebank.Recording(film.Context,shortened));
        Assert.EndsWith("-shorten-8-17-"+committed[..16],shortened.S("take"));
    }

    [Then("a cut through speech or a simultaneous custom repair is refused")]
    public void BadShorten()
    {
        var spec = film.Voices.O("lines").O("greeting").A("reads")[0].Obj();
        spec["shorten"] = new JsonArray(3,17);
        film.Write();
        Assert.Contains("quiet",Assert.Throws<Failure>(() => film.Audition()).Message);
        spec["repair"] = "cut";
        film.Write();
        Assert.Contains("separately", Assert.Throws<Failure>(() => film.Audition()).Message);
        Assert.Equal(committed,Files.Sha(original));
    }
}
