namespace Gia.Tests;

public sealed class ReleaseStateTests
{
    [Theory]
    [InlineData("", "", "production")]
    [InlineData("checks/release/state.json", "", "releasing")]
    [InlineData("checks/release/approval.json", "", "releasing")]
    [InlineData("release/approval.json", "", "releasing")]
    [InlineData("release/journal.jsonl", "prepared", "releasing")]
    [InlineData("release/journal.jsonl", "withdrawn", "production")]
    [InlineData("release/journal.jsonl", "verified", "production")]
    [InlineData("release/finished.json", "", "released")]
    [InlineData("master", "", "released")]
    public void AdviceAndEditChecksAgree(string marker,string last,string expected)
    {
        using var p=new ReviewProject();
        p.Prepare();
        if (marker=="master") Files.Write(p.Ctx.PathTo("masters","part26.mp4"),"master");
        else if (last!="") Files.Write(p.Local(marker),"{\"step\":\"prepared\"}\n{\"step\":\""+last+"\"}\n");
        else if (marker!="") Files.Save(p.Local(marker),new {});

        bool frozen=expected!="production";
        if (frozen)
        {
            Assert.Throws<Failure>(()=>Contracts.Guard(p.Ctx,26));
            Assert.Throws<Failure>(()=>RenderCut.Writable(p.Ctx));
        }
        else
        {
            Contracts.Guard(p.Ctx,26);
            RenderCut.Writable(p.Ctx);
        }
        Assert.Equal(frozen,new ViewedFilm(p.Ctx,26).Closed);
        var advice=Changes.Report(p.Ctx,26);
        Assert.Equal(expected switch
        {
            "production"=>"gia build 26 prep",
            "releasing"=>"gia release 26 --status",
            _=>"gia library 26 --json"
        },Assert.Single(advice.Next));
        Assert.Equal(expected,Contracts.State(p.Ctx,26).Word);
        if (expected!="released") Assert.Equal(expected,Recovery.Situation(p.Ctx,26).S("state"));
    }
}
