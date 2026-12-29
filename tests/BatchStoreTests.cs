using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class BatchStoreTests
{
    [Fact]
    public void PrivateFilesAreClosedToOtherUsersAndTheWholeTreeIgnoresItself()
    {
        using var w=new BatchWorld(false);
        var path=w.Store.Write("episodes/x.json","{}");
        Assert.Equal("*\n",File.ReadAllText(w.Store.PathAt(".gitignore")));
        if (OperatingSystem.IsLinux())
        {
            Assert.Equal((UnixFileMode)Convert.ToInt32("600",8),File.GetUnixFileMode(path));
            Assert.Equal((UnixFileMode)Convert.ToInt32("700",8),File.GetUnixFileMode(Path.GetDirectoryName(path)!));
            Assert.Equal((UnixFileMode)Convert.ToInt32("700",8),File.GetUnixFileMode(w.Store.Learning));
        }
    }

    [Fact]
    public void AttemptsToOverwriteOutsideThePrivateFolderOrThroughLinksFail()
    {
        using var w=new BatchWorld();
        const string guide="guides/WRITING.md";
        string original=w.Text(guide);
        foreach (string path in new[]{"../outside.md",w.At(guide)})
            Assert.Throws<Failure>(()=>w.Store.Write(path,"changed"));
        string linked=w.Store.PathAt("linked");
        Directory.CreateSymbolicLink(linked,w.At("guides"));
        Assert.Throws<Failure>(()=>w.Store.Write("linked/WRITING.md","changed"));
        string file=w.Store.PathAt("points-to-guide");
        File.CreateSymbolicLink(file,w.At(guide));
        Assert.Throws<Failure>(()=>w.Store.Write(file,"changed"));
        File.Delete(file);
        ProcessTool.Run("ln",[w.At(guide),file],w.Root).Require("ln");
        Assert.Throws<Failure>(()=>w.Store.Write(file,"changed"));
        Assert.Equal(original,w.Text(guide));
        Assert.False(File.Exists(w.At("realkevbase_analytics/outside.md")));
    }

    [Fact]
    public void DamagedRecordsAreReportedAndRemainUnchanged()
    {
        using var w=new BatchWorld();
        const string broken="{\"confirmed\": ";
        string path=w.Store.Write(BatchLinks.FileName,broken);
        Assert.Contains("not valid JSON",Assert.Throws<Failure>(()=>w.Store.Load(BatchLinks.FileName)).Message);
        Assert.Equal(1,w.Run("learn").Code);
        Assert.Equal(broken,File.ReadAllText(path));
    }

    [Fact]
    public void AReplayReadsOnlyEarlierFilmsAndDoesNotEditCurrentEvidence()
    {
        using var w=new BatchWorld(false);
        foreach (var (n,days) in new[]{(5,6),(6,2)})
        {
            var date=w.Now.AddDays(-days);
            w.Film(n,$"Film {n}",$"word{n:D3} story",52+n,date);
            w.Post(n,date.AddHours(3),$"word{n:D3} video",52+n);
        }
        w.Capture(w.Now.AddDays(-3));
        w.Capture(w.Now.AddHours(-2));
        var records=Directory.GetFiles(w.Store.Learning,"*",SearchOption.AllDirectories).ToDictionary(path=>path,File.ReadAllBytes);
        string dateArg=BatchStore.Iso(w.Now.AddDays(-3)),target=w.At("then");
        string reply=w.Ok("replay","--as-of",dateArg,"--into",target);
        Assert.Contains("1 films compared",reply);
        Assert.Equal("part5.json",Path.GetFileName(Assert.Single(Directory.EnumerateFiles(w.At("then/episodes")))));
        Assert.All(records,k=>Assert.Equal(k.Value,File.ReadAllBytes(k.Key)));
        Assert.Equal(records.Keys.Order(),Directory.GetFiles(w.Store.Learning,"*",SearchOption.AllDirectories).Order());
        Assert.Equal(1,w.Run("replay","--as-of",dateArg,"--into",target).Code);
        Assert.Equal(1,w.Run("replay","--as-of",dateArg,"--into",w.Store.PathAt("inside")).Code);
        Assert.False(Directory.Exists(w.Store.PathAt("inside")));
    }

    [Fact]
    public void TheCommandAcceptsAnIsolatedLearningRootAndExplicitClockAndSettings()
    {
        using var w=new BatchWorld();
        string path=w.At("second-study");
        var info=w.Client("learn");
        w.Set("settings.toml","compare_from_part = 1\n[data]\nfresh_hours = 150");
        info.Environment["SHOWRUNNER_LEARNING"]=path;
        info.Environment["SHOWRUNNER_NOW"]=BatchStore.Iso(w.Now.AddDays(4));
        info.Environment["SHOWRUNNER_SETTINGS"]=w.At("settings.toml");
        var reply=BatchWorld.Call(info);
        Assert.Equal(0,reply.Code);
        Assert.DoesNotContain("newer numbers",reply.Stdout);
        Assert.Contains("4 days ago",reply.Stdout);
        Assert.True(File.Exists(w.At("second-study",BatchPages.Brief)));
        Assert.False(File.Exists(w.Store.PathAt(BatchPages.Brief)));
        Assert.Equal(BatchStore.Iso(w.Now.AddDays(4)),Files.Load(w.At("second-study",BatchLearn.Findings)).Obj().S("checked"));
        info.Environment["SHOWRUNNER_LEARNING"]=w.At("guides");
        Assert.Equal(3,BatchWorld.Call(info).Code);
        info.Environment["SHOWRUNNER_LEARNING"]=w.Root;
        Assert.Equal(3,BatchWorld.Call(info).Code);
    }
}
