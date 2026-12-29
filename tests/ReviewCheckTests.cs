using System.Text.Json.Nodes;
using SkiaSharp;

namespace Gia.Tests;

public sealed class ReviewCheckTests : IDisposable
{
    readonly DirectoryInfo root = Directory.CreateTempSubdirectory();
    readonly Context ctx;
    readonly string movie;
    string FileAt(string name) => Files.Inside(ctx.Out,name);
    JsonObject Load(string name) => Files.Load(FileAt(name+".json")).Obj();
    void Save(string name,object data) => Files.Save(FileAt(name+".json"),data);

    public ReviewCheckTests()
    {
        ctx = new(Program.Home,["--project",root.FullName]) { Episode = 26 };
        movie = FileAt("candidate.mp4");
        Files.Write(movie,"not a movie");
    }

    void Scene(int count)
    {
        string relative = "library/vo/cache/q.wav";
        Files.Write(ctx.PathTo(relative),"take");
        string hash = Files.Sha(ctx.PathTo(relative));
        int join = count/2;
        var shots = new[]
        {
            new { id="inshot",start=0,end=join,lines=new[] { "greet" },speakers=new[] { "A" },visible=new[] { "A" } },
            new { id="answer",start=join,end=count,lines=new[] { "greet" },speakers=new[] { "A" },visible=Array.Empty<string>() }
        };
        var line = new
        {
            id="greet",speaker="A",voice="test",text="Welcome",take="q",path=relative,sha256=hash,
            start=join-3,end=join+2,startSample=(join-3)*1600,endSample=(join+2)*1600,samples=8000
        };
        var frames = Enumerable.Range(0,count).ToArray();
        double Jaw(int i) => i == join-1 ? .7 : 0;
        Save("performance",new[] { line });
        Save("approved",new { greet = new[] { line.take,relative,hash } });
        Save("shots",new { frames = count,shots });
        Save("cameras",new { frames = frames.Select(f => new object[] { f < join ? "inshot" : "answer",0,0,1,0,0,0,50 }) });
        Save("animation",new { columns=new[] { "jaw","smile" },actors=new { A=frames.Select(f => new[] { Jaw(f),f/(double)count }) } });
        Save("articulation",new { A=frames.Select(f => new[] { Jaw(f) }) });
        Files.Write(FileAt("candidate.srt"),"");
    }

    [Fact]
    public void NativeSelectionsAndReviewPagesUseActualDecodedPictures()
    {
        const int count = 32;
        Scene(count);
        string mix = FileAt("mix.wav");
        Wave.WriteFloat(mix,new float[count*1600*2]);
        Presets.Encode(ctx,frame =>
        {
            var rgb = new byte[90*160*3];
            for (int i=0; i<rgb.Length; i+=3)
            {
                rgb[i]=(byte)(frame*7);
                rgb[i+1]=(byte)(i/270);
                rgb[i+2]=12;
            }
            return rgb;
        },movie,90,0,count,mix,"candidate");
        var pages = Review.Pages(ctx,movie);
        Assert.Equal(8,pages.Count);
        Assert.Equal([8,24],pages.A("contact_sheet.jpg").Select(Data.Int));
        Assert.Equal([0,31,15,16],pages.A("joins.jpg").Select(Data.Int));
        Assert.Equal([0,6,12,18,24,30,31],pages.A("motion.jpg").Select(Data.Int));
        Assert.Equal([13,15,17,24,31],pages.A("speech.jpg").Select(Data.Int));
        Assert.Equal([0,15],pages.A("acting.jpg").Select(Data.Int));
        Assert.True(JsonNode.DeepEquals(pages,Load("checks/pages")));
        Assert.Equal(count+1,File.ReadLines(FileAt("checks/master.csv")).Count());
        using var sheet = SKBitmap.Decode(FileAt("checks/contact_sheet.jpg"));
        Assert.Equal((375,381),(sheet.Width,sheet.Height));
        Assert.True(sheet.GetPixel(280,64).Red > sheet.GetPixel(70,64).Red+70);
        var images = Review.Native(ctx,movie,[31,3,31]);
        Assert.Equal(["full_0003.png","full_0031.png"],images.Select(Path.GetFileName));
        using var native = SKBitmap.Decode(images[0]);
        Assert.Equal((90,160),(native.Width,native.Height));
        Assert.True(native.GetPixel(45,135).Green > native.GetPixel(45,20).Green+80);
        Assert.Throws<Failure>(() => Review.Native(ctx,movie,[count]));
        Assert.Throws<Failure>(() => Review.Native(ctx,movie,[-1]));
        Assert.Throws<Failure>(() => Review.Native(ctx,movie,[1],ctx.Film));
    }

    [Fact]
    public void AFailedOrCancelledReaderCannotLeaveAnEarlierPassInPlace()
    {
        Scene(1500);
        Save("checks/checks",new { status="pass" });
        Assert.ThrowsAny<OperationCanceledException>(() => MovieCheck.Verify(ctx,movie,cancel:new CancellationToken(true)));
        Assert.Equal("incomplete",Load("checks/checks").S("status"));
        var error = Assert.Throws<Failure>(() => MovieCheck.Verify(ctx,movie));
        Assert.Contains("ffprobe",error.Message);
        Assert.Equal("incomplete",Load("checks/checks").S("status"));
        string text = File.ReadAllText(FileAt("checks/speech.csv"));
        Assert.Contains("greet,A,test,747,752,1195200,1203200,,0.7,inshot/on answer/off\r\n",text);
        Assert.Throws<Failure>(() => MovieCheck.Verify(ctx,"https://invalid.example/video.mp4"));
    }

    [Fact]
    public void CheckEditAndApprovedSpeechBeforeDecoding()
    {
        Scene(1500);
        void Wrong(string message,string file,Action<JsonNode> change)
        {
            string path = FileAt(file+".json");
            string before = File.ReadAllText(path);
            var data = Files.Load(path);
            change(data);
            Files.Save(path,data);
            var error = Assert.Throws<Failure>(() => MovieCheck.Verify(ctx,movie));
            Assert.Contains(message,error.Message);
            Assert.Equal("incomplete",Load("checks/checks").S("status"));
            Files.Write(path,before);
        }
        Wrong("Wrong edit clock","shots",data => data["fps"] = 24);
        Wrong("Takes disagree","approved",data => data["greet"]![0] = "other");
        Wrong("Invalid lens or aim","cameras",data => data["frames"]![1]![7] = 0);
        Wrong("Camera ID mismatch","cameras",data => data["frames"]![5]![0] = "answer");
        Wrong("jaw drift","animation",data => data["actors"]!["A"]![749]![0] = .5);
        Wrong("Shot range discontinuity","shots",data => data["shots"]![1]!["start"] = 751);
        Wrong("Stale shot duration","shots",data => data["shots"]![0]!["duration"] = 9);
        Wrong("lines disagree","shots",data => data["shots"]![1]!["lines"] = new JsonArray());
        Wrong("Offscreen list","shots",data => data["shots"]![1]!["offscreen"] = new JsonArray());
        Wrong("Clock at greet","performance",data => data[0]!["endSample"] = 1203201);
        Wrong("Unmapped performance","performance",data => data[0]!["text"] = "  ");
        Files.Write(ctx.PathTo("library/vo/cache/q.wav"),"stale");
        Assert.Contains("Stale take",Assert.Throws<Failure>(() => MovieCheck.Verify(ctx,movie)).Message);
    }

    [Theory]
    [InlineData(1499)]
    [InlineData(1500)]
    [InlineData(1800)]
    [InlineData(1801)]
    public void TheCompleteEditMustLastFiftyToSixtySeconds(int count)
    {
        Scene(count);
        if (count is 1500 or 1800)
        {
            Assert.Contains("ffprobe",Assert.Throws<Failure>(() => MovieCheck.Verify(ctx,movie)).Message);
            Assert.True(File.Exists(FileAt("checks/speech.csv")));
        }
        else
        {
            string detail = Assert.Throws<EditBoundsError>(() => MovieCheck.Verify(ctx,movie)).Message;
            Assert.Contains(count.ToString(),detail);
            Assert.Contains("1500..1800",detail);
            Assert.False(File.Exists(FileAt("checks/speech.csv")));
        }
    }

    public void Dispose() => root.Delete(true);
}
