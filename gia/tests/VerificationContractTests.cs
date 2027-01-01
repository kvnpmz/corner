namespace Gia.Tests;

public sealed class VerificationContractTests
{
    const string Early="direction-ready review-direction-verify";
    const string Stage="review-production-gates review-production-models";
    const string Videos="video-normal video-deep";
    const string Full=Early+" review-direction-candidate "+Videos+" engine-check review-delivery-encode "+Stage+" review-production-screen";

    [Theory]
    [InlineData("standard",false,Early+" "+Stage+" "+Videos)]
    [InlineData("episode",false,Early+" "+Stage)]
    [InlineData("release",false,"direction-ready direction-candidate preflight engine-check")]
    [InlineData("standard,episode",false,Early+" "+Stage+" "+Videos)]
    [InlineData("standard,release",false,Early+" "+Videos+" "+Stage+" direction-candidate preflight engine-check")]
    [InlineData("all",false,Full+" preflight")]
    [InlineData("all",true,Full+" candidate-sidecar preflight")]
    public void DirectedV1KeepsItsOrderedChecks(string groups,bool candidate,string expected)
    {
        using var p=new JobProject();
        Files.Write(p.FileAt(33,"out/candidate_33.mp4"),"movie");
        var plan=Verification.Plan(p.Context(),Verification.ParseGroups(groups),candidate);
        var steps=plan.A("steps").Select(Data.Obj).ToArray();
        Assert.Equal(expected.Split(),steps.Select(s=>s.S("name")));
        Assert.All(steps.Where(s=>s.S("kind")=="command"),step=>
        {
            Assert.Contains(step.S("name"),Parts.Checks.Keys);
            Assert.Null(step["skip"]);
            Assert.Null(step["blocked"]);
            if (step.B("movie_review")) Assert.Equal("films/33/out/candidate_33.mp4",step.A("argv").Last().Str());
        });
        Assert.Equal("gia-directed-v1",Contracts.Current);
        Assert.Equal(["delivery-encode","direction-verify","direction-candidate","production-gates","production-models","production-screen"],
            Contracts.Reviews);
        Assert.Equal((Early+" "+Stage+" "+Videos).Split(),Verification.Standard);
    }

    [Fact]
    public void AMissingRequiredReviewBlocksAnOptionalOneDoesNotAndNoMovieSkipsMovieChecks()
    {
        using var p=new JobProject();
        Files.Write(p.FileAt(33,"checks.lua"),"return {reviews={must=true,optional=false}}");
        var steps=Verification.Plan(p.Context(),Verification.Groups).A("steps").Select(Data.Obj)
            .ToDictionary(s=>s.S("name"));
        Assert.Equal("review-missing",steps["review-must"].O("blocked").S("key"));
        Assert.Equal("absent",steps["review-optional"].S("skip"));
        foreach (string name in new[]{"engine-check","review-direction-candidate","review-delivery-encode","review-production-screen"})
            Assert.Equal("needs films/33/out/candidate_33.mp4",steps[name].S("skip"));
    }
}
