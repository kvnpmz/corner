using Reqnroll;
using System.Text.Json.Nodes;

namespace Gia.Tests;

[Binding]
[Scope(Feature = "Inspect a film and make the limits of review visible")]
public sealed class PreviewSteps : IDisposable
{
    private readonly string folder = Directory.CreateTempSubdirectory("preview-").FullName;
    private readonly Dictionary<string,(int Start,int End)> shots = [];
    private int[] chosen = [];
    private string fast = "", drift = "";
    private JsonArray steady = [], shaky = [];
    private JsonObject comparison = new();

    public void Dispose() => Directory.Delete(folder,true);

    [Given("a named shot spans frames 10 through 19")]
    public void Named() => shots.Add("table",(10,20));

    [When("the filmmaker requests {string} and the shot by name")]
    public void Select(string spec) => chosen = Selections.Choose(spec+",table",30,shots);

    [Then("the combined sorted unique frame selection is 0, 10, 12, 14, 15, 19")]
    public void Selection() => Assert.Equal([0,10,12,14,15,19],chosen);

    [Then("a normal sheet fits the picture cells within 720 by 1280 before adding gutters")]
    public void Layout()
    {
        var (cols,w,h) = Selections.Layout(chosen.Length,720,1280);
        Assert.True(cols*w <= 720 && ((chosen.Length-1)/cols+1)*h <= 1280);
        var sheet = Sheets.Page(chosen.Select(_ => new byte[w*h*3]),chosen.Select(f => f.ToString()).ToArray(),720,1280);
        Assert.Equal((cols*w+2*(cols-1),2*h+2),(sheet.Width,sheet.Height));
    }

    [Then("a native single frame has no added labels")]
    public void Native()
    {
        var path = PreviewTests.Pattern(folder);
        var (w,h) = Previews.Dimensions(path);
        var picture = Previews.Pictures(path,[18],w,h).Single();
        var native = Sheets.Plain(picture,w,h);
        Assert.Equal((90,160),(native.Width,native.Height));
        Assert.Equal(picture,Array.ConvertAll(Art.Decode(native.Png).Data,x => (byte)Math.Round(x*255)));
    }

    [Given("two versions of a shot with different motion")]
    public void Versions()
    {
        fast = Generate("shake",f => f%2*4);
        drift = Generate("drift",f => f);
    }

    private string Generate(string name, Func<int,int> offset)
    {
        string path = Path.Combine(folder,name+".mp4");
        var pattern = new byte[240*270];
        new Random(42).NextBytes(pattern);
        var frames = new byte[pattern.Length];
        ProcessTool.Run("ffmpeg",["-v","error","-f","rawvideo","-s","270x240","-pix_fmt","gray","-r","30",
            "-i","pipe:0","-threads","1","-c:v","libx264","-qp","0",path],send:writer =>
        {
            for (int f = 0; f < 30; f++)
            {
                int shift = offset(f);
                for (int i = 0; i < frames.Length; i++) frames[i] = pattern[(i/270)*270+(i%270+270-shift)%270];
                writer.Write(frames);
            }
        }).Require("ffmpeg");
        return path;
    }

    [When("the filmmaker compares the pictures and inspects reversals")]
    public void Inspect()
    {
        var table = Previews.Shots(Data.Object(new { frames=30,shots = new[] { new { id="carpet",start=0,end=30 } } }));
        comparison = Previews.Changes(fast,Files.Sha(fast),drift,Files.Sha(drift),table,30,Path.Combine(folder,"cache"));
        Assert.Equal(29,comparison.I("changed_frames"));
        Assert.Equal(["carpet"],comparison.A("changed_shots").Strings());
        Assert.False(comparison.B("audio_changed"));
        var spans = new[] { Data.Object(new { id="first",start=0,end=107 }),Data.Object(new { id="later",start=107,end=165 }) };
        steady = PreviewMotion.Scan(drift,spans,90,120);
        shaky = PreviewMotion.Scan(fast,spans,90,120);
    }

    [Then("rapid reversals can be distinguished from smooth drift")]
    public void Reversal()
    {
        Assert.All(steady,x => Assert.False(x.Obj().B("inspect")));
        Assert.All(shaky,x => Assert.True(x.Obj().B("inspect")));
        Assert.Contains("inspect",PreviewMotion.Describe(shaky[0].Obj()));
    }

    [Then("frame references stay in film coordinates across cuts")]
    public void Reset()
    {
        Assert.Equal([(90,107),(107,120)],shaky.Select(r => (r.Obj().I("start"),r.Obj().I("end"))));
        Assert.Equal([15,11],shaky.Select(r => r.Obj().I("peak_reversals")));
        Assert.Equal([105,118],shaky.Select(r => r.Obj().I("peak_frame")));
    }

    [Then("the filmmaker can inspect a crop of the changed area")]
    public void Crop()
    {
        var region = Selections.Region("20,18,48,48",270,240);
        int f = comparison.A("ranges")[0].Arr()[0].Int();
        var a = Previews.Pictures(fast,[f],48,48,crop:region).Single();
        var b = Previews.Pictures(drift,[f],48,48,crop:region).Single();
        Assert.NotEqual(a,b);
        var page = Sheets.Page([Sheets.Resize(a,48,48,96,96),Sheets.Resize(b,48,48,96,96)],["old","new"],48,48);
        Assert.Equal((194,96),(page.Width,page.Height));
    }
}
