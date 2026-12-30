using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class BatchViewTests
{
    static BatchStore Ordinary(BatchWorld world)
    {
        Files.Write(world.At("gia.toml"),string.Join('\n',File.ReadLines(world.At("gia.toml")).Where(s=>!s.StartsWith("ffprobe ")))+"\n");
        return world.Place();
    }

    [Fact]
    public void AnswersUseTheFilesEvenAfterAnEditThatKeepsTheSizeAndDate()
    {
        using var world=new BatchWorld();
        var store=Ordinary(world);
        var first=BatchResults.Load(store,remember:true);
        string cache=store.PathAt(".readings");
        Assert.True(File.Exists(cache));
        if (OperatingSystem.IsLinux())
            Assert.Equal(UnixFileMode.UserRead|UnixFileMode.UserWrite,File.GetUnixFileMode(cache));
        var before=Files.Sha(cache);
        var query=BatchResults.Load(store);
        Assert.True(JsonNode.DeepEquals(Data.Node(first.Matches),Data.Node(query.Matches)));
        Assert.True(JsonNode.DeepEquals(Data.Node(first.Table),Data.Node(query.Table)));
        Assert.True(JsonNode.DeepEquals(Data.Node(first.Posts.Values),Data.Node(query.Posts.Values)));
        Assert.Equal(before,Files.Sha(cache));
        var post=("youtube","yt0005");
        static double Get(BatchData data,(string,string) post,string field) => data.Posts[post].A("seen")[0].Obj().N(field);
        Assert.Equal(1000,Get(query,post,"views"));
        string folder=query.Captures.Single(c=>c.Site=="youtube").Folder;
        void Edit(string leaf,string old,string changed)
        {
            string path=Files.Inside(folder,leaf);
            var when=File.GetLastWriteTimeUtc(path);
            long length=new FileInfo(path).Length;
            var text=File.ReadAllText(path);
            Assert.Contains(old,text);
            File.WriteAllText(path,text.Replace(old,changed));
            File.SetLastWriteTimeUtc(path,when);
            Assert.Equal(length,new FileInfo(path).Length);
        }
        Edit("posts_90d.csv","\"1000\"","\"1468\"");
        Assert.Equal(1468,Get(BatchResults.Load(store),post,"views"));
        Assert.Equal(before,Files.Sha(cache));
        BatchResults.Load(store,remember:true);
        Assert.NotEqual(before,Files.Sha(cache));
        Edit("recent_video_analytics.csv","\"55\"","\"72\"");
        var revised=BatchResults.Load(store);
        Assert.Equal(72,Get(revised,post,"stayed"));
        Assert.Equal(55,Get(query,post,"stayed"));
        var rejected=new BatchLinks(store);
        rejected.Decide(revised.Posts,5,post.Item1,post.Item2,"checked the scene");
        var approved=BatchResults.Load(store,remember:true);
        Assert.Equal("confirmed",approved.Table[5].O("youtube").S("state"));
        rejected.Reject(5,post.Item1,post.Item2);
        Assert.False(BatchResults.Load(store).Table[5].ContainsKey("youtube"));
        Assert.Empty(BatchResults.Load(store,world.Now.AddDays(-10)).Captures);
    }

    [Fact]
    public void ANewDescriptionOrAChangedScriptBreaksReuseAndDamageNeverHidesAProblem()
    {
        using var world=new BatchWorld();
        var store=Ordinary(world);
        string cache=store.PathAt(".readings");
        string Build()
        {
            BatchResults.Load(store,remember:true);
            return Files.Sha(cache);
        }
        string current=Build();
        Assert.Equal(current,Build());
        string page=world.Records.PathFor(5);
        var earlier=Files.Load(page).Obj();
        earlier.O("described")["caption"]="He sells a hat.";
        Files.Save(page,earlier);
        string amended=Build();
        Assert.NotEqual(current,amended);
        string script=world.At("archive/part5/performance.json");
        File.WriteAllText(script,File.ReadAllText(script).Replace("Why are you late?","Why take his hat?"));
        current=Build();
        Assert.NotEqual(amended,current);
        File.AppendAllText(cache,"not from the project");
        Assert.NotEqual(current,Files.Sha(cache));
        Assert.Equal(current,Build());
        File.WriteAllText(page,"{");
        Assert.Throws<Failure>(()=>BatchResults.Load(store));
        Assert.Equal("{",File.ReadAllText(page));
    }

    [Fact]
    public void AnOldMovieWithNoTimingRecordIsBoundToItsBytes()
    {
        using var world=new BatchWorld(false);
        world.Film(5,seconds:4,described:false);
        world.Clear("history/films/part5.checks.json");
        world.Clear("archive/part5/shots.json");
        var store=Ordinary(world);
        string file=world.At("history/films/part5.mp4");
        var stamp=File.GetLastWriteTimeUtc(file);
        string Rebuild(int duration)
        {
            ProcessTool.Run("ffmpeg",["-v","error","-y","-f","lavfi","-i",$"color=c=red:s=108x192:r=30:d={duration}",
                "-an","-c:v","libx264","-threads","1","-pix_fmt","yuv420p",file],world.Root).Require("movie");
            File.SetLastWriteTimeUtc(file,stamp);
            Assert.Equal(duration,new BatchFilm(store.Context,5).Seconds());
            BatchResults.Load(store,remember:true);
            return Files.Sha(store.PathAt(".readings"));
        }
        Assert.NotEqual(Rebuild(4),Rebuild(5));
    }
}
