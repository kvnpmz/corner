using Reqnroll;
using System.Text.Json.Nodes;

namespace Gia.Tests;

[Binding]
[Scope(Feature = "Produce and inspect a cut without losing previous work")]
public sealed class RenderSteps : IDisposable
{
    const int Count = 30;
    readonly string folder = Directory.CreateTempSubdirectory("render-").FullName;
    readonly JsonObject source = Data.Object(new { direction = "cut", mix = "mix" });
    readonly JsonObject engine = Data.Object(new { renderer = "studio" });
    readonly Context context;
    readonly Cut cut;
    readonly string srt,mix;
    string movie = "",newMovie = "",earlier = "";
    bool resume;

    public RenderSteps()
    {
        Files.Write(Path.Combine(folder,"gia.toml"),"[encoding]\ndelivery = \"fast\"\n");
        context = new Context(Program.Home,["--project",folder]) { Episode = 34 };
        cut = Cut.At(context,"candidate");
        Directory.CreateDirectory(cut.Destination);
        srt = Files.Inside(context.Out,"candidate.srt");
        mix = Files.Inside(context.Out,"master.wav");
    }

    static byte[] Frame(int f)
    {
        var data = new byte[90*160*3];
        for (int i = 0; i < data.Length; i++) data[i] = (byte)(i/270+f);
        return data;
    }

    [Given("a finished candidate whose review was interrupted")]
    public void Ready()
    {
        Files.Write(srt,"captions");
        Wave.WriteFloat(mix,new float[Count*3200]);
        Presets.Encode(context,Frame,cut.MoviePath,90,0,Count,mix,"candidate");
        movie = Files.Sha(cut.MoviePath);
        source["mix"] = Files.Sha(mix);
        Files.Save(cut.FileAt("render.json"),new
        {
            pipeline = new { renderer = Movie.Identity, meshWorkers = 3, readbacks = 3, encoderThread = true, encodedFrames = Count },
            mode = cut.Mode, frames = Count, direction = "cut", audio = source.S("mix"), engine,
            movie, preset = "fast", pictureKey = "picture", subtitles = Files.Sha(srt)
        });
        Files.Save(cut.FileAt("candidate-engine.json"),engine);
    }

    [When("the filmmaker retries with identical inputs and intact movie and render records")]
    public void Resume() => resume = RenderCut.Current(cut,source,engine,Count);

    [Then("review can continue on that encode")]
    public void CanReview()
    {
        Assert.True(resume);
        Assert.False(RenderCut.Current(cut,source,engine,Count+1));
        Assert.False(RenderCut.Current(cut,source.Merge(Data.Object(new { mix = "changed" })),engine,Count));
        Assert.False(RenderCut.Current(cut,source,Data.Object(new { renderer = "changed" }),Count));
        var report = Files.Load(cut.FileAt("render.json")).Obj();
        report.O("pipeline")["meshWorkers"] = 1;
        Files.Save(cut.FileAt("render.json"),report);
        Assert.False(RenderCut.Current(cut,source,engine,Count));
        report.O("pipeline")["meshWorkers"] = 3;
        Files.Save(cut.FileAt("render.json"),report);
        Assert.True(RenderCut.Current(cut,source,engine,Count));
        earlier = RenderCut.Preserve(context,cut.MoviePath);
        Assert.Equal(earlier,RenderCut.Preserve(context,cut.MoviePath));
    }

    [Then("a changed movie is ineligible for reuse")]
    public void Changed()
    {
        File.AppendAllText(cut.MoviePath,"changed");
        Assert.False(RenderCut.Current(cut,source,engine,Count));
        Assert.Equal(movie,Files.Sha(earlier));
    }

    [Then("preserving an older version must not overwrite conflicting saved bytes")]
    public void Conflict()
    {
        var conflict = Files.Inside(context.Out,"versions",Files.Sha(cut.MoviePath)+".mp4");
        Files.Write(conflict,"different");
        Assert.Throws<Failure>(() => RenderCut.Preserve(context,cut.MoviePath));
        Assert.Equal("different",File.ReadAllText(conflict));
        Assert.Equal(movie,Files.Sha(earlier));
    }

    JsonObject? Reuse(string key = "picture") => RenderCut.ReusablePicture(cut,key,engine,Count);

    [Given("a passing movie whose picture inputs and burned captions are unchanged")]
    public void Reviewed()
    {
        Ready();
        Assert.Null(Reuse());
        Files.Save(cut.FileAt("checks.json"),new { status = "pass", full_decode = "pass", sha256 = movie });
        Assert.Null(Reuse());
        var evidence = new[] { "checks.json","render.json" }.ToDictionary(cut.Evidence, name => Files.Sha(cut.FileAt(name)));
        Files.Save(cut.FileAt("evidence-index.json"),new { sha256 = movie, passed = new[] { "engine-check" }, evidence });
        Assert.Equal(movie,Reuse().Obj().S("movie"));
    }

    [When("the build receives a new master")]
    public void Replace()
    {
        var data = new float[Count*3200];
        for (int i = 3900; i < 6400; i++) data[i] = (float)(Math.Sin(i*.07)*.2);
        Wave.WriteFloat(mix,data);
        Assert.NotEqual(Files.Sha(mix),source.S("mix"));
        Assert.NotNull(Reuse());
        newMovie = context.PathTo("remix.mp4");
        Encode.Remix(context,cut.MoviePath,newMovie,Count,mix);
    }

    [Then("copying the checked video and encoding the new sound produces the bytes of a full encode")]
    public void Matches()
    {
        var full = context.PathTo("full.mp4");
        Presets.Encode(context,Frame,full,90,0,Count,mix,"candidate");
        Assert.NotEqual(movie,Files.Sha(newMovie));
        Assert.Equal(File.ReadAllBytes(full),File.ReadAllBytes(newMovie));
    }

    [Then("the video keeps the fast preset at CRF 15 with AQ strength 0.6")]
    public void DeliverySettings() => Assert.Equal("1:0.60",Presets.Delivery(newMovie)["aq"]);

    [Then("the new movie must pass review")]
    public void ReviewAgain()
    {
        var rendered = Files.Load(cut.FileAt("render.json")).Obj();
        var updated = rendered.DeepClone().AsObject();
        earlier = RenderCut.Preserve(context,cut.MoviePath);
        File.Copy(newMovie,cut.MoviePath,true);
        updated["movie"] = Files.Sha(newMovie);
        updated["audio"] = Files.Sha(mix);
        Files.Save(cut.FileAt("render.json"),updated);
        Assert.Null(Reuse());
        File.Copy(earlier,cut.MoviePath,true);
        Files.Save(cut.FileAt("render.json"),rendered);
        Assert.NotNull(Reuse());
    }

    [Then("a changed renderer, subtitle, movie or missing proof requires a fresh picture")]
    public void Reject()
    {
        Assert.Null(Reuse("new shot"));
        engine["renderer"] = "changed";
        Assert.Null(Reuse());
        engine["renderer"] = "studio";
        Files.Write(srt,"different words");
        Assert.Null(Reuse());
        Files.Write(srt,"captions");
        Assert.NotNull(Reuse());
        File.AppendAllText(cut.MoviePath,"changed");
        Assert.Null(Reuse());
        File.Copy(earlier,cut.MoviePath,true);
        Assert.NotNull(Reuse());
        File.Delete(cut.FileAt("checks.json"));
        Assert.Null(Reuse());
    }

    Context changed = null!;

    [When("the project switches from fast to tuned veryfast delivery")]
    public void SwitchPreset()
    {
        Assert.True(RenderCut.Current(cut,source,engine,Count));
        Files.Write(Path.Combine(folder,"gia.toml"),"[encoding]\ndelivery = \"veryfast\"\n");
        changed = new Context(Program.Home,["--project",folder]) { Episode = 34 };
    }

    [Then("the old candidate cannot be reused under the new preset")]
    public void RejectOldPreset()
    {
        Assert.False(RenderCut.Current(Cut.At(changed,"candidate"),source,engine,Count));
        Assert.Throws<Failure>(() => Presets.Delivery(cut.MoviePath,"veryfast"));
    }

    [Then("the replacement uses veryfast at CRF 15 with subme 3 and looks ahead 20 frames")]
    public void NewDelivery()
    {
        Presets.Encode(changed,Frame,cut.MoviePath,90,0,Count,mix,"candidate");
        var actual = Presets.Delivery(cut.MoviePath,"veryfast");
        Assert.Equal("15.0",actual["crf"]);
        Assert.Equal("3",actual["subme"]);
        Assert.Equal("20",actual["rc_lookahead"]);
        Assert.Throws<Failure>(() => Presets.Delivery(cut.MoviePath,"fast"));
    }

    [Then("the workprint still uses superfast")]
    public void SameWorkprint()
    {
        Assert.Equal("superfast",Presets.Preset(changed,"workprint"));
        Assert.Throws<Failure>(() => Presets.Check(changed,cut.MoviePath,"workprint"));
    }

    public void Dispose() => Directory.Delete(folder,true);
}
