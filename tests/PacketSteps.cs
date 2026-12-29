using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

internal static class PacketContext
{
    internal static JsonObject PacketData(this ReviewProject p,JsonArray? warnings=null) => Packet.Write(p.Ctx,26,p.Index(warnings));
}

[Binding]
[Scope(Feature="Demonstrate that checks belong to this episode and this movie")]
public sealed class PacketSteps : IDisposable
{
    readonly ReviewProject p=new();
    readonly string old=new('b',64);
    JsonArray warnings=[];
    string page="",draft="";
    string[] wrong=[];
    JsonObject record=[];

    public void Dispose()=>p.Dispose();

    [Given("a checked movie with warnings, incomplete coverage and previous findings")]
    public void Previous()
    {
        p.Prepare();
        p.Prior(24);
        Files.Save(p.Check("clearance.json"),p.Sweep(new
        {
            kind="crossing",first="cat",second="rug",value=.0042,allow=0,worst=27,on=new[] {new[] {12,40}},
            text="frames 12-40: cat and rug overlap 4.2 mm, 9 edge crossings, deepest at (0.100, 1.020, -0.300), worst at 27"
        }));
        var broken=Data.Object(new {name=Attempts.Gates,status="fail",log="checks.log",excerpt=new[] {"FAIL clearance"}});
        Assert.NotNull(Attempts.Record(p.Ctx,Data.Object(new
        {
            steps=new[] {broken},failed=broken,ended="2026-12-24T09:00:00Z",result="fail",groups=new[] {"standard","episode"},reused=0
        })));
        Files.Save(p.Check("clearance.json"),p.Sweep());
        var prior=Data.Object(new {warnings=new[] {new {check="engine-check",message="shot wide holds still"},new {check="preflight",message="stale"}}});
        var report=Data.Object(new {steps=new object[]
        {
            new {name="engine-check",reused=true},
            new {name="preflight",findings=new[] {new {level="warn",message="new"},new {level="fail",message="broken"}}}
        }});
        warnings=Verification.Concerns(report,prior);
    }

    [When("a packet is produced")]
    public void Produce()
    {
        record=p.PacketData(warnings);
        page=File.ReadAllText(p.Check(Packet.Page));
    }

    [Then("the movie identity, measured facts, open warnings and coverage gaps are distinguishable")]
    public void Facts()
    {
        Assert.Equal(Packet.Render(record),page);
        Assert.Equal(p.Sha,record.O("candidate").S("sha256"));
        Assert.NotNull(Packet.Saved(p.Ctx,26,p.Sha));
        var headings=page.Split("\n## ").Skip(1).Select(s=>s.Split('\n',2)).ToDictionary(s=>s[0],s=>s[1]);
        Assert.Contains(p.Sha,headings["The movie"]);
        Assert.Contains("30 frames, 1.000 seconds",headings["The movie"]);
        Assert.Contains("-15 LUFS",headings["Checks"]);
        Assert.Contains("Beside Part 24, the nearest earlier release",headings["Beside other cuts"]);
        Assert.Contains("engine-check: shot wide holds still",headings["Still open"]);
        Assert.Contains("480 ms internal pause",headings["Lines to listen to"]);
        Assert.Contains("heard as \"What D R O\" (transcript differs)",headings["Lines to listen to"]);
        Assert.Contains("cannot judge stereo, acting or taste",headings["What the listener said"]);
        var covered=headings["What the checks looked at"];
        Assert.Contains("wide holds still on purpose from frame 2 to 9: nobody answers.",covered);
        Assert.Contains("All 16 subtitles were read back",covered);
        Assert.Contains("Eyes were measured in wide (M, 3 frames).",covered);
        Assert.Contains("G looks at M, at most 5.2 degrees off with 8 allowed, on frames 12.",covered);
        Assert.Contains("G hand and mug (frames 12 to 20, up to 4 mm allowed)",covered);
        var gaps=headings["What they did not"];
        Assert.Contains("Nobody's eyes were measured in home, which shows M and G",gaps);
        Assert.Contains("street: Too far.",gaps);
        Assert.Contains("Lips behind a subtitle, so not compared: daddy",gaps);
        Assert.Contains("Spoken off screen, so no lips to compare: song",gaps);
        Assert.Contains("test_cat passed on this movie",gaps);
        Assert.Contains("test_dog did not run",gaps);
        Assert.DoesNotContain("stale",page);
    }

    [Then("the packet identifies automatic gaze, reach and steady grip checks as sampled")]
    public void Samples()
    {
        Assert.Contains("gaze and reach checks sample visible frames",page);
        Assert.Contains("steady grip is sampled every 15 frames",page);
    }

    [Then("a reused check retains its warning")]
    public void Retained() => Assert.Equal(["shot wide holds still","new"],
        record.A("warnings").Select(w=>w.Obj().S("message")).ToArray());

    [Then("a problem dropped from coverage is not reported as fixed")]
    public void Coverage()
    {
        var row=Assert.Single(record.O("history").A("settled")).Obj();
        Assert.Equal("That pair is not checked any more.",row.S("how"));
        Assert.Equal("frames 12-40: cat and rug overlap 4.2 mm, worst at 27",row.S("what"));
        Assert.Contains(row.S("how"),page);
    }

    [Given("notes under an older candidate hash")]
    public void Earlier()
    {
        p.Prepare();
        Files.Write(p.NotesPath,"Loose thoughts from the workprint");
        Packet.OpenNotes(p.Ctx,old);
        File.AppendAllText(p.NotesPath,"Too slow in the middle.\n");
    }

    [When("a packet for a new movie is generated twice")]
    public void Repair()
    {
        record=p.PacketData();
        page=File.ReadAllText(p.Check(Packet.Page));
        File.AppendAllText(p.Check(Packet.Page),"unmeasured");
        Assert.Null(Packet.Saved(p.Ctx,26,p.Sha));
        p.PacketData();
        Assert.Equal(page,File.ReadAllText(p.Check(Packet.Page)));
    }

    [Then("earlier notes survive and the new heading is not duplicated")]
    public void Preserved()
    {
        string notes=File.ReadAllText(p.NotesPath);
        Assert.StartsWith("Loose thoughts from the workprint\n\n## Candidate ",notes);
        Assert.Equal("Too slow in the middle.",Packet.Notes(p.Ctx,old));
        Assert.Single(notes.Split('\n'),line=>line==Packet.Heading+p.Sha);
    }

    [Then("the old words do not satisfy review of the new movie")]
    public void Specific()
    {
        Assert.Empty(Packet.Notes(p.Ctx,p.Sha));
        Assert.Equal("notes-missing",Assert.Single(Packet.Problems(p.Ctx,26,p.Sha)).Key);
        Assert.Equal(3,Assert.Throws<Failure>(()=>Packet.Insist(p.Ctx,26,p.Sha)).Code);
        File.AppendAllText(p.NotesPath,"Better.\n");
        Assert.Equal("Better.",Packet.Notes(p.Ctx,p.Sha));
        Assert.Equal(p.Sha,Packet.Insist(p.Ctx,26,p.Sha).O("candidate").S("sha256"));
        File.AppendAllText(p.Check("evidence-index.json")," ");
        Assert.Null(Packet.Saved(p.Ctx,26,p.Sha));
        Assert.Equal("packet-stale",Assert.Single(Packet.Problems(p.Ctx,26,p.Sha)).Key);
    }

    [Given("a starter card with placeholders")]
    public void Starter()=>draft=Card.Starter(p.Ctx,26);

    [When("the filmmaker checks the draft")]
    public void Inspect()=>wrong=Card.Read(p.Ctx,draft,26).Wrong;

    [Then("missing title, story, cast, wardrobe and ending facts need completion")]
    public void Missing()
    {
        Assert.Contains("the title is missing",wrong);
        foreach (var name in Card.Written) Assert.Contains(name+" is unfinished",wrong);
        Assert.Equal(5,Card.Read(p.Ctx,Card.Starter(p.Ctx,26,"Late Bus"),26).Wrong.Length);
        foreach (var (text,problem) in new[]
        {
            (p.Draft.Replace("Part 26","Part 25"),"the first line must be"),
            (p.Draft.Replace("Cast","Actors"),"nothing says Cast"),
            (p.Draft+"cast • Marv\n","Cast appears twice"),
            (p.Draft.Replace("The bus passes them","{{ending}}"),"Ending is unfinished"),
            (p.Draft+"He laughs\n","line 8 is not"),
            (p.Draft+string.Concat(Enumerable.Range(1,4).Select(i=>$"Fact {i} • x\n")),"keep the 8 that matter")
        })
        {
            Assert.Contains(problem,string.Join(' ',Card.Read(p.Ctx,text,26).Wrong));
            Assert.Equal(3,Assert.Throws<Failure>(()=>Card.Final(p.Ctx,text,26,new Dictionary<string,string>())).Code);
        }
    }

    [Then("continuity with an earlier film is optional")]
    public void Continuity()
    {
        Assert.Empty(Card.Read(p.Ctx,p.Draft,26).Wrong);
        Assert.Empty(Card.Read(p.Ctx,p.Draft+"Continuity • Standalone\n",26).Wrong);
        Assert.Empty(Card.Problems(p.Ctx,26));
        p.Prepare();
        var own=Card.MovieFacts(p.Ctx,26,p.Sha,new string('a',40));
        var done=Card.Final(p.Ctx,p.Draft+"Frames • 12\n",26,own);
        Assert.Equal(done,Card.Final(p.Ctx,done,26,own));
        Assert.Contains("Frames • 30 at 30 fps",done);
        Assert.DoesNotContain("Frames • 12",done);
    }
}
