using Reqnroll;
using static Gia.ReleaseAuthority;
using static Gia.Tests.DeliveryTests;

namespace Gia.Tests;

public sealed partial class ReleaseStepsTests
{
    string? selected;
    byte[] reviewed=[];

    [Given("a gated candidate")]
    public void Gated()
    {
        Ready();
        var command=new Context(project.Root,["gate","16","--sha",sha]);
        var gate=Gate.Run(command,(c,n,s)=>Preflight.Run(c,n,s,["candidate","review"]),Packet.Insist);
        Assert.Equal(0,gate.Code);
        reviewed=File.ReadAllBytes(Output("candidate_16.mp4"));
    }

    [When(@"^the filmmaker receives (.*)$")]
    public void Receive(string example)
    {
        string yes=$"I approve GIA Part 16 for release, SHA-256 {sha}.";
        var (sender,text)=example switch
        {
            "silence"=>(Sender.Unknown,""),
            "praise without a full hash"=>(Sender.Owner,"Love it. I approve Part 16."),
            "approval for a previous version"=>(Sender.Owner,yes.Replace(sha,Files.Digest("previous"))),
            "an agent's approval including the full hash"=>(Sender.Agent,yes),
            "a hash without an approval"=>(Sender.Owner,sha),
            "owner approval of another episode"=>(Sender.Owner,yes.Replace("Part 16","Part 17")),
            "owner approval followed by changed bytes" or "owner approval followed by stale review evidence" or
            "explicit owner approval for this episode and its full hash"=>(Sender.Owner,yes),
            _=>throw new ArgumentException(example)
        };
        if (example.EndsWith("changed bytes")) File.AppendAllText(Output("candidate_16.mp4"),"changed");
        if (example.EndsWith("stale review evidence")) File.AppendAllText(Output("checks/evidence-index.json")," ");
        try { selected=Select(ctx,16,sender,text,sha); }
        catch (Failure) when (example.EndsWith("stale review evidence")) { selected=null; }
        if (selected!=null) Assert.Equal(0,Run(ctx,sha:selected).Execute().Code);
    }

    [Then(@"^the filmmaker (waits|waits for the owner|does not release the new version|may release exactly those bytes)$")]
    public void Decision(string action)
    {
        if (action=="may release exactly those bytes")
        {
            Assert.Equal(sha,selected);
            Assert.Equal(reviewed,File.ReadAllBytes(Movie));
            Assert.Equal(sha,Files.Load(Evidence).Obj().O("approval").S("approved_sha256"));
        }
        else
        {
            Assert.Null(selected);
            Assert.False(File.Exists(Movie));
            Assert.False(File.Exists(Output("checks/release/approval.json")));
            Assert.False(File.Exists(Output("checks/release/state.json")));
            Assert.Equal(source,Commit);
        }
    }
}

public class ReleaseAuthorityTests
{
    [Fact]
    public void AGeneratedPromptOrAmbiguousReplyIsNotConsent()
    {
        using var project=new ReleaseProject();
        var ctx=project.Ready(16);
        var sha=ReleaseProject.Sha(16);
        var yes="approve part16 "+sha;
        foreach (string text in new[]{"do not "+yes,yes+" if it changes",yes[..^1],yes+"\n"+yes})
            Assert.Null(Select(ctx,16,Sender.Owner,text,sha));
        Assert.Null(Select(ctx,16,Sender.Unknown,yes,sha));
        Assert.Equal(sha,Select(ctx,16,Sender.Owner,yes,sha));
    }
}
