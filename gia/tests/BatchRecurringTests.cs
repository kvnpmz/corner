using Reqnroll;
using System.Text.Json.Nodes;

namespace Gia.Tests;

[Binding]
public sealed class BatchRecurringTests : IDisposable
{
    readonly BatchWorld w=new();
    readonly JsonObject batch=new(),plan=new();
    readonly Dictionary<int,JsonObject> saved=[];
    string[] issues=[];
    public void Dispose() => w.Dispose();

    void Set(params int[] parts)
    {
        batch["rule13"]=true;
        batch["episodes"]=Data.Object(parts.ToDictionary(n=>n,n=>new {start="script"}));
        foreach (int n in parts) plan["part"+n]=Data.Object(new {lane="owner",recurring="music"});
    }

    [Given("ten films with music and a comic shot only in the last film")]
    internal void Ten()
    {
        Set(Enumerable.Range(67,10).ToArray());
        plan.O("part76")["recurring"]="gunshot";
    }

    [When("the producer checks Rule 13 across the plan")]
    internal void Check() => issues=w.Plans.Problems(batch,plan,saved);

    [Then("every consecutive pair without a comic shot is identified")]
    internal void Gaps()
    {
        Assert.Equal(8,issues.Length);
        foreach (int n in Enumerable.Range(67,8)) Assert.Contains(issues,s=>s.Contains($"{n}–{n+1}"));
    }

    [Then("the previous three-film rule leaves two gaps that Parts 72 and 74 fill")]
    internal void EveryOther()
    {
        foreach (int n in new[]{68,70,73}) plan.O("part"+n)["recurring"]="coupe music gunshot";
        Check();
        Assert.Collection(issues,s=>Assert.Contains("71–72",s),s=>Assert.Contains("74–75",s));
        foreach (int n in new[]{72,74}) plan.O("part"+n)["recurring"]="coupe music gunshot";
        Check();
        Assert.Empty(issues);
    }

    [Fact]
    public void CheckAdjacentBatchesButDoNotBridgeUnmadeParts()
    {
        Set(71,73,75);
        Check();
        Assert.Empty(issues);
        saved[70]=Data.Object(new {film=new {sha256=Files.Digest("checked")},measured=new {gunshot=false}});
        Check();
        Assert.Contains("70–71",Assert.Single(issues));
        saved[70].O("measured")["gunshot"]=true;
        saved[76]=Data.Object(new {film=new {sha256=Files.Digest("later")},measured=new {gunshot=false}});
        Check();
        Assert.Contains("75–76",Assert.Single(issues));
        saved[76].O("measured")["gunshot"]=true;
        Check();
        Assert.Empty(issues);
    }

    [Fact]
    public void IncludeCurrentUnreleasedNeighborBeforeItHasMeasurements()
    {
        Set(77);
        const string file="films/76/out/candidate_76.mp4";
        w.Set(file,"review");
        var cut=Data.Object(new {sha256=Files.Sha(w.At(file)),recurring=new[]{"music"}});
        var neighbor=Data.Object(new {name="76",state="finished"});
        neighbor["episodes"]=new JsonObject { ["76"]=new JsonObject { ["finished"]=cut } };
        w.Plans.Save(neighbor);
        Check();
        Assert.Contains("76–77",Assert.Single(issues));
        cut["recurring"]=Data.Array(new[]{"music","gunshot"});
        w.Plans.Save(neighbor);
        Check();
        Assert.Empty(issues);
    }

    [Theory]
    [InlineData("")]
    [InlineData("pistol")]
    [InlineData("music music")]
    public void EachFilmNeedsAValidChoice(string value)
    {
        Set(68);
        plan.O("part68")["recurring"]=value;
        Check();
        Assert.Contains("Part 68",Assert.Single(issues));
        batch.Remove("rule13");
        plan.O("part68").Remove("recurring");
        Check();
        Assert.Empty(issues);
    }

    [Fact]
    public void AnExpiredRevisionLeavesTheReviewsAndHistoryIntact()
    {
        var group=w.Ready();
        group["contract"]=BatchTen.Contract;
        group["state"]="finished";
        group["deadline"]=w.Now.AddHours(1).ToUnixTimeSeconds();
        foreach (var (part,row) in group.O("episodes"))
        {
            row!["finished"]=Data.Object(new {sha256=Files.Digest("checked "+part)});
            row["until"]=w.Now.AddMinutes(part=="54" ? 5 : -5).ToUnixTimeSeconds();
        }
        w.Plans.Save(group);
        w.Set("notes.json","""{"54":"New music","55":"Change the shot"}""");
        string before=Files.Sha(w.InBatch(BatchPlans.State));
        var error=Assert.Throws<Failure>(()=>new BatchTen(w.Store).Revise([54,55],w.At("notes.json")));
        Assert.Contains("Part 55",error.Message);
        Assert.Equal(before,Files.Sha(w.InBatch(BatchPlans.State)));
        Assert.Empty(w.Calls());
    }

    [Fact]
    public void ShotRequiresTheCurrentNotesFrameAndSound()
    {
        var checkedPlan=w.Ready();
        var mine=checkedPlan.O("episodes").O("55");
        const string folder="films/55/",movie=folder+"out/candidate_55.mp4";
        w.Set(movie,"test movie");
        string sha=Files.Sha(w.At(movie));
        w.Set(folder+"out/candidate.sha256",sha+"  "+movie);
        mine["finished"]=w.Runner.Ready(55);
        w.Set(folder+"out/checks/review-packet.json",Data.Object(new {candidate=new {sha256=sha,frames=1650}}).ToJsonString());
        const string sound=folder+"out/audio/sources.json",notes=folder+"notes.md";
        const string cue="Rule 13 • gunshot • 104 • The starting pistol pops above an empty track.";
        bool Ready() => w.Runner.Rows(checkedPlan).Any(row=>row.Contains("Part 55: review movie ready"));
        w.Set(sound,"""["library/props/marv_pistol/sync.wav"]""");
        foreach (string line in new[]{cue.Replace("104","1650"),cue.Replace("gunshot","gun"),cue.Replace("gunshot","coupe"),""})
        {
            w.Set(notes,Packet.Heading+Files.Digest("old")+"\n"+cue+"\n"+Packet.Heading+sha+"\n"+line);
            Assert.False(Ready());
        }
        w.Set(notes,Packet.Heading+sha+"\n"+cue);
        w.Set(sound,"""["library/music/neon_drive.wav"]""");
        Assert.False(Ready());
        w.Set(sound,"""["library/props/marv_pistol/sync.wav"]""");
        Assert.True(Ready());
        mine.Remove("recurring");
        w.Clear(notes);
        Assert.True(Ready());
    }
}
