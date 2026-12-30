using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class SheetTests
{
    [Fact]
    public void FramesRangesAndNamesShareOneEdit()
    {
        var shots = new Dictionary<string,(int,int)> { ["hook"] = (0,11), ["table"] = (11,30) };
        int[] Frames(string spec) => Selections.Choose(spec,30,shots);
        Assert.Equal([4],Frames("4"));
        Assert.Equal([2,9],Frames("9,2,2"));
        Assert.Equal([3,9,15,21],Frames("3:22:6"));
        Assert.Equal([11,20,29],Frames("table"));
        Assert.Equal([0,5,7,10,28,29],Frames("hook, 28:30,7"));
        foreach (string bad in new[] { "30","-1","3:0","0:31","0:5:0","1:2:3:4","nobody","","1,,2" })
            Assert.Equal(2,Assert.Throws<Failure>(() => Frames(bad)).Code);
    }

    [Fact]
    public void EachCellFitsAndUsesTheBox()
    {
        foreach (bool wide in new[] { false,true })
            foreach (var (w,h) in new[] { (720,1280),(360,640),(240,240),(400,90) })
                for (int n = 1; n <= Selections.Most; n++)
                {
                    var (width,height) = wide ? Selections.Wide : Selections.Box;
                    var (cols,x,y) = Selections.Layout(n,w,h,wide);
                    int rows = (n-1)/cols+1;
                    Assert.True(cols*x <= width && rows*y <= height);
                    Assert.InRange(Math.Abs((double)x/y-(double)w/h),0,.05);
                    Assert.True(x == 2*w || (w,h) == Selections.Box && x == 720 || cols*x > .8*width || rows*y > .8*height);
                    for (int group = 1; group <= Math.Min(4,n); group++)
                        Assert.Equal(0,Selections.Layout(n,w,h,wide,group).Columns%group);
                }
        Assert.Equal([1,2,2,3,3,4,4],new[] { 1,2,4,5,9,10,16 }.Select(n => Selections.Layout(n,720,1280).Columns));
    }

    [Fact]
    public void FivePicturesOccupyTheirOwnCellsWithExactLabels()
    {
        int[] values = [10,60,110,160,210];
        var cells = Selections.Layout(values.Length,720,1280);
        Assert.Equal((3,240,426),cells);
        byte[] Solid(int value)
        {
            byte[] rgb = new byte[cells.Width*cells.Height*3];
            for (int i = 0; i < rgb.Length; i += 3) { rgb[i] = (byte)value; rgb[i+2] = 200; }
            return rgb;
        }
        var page = Sheets.Page(values.Select(Solid),["10 a","v1 60","110","160","210 lens 3"],720,1280);
        var picture = Art.Decode(page.Png);
        Assert.Equal((724,854),(page.Width,page.Height));
        Assert.Equal((page.Width,page.Height),(picture.Width,picture.Height));
        var pixels = Array.ConvertAll(picture.Data,v => (byte)Math.Round(v*255));
        for (int i = 0; i < values.Length; i++)
            Assert.Equal(values[i],pixels[((300+428*(i/3))*724+120+242*(i%3))*3]);
        Assert.Equal("7a3c5a4e4aed080ec7a370328148e8bf9a56ece08d1a4565e39b19bc32b2009a",Directed.Digest(pixels));
    }

    [Fact]
    public void CropRejectsEmptyAndMisplacedRectangles()
    {
        Assert.Equal((10,20,30,40),Selections.Region("10,20,30,40",720,1280));
        foreach (string bad in new[] { "1,2,3","a,b,c,d","700,0,30,30","-1,0,5,5","0,0,0,9" })
            Assert.Equal(2,Assert.Throws<Failure>(() => Selections.Region(bad,720,1280)).Code);
        var pixels = Enumerable.Range(0,36).Select(i => (byte)i).ToArray();
        Assert.Equal([15,16,17,18,19,20,27,28,29,30,31,32],Sheets.Crop(pixels,4,3,(1,1,2,2)).Select(x => (int)x));
        Assert.Throws<Failure>(() => Sheets.Crop(pixels,4,3,(3,0,2,2)));
    }

    [Fact]
    public void CaptionsContinueOverNeighboringCuts()
    {
        var board = JsonNode.Parse("""
            {"frames":40,"shots":[{"id":"a","start":0,"end":9},{"id":"shot","start":9,"end":27},{"id":"b","start":27,"end":40}]}
            """).Obj();
        var captions = Data.Array(new[] { new { start=0,end=14,text="What?" },new { start=19,end=35,text="Wait." } });
        var track = new SubtitleTrack(captions,board.A("shots"));
        var setup = new SceneSetup(Data.Object(new { actors = new { G = new { } } }),new());
        var plan = new ScenePlan(setup,[],board,new(),new(),Perform.Columns);
        Assert.Equal([8,9,11,13,19,23,26,27],Selections.CaptionFrames(plan,"shot",track));
        Assert.Throws<Failure>(() => Selections.CaptionFrames(plan,"0:10",track));
    }

    [Fact]
    public void MoveTheCaptionOnItsStartingShotToClearTheCloseUp()
    {
        var captions = Data.Array(new[]
        {
            new { start=220,end=279,text="Who is it?" },
            new { start=279,end=306,text="No idea." }
        });
        SubtitleTrack Place(int table, int close) => new(captions,
        [
            Data.Object(new { id="table",start=216,end=274,subtitles=table }),
            Data.Object(new { id="close",start=274,end=310,subtitles=close })
        ]);
        var first = Place(330,1000);
        var same = Place(330,240);
        var moved = Place(240,1000);
        var brow = new SubtitleBox(312,310,408,323);
        var background = new byte[360*640*3];
        var phrase = moved.Burn(background,360,273);
        Assert.False(background.AsSpan().SequenceEqual(phrase));
        foreach (int f in Enumerable.Range(274,5))
        {
            Assert.True(first.Covers(f,brow));
            Assert.True(same.Covers(f,brow));
            Assert.False(moved.Covers(f,brow));
            var cue = Assert.Single(moved.At(f));
            Assert.Equal("table",cue.Shot);
            Assert.Equal(240,cue.Box.Bottom);
            Assert.True(phrase.AsSpan().SequenceEqual(moved.Burn(background,360,f)));
        }
        Assert.Equal(1000,Assert.Single(moved.At(279)).Box.Bottom);
        Assert.Equal(240,Assert.Single(same.At(279)).Box.Bottom);
        Assert.Equal("close",Assert.Single(moved.At(279)).Shot);
    }

    [Fact]
    public void OneSavedImageCannotReplaceAnother()
    {
        string folder = Directory.CreateTempSubdirectory("sheet-").FullName;
        try
        {
            string path = Path.Combine(folder,"still.png");
            Assert.False(Previews.SaveReview(path,[1,2]));
            Assert.True(Previews.SaveReview(path,[1,2]));
            Assert.Equal(3,Assert.Throws<Failure>(() => Previews.SaveReview(path,[9,8])).Code);
            Assert.True(File.ReadAllBytes(path).AsSpan().SequenceEqual(new byte[] { 1,2 }));
            string link = Path.Combine(folder,"copy.png");
            File.CreateSymbolicLink(link,path);
            Assert.Throws<Failure>(() => Previews.SaveReview(link,[1,2]));
        }
        finally { Directory.Delete(folder,true); }
    }
}
