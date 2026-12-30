using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class PreviewTests : IDisposable
{
    private readonly string folder = Directory.CreateTempSubdirectory("preview-").FullName;
    public void Dispose() => Directory.Delete(folder,true);

    internal static string Pattern(string folder)
    {
        var path = Path.Combine(folder,"test.mp4");
        ProcessTool.Run("ffmpeg",["-v","error","-f","lavfi","-i","testsrc2=s=90x160:r=30:d=1",
            "-threads","1",path]).Require("test pattern");
        return path;
    }

    [Fact]
    public void DecodeStrictLengthsAndResetAbsoluteMotionAtTheCut()
    {
        string path = Pattern(folder);
        Assert.Equal(30,Previews.Decode(path,90,30).Count());
        Assert.Throws<Failure>(() => Previews.Decode(path,90,31).Count());
        Assert.Throws<Failure>(() => Previews.Decode(path,90,29).Count());
        var (sheet,raw) = Previews.Sidecars(path,90,120,[
            Data.Object(new { id="a",start=0,end=107 }),Data.Object(new { id="b",start=107,end=160 })]);
        var report = JsonNode.Parse(raw).Obj();
        Assert.Equal(Files.Sha(path),report.S("sha256"));
        Assert.Equal([90,93,95,98,101,103,106,108,111,114,116,119],report.A("selected").Select(Data.Int));
        Assert.Equal([(90,107),(107,120)],report.A("motion").Select(s => (s.Obj().I("start"),s.Obj().I("end"))));
        Assert.Equal((726,964),(Art.Decode(sheet).Width,Art.Decode(sheet).Height));
        Assert.Equal([8.79,7.89],report.A("motion").Select(s => s.Obj().N("mean_p90_px")));
        Assert.Throws<Failure>(() => Previews.Pictures(path,[0,30],240,426));
        Assert.Throws<Failure>(() => Previews.Pictures(path,[0,5,3],240,426));
        Assert.Throws<Failure>(() => PreviewMotion.Scan(path,[],90,120,0));
    }

    private void Generate(string colour, string path, int from = 2)
    {
        ProcessTool.Run("ffmpeg",["-v","error","-f","lavfi","-i","color=blue:s=64x64:r=6:d=1",
            "-vf",$"drawbox=color={colour}:t=fill:enable='gte(n,{from})'","-threads","1","-c:v","libx264","-qp","0",
            "-y",path]).Require("generate");
    }

    [Fact]
    public void HashesFollowTheMovieAndRecomputeTheShotMap()
    {
        string older = Path.Combine(folder,"versions","old.mp4"), now = Path.Combine(folder,"now.mp4");
        Directory.CreateDirectory(Path.GetDirectoryName(older)!);
        Generate("blue",older);
        Generate("red",now);
        var table = Previews.Shots(Data.Object(new { frames=6, shots = new[]
        {
            new { id="start",start=0,end=2 },new { id="turn",start=2,end=6 }
        } }));
        string cache = Path.Combine(folder,"cache");
        JsonObject Compare() => Previews.Changes(now,Files.Sha(now),older,Files.Sha(older),table,6,cache);
        var first = Compare();
        Assert.True(JsonNode.DeepEquals(new JsonArray(new JsonArray(2,6)),first["ranges"]));
        Assert.Equal(["turn"],first.A("changed_shots").Strings());
        Assert.False(first.B("audio_changed"));
        Assert.Equal(0,first.I("hash_lists_reused"));
        Assert.Equal(older,Previews.Earlier(folder,Files.Sha(now)));
        Assert.Null(Previews.Earlier(folder,Files.Sha(older)));
        table["start"]["end"] = 3;
        table["turn"]["start"] = 3;
        var again = Compare();
        Assert.Equal(2,again.I("hash_lists_reused"));
        Assert.Equal(["start","turn"],again.A("changed_shots").Strings());
        Generate("yellow",now);
        Assert.Equal(1,Compare().I("hash_lists_reused"));
        Generate("green",older,0);
        var changed = Compare();
        Assert.Equal(1,changed.I("hash_lists_reused"));
        Assert.True(JsonNode.DeepEquals(new JsonArray(new JsonArray(0,6)),changed["ranges"]));
        foreach (var file in Directory.EnumerateFiles(cache,"*.hashes")) File.WriteAllText(file,"broken cache");
        Assert.Equal(0,Compare().I("hash_lists_reused"));
        Assert.Throws<Failure>(() => Previews.Changes(now,"wrong",older,Files.Sha(older),table,6,cache));
    }

    [Fact]
    public void AudioDiffersIndependentlyOfPictureChanges()
    {
        var table = Previews.Shots(Data.Object(new { frames=2,shots = new[] { new { id="all",start=0,end=2 } } }));
        const string hashes = "#dimensions 0: 64x64\n0,first\n0,second\n1,audio";
        var report = Previews.Compare(hashes,hashes+"-changed\n0,third",table,2);
        Assert.Equal(1,report.I("removed_tail"));
        Assert.Equal(0,report.I("changed_frames"));
        Assert.True(report.B("audio_changed"));
        var changed = Previews.Compare(hashes,hashes.Replace("64x64","65x72"),table,2);
        Assert.Equal(2,changed.I("changed_frames"));
        Assert.False(changed.B("audio_changed"));
        Assert.Throws<Failure>(() => Previews.Compare(hashes,hashes,table,3));
        Assert.Throws<Failure>(() => Previews.Compare(hashes,"1,only sound",table,2));
    }

    [Fact]
    public void RejectIncompleteBoardsAndDuplicateShotNames()
    {
        foreach (var board in new[]
        {
            """{"frames":30,"shots":[]}""",
            """{"frames":30,"shots":[{"id":"a","start":1,"end":30}]}""",
            """{"frames":30,"shots":[{"id":"a","start":0,"end":29}]}""",
            """{"frames":30,"shots":[{"id":"a","start":0,"end":5},{"id":"a","start":5,"end":30}]}"""
        })
            Assert.Equal(3,Assert.Throws<Failure>(() => Previews.Shots(JsonNode.Parse(board).Obj())).Code);
    }

    [ArchiveFact]
    public void Part25OpeningBeforeAndAfterTheShakeCorrection()
    {
        string root = Path.Combine(Program.Home,".golden","Rehearsal");
        var shots = new[] { Data.Object(new { id="carpet",start=0,end=198 }) };
        foreach (string name in new[] { "old","new" })
        {
            var data = PreviewMotion.Scan(Path.Combine(root,name+".mp4"),shots,0,90);
            Assert.True(JsonNode.DeepEquals(Files.Load(Path.Combine(root,name+".json")),data));
            Assert.Equal(name == "old",data[0].Obj().B("inspect"));
        }
    }
}
