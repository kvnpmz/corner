using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class BatchMatchingTests
{
    [Fact]
    public void VaryingCaptionsAndPublishingTimesCanStillMatch()
    {
        using var w=new BatchWorld(false);
        var at=w.Now.AddDays(-4);
        w.Film(5,"Reply All","Marv writes an email to the whole government.",57.3,at.AddHours(-9));
        w.Film(6,"Shrimp","A cartel party with shrimp.",52.1,at.AddHours(-8));
        w.Post(5,at,"",57.3,youtube:"Man sends email to whole government",tiktok:"man emails the whole government #fyp",
            instagram:"email to the government");
        w.Post(6,at.AddHours(1),"Two men at a cartel party",52.1);
        w.Capture(at.AddHours(30));
        var row=BatchResults.Load(w.Store).Matches[5];
        foreach (var (site,id) in new[]{("youtube","yt0005"),("tiktok","770005"),("instagram","ig0005")})
        {
            Assert.Equal(id,row.O(site).S("id"));
            Assert.Equal("matched",row.O(site).S("state"));
        }
    }

    static void Twins(BatchWorld w)
    {
        foreach (int n in new[]{5,6})
        {
            w.Film(n,"Untitled","Two men argue.",55,w.Now.AddDays(-4).AddHours(-9));
            w.Post(n,w.Now.AddDays(-4),"Funny video",55);
        }
        w.Capture(w.Now.AddDays(-2));
    }

    [Fact]
    public void UncertainMatchesNeverCountAsEvidence()
    {
        using var w=new BatchWorld(false);
        Twins(w);
        var data=BatchResults.Load(w.Store);
        Assert.Equal(2,data.Matches.Count);
        foreach (var row in data.Matches.Values)
            Assert.All(row,k=>Assert.Equal("uncertain",k.Value.Obj().S("state")));
        Assert.Null(BatchResults.Value(data.Table[5],"youtube","stayed",100));
        Assert.Contains(new BatchFresh(w.Store).Coverage(data.Table,w.Records.Everything()),s=>s.Contains("Only guessed"));
    }

    [Fact]
    public void OnlyTheOwnerCanChangeAConfirmationOrARejection()
    {
        using var w=new BatchWorld(false);
        Twins(w);
        w.Ok("confirm","5","youtube","yt0006");
        w.Ok("confirm","5","tiktok","770006");
        var blocked=w.Run("link","6","youtube","yt0006","--because","a different opinion");
        Assert.Equal(1,blocked.Code);
        Assert.Contains("Only the owner can change",blocked.Stdout);
        w.Ok("reject","6","instagram","ig0006");
        Assert.Equal(1,w.Run("link","6","instagram","ig0006","--because","the first guess").Code);
        w.Capture(w.Now.AddHours(-3));
        var data=BatchResults.Load(w.Store);
        Assert.Equal("yt0006",data.Matches[5].O("youtube").S("id"));
        Assert.Equal("confirmed",data.Matches[5].O("youtube").S("state"));
        Assert.NotEqual("ig0006",data.Matches[6].O("instagram").S("id"));
        Assert.Equal(55,BatchResults.Value(data.Table[5],"youtube","stayed",100)!.Value);
    }

    [Fact]
    public void PostingTimesAndExplicitCorrectionsSurviveTheRemovalOfAnOldCapture()
    {
        using var w=new BatchWorld(false);
        var at=w.Now.AddDays(-4);
        w.Film(5,"Reply All","Marv writes an email to the whole government.",57.3,at.AddHours(-9));
        w.Post(5,at,"Man emails the whole government",57.3);
        w.Post(6,at.AddHours(1),"Something else",40);
        w.Capture(at.AddHours(30));
        var (data,found,_,_)=w.Study();
        var kept=w.Records.Load(5)!.O("posts").O("tiktok");
        Assert.Equal("770005",kept.S("id"));
        Assert.Equal(at,BatchStore.When(kept.S("published")));
        Assert.Equal("matched",kept.S("state"));
        Assert.Empty(found.A("moved"));
        new BatchLinks(w.Store).Decide(data.Posts,5,"tiktok","770006","the owner said so");
        var moved=w.Study().Found;
        Assert.Contains("belonged to post 770005 so far, and now to 770006",BatchFresh.Moved(moved).First());
        Directory.Delete(w.At("realkevbase_analytics/snapshots"),true);
        var final=w.Study().Found;
        Assert.Equal("770006",w.Records.Load(5)!.O("posts").O("tiktok").S("id"));
        Assert.Empty(final.A("moved"));
    }

    [Fact]
    public void ASpecialEditKeepsItsViewsAndExcludesWatchNumbers()
    {
        using var w=new BatchWorld(false);
        w.Film(5,"Reply All","An email to everybody.",57.3);
        w.Post(5,w.Now.AddDays(-4),"Something else",17);
        w.Capture(w.Now.AddDays(-2));
        w.Ok("link","5","tiktok","770005","--because","a shorter cut","--other-edit");
        var row=BatchResults.Load(w.Store).Table[5];
        Assert.Null(BatchResults.Value(row,"tiktok","completion",100));
        Assert.Equal(1000,BatchResults.Value(row,"tiktok","views",50)!.Value);
    }
}
