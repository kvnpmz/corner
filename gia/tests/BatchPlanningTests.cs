using System.Text.Json.Nodes;
using static Gia.Tests.BatchWorld;

namespace Gia.Tests;

public sealed class BatchPlanningTests
{
    [Theory]
    [InlineData("52-56","52-56")]
    [InlineData("54 to 56","54-56")]
    [InlineData("54 through 55","54-55")]
    [InlineData("55, 52 and 53","52-53+55")]
    [InlineData("55 54+54 56","54-56")]
    [InlineData("49","49")]
    public void NumbersRoundTrip(string text,string name)
    {
        var parts=BatchPlans.Parse(text);
        Assert.Equal(name,BatchPlans.NameOf(parts));
        Assert.Equal(parts,BatchPlans.Parse(name));
    }

    [Theory]
    [InlineData("")]
    [InlineData("all")]
    [InlineData("55-54")]
    [InlineData("0")]
    [InlineData("../45")]
    public void InvalidNumbersAreRefused(string text) => Assert.Throws<Failure>(()=>BatchPlans.Parse(text));

    [Fact]
    public void FourBatchesShareTheRightMix()
    {
        var mix=Data.Object(new {proven=70,variation=20,experiment=10});
        Dictionary<int,JsonObject> records=[];
        string[] first=["proven","proven","proven","variation","experiment"];
        Assert.Equal(first,BatchPlans.Lanes([],5,mix));
        for (int j=0;j<4;j++)
            foreach (var lane in BatchPlans.Lanes(records,5,mix))
                records[records.Count+1]=Data.Object(new {intended=new {lane}});
        string[] seen=records.Values.Select(r=>r.O("intended").S("lane")).ToArray();
        Assert.Equal([14,4,2],BatchPlans.LaneNames.Select(k=>seen.Count(s=>s==k)));
        Assert.Throws<Failure>(()=>BatchPlans.GivenLanes("1/2/3",4));
        Assert.Throws<Failure>(()=>BatchPlans.GivenLanes("-1/2/3",4));
    }

    [Fact]
    public void EachPagePreservesTheOwnersChoiceAndKeepsTheNumbersPrivate()
    {
        using var w=new BatchWorld();
        var batch=w.Ready();
        var entry=w.Records.Load(54)!.O("intended");
        Assert.Equal("proven",entry.S("lane"));
        Assert.Equal("early-goon",entry.O("test").S("question"));
        Assert.Equal("goon_first <= 10",entry.O("test").S("condition"));
        Assert.Contains("71%",entry.S("why"));
        Assert.Empty(w.Calls());
        Assert.False(File.Exists(w.Plans.Script(54)));
        var page=File.ReadAllText(batch.O("episodes").O("54").S("page"));
        foreach (var text in new[]{"charity auction","Marv wears a bow tie.","Goon or gooning is said within the first 10 seconds.",
            "The word005 thing happens at the bakery.","Undercover as a librarian","WRITING.md","Studio Sample"})
            Assert.Contains(text,page);
        string guide=w.At("guides","WRITING.md");
        Assert.Contains(guide,page);
        Assert.DoesNotMatch(@"%|\bviews\b|stayed|YouTube|TikTok|Instagram|71",page.Replace(guide,"WRITING.md"));
    }

    [Fact]
    public void CheckExplainsEveryBrokenPlanWithoutSavingAnyOfThem()
    {
        using var w=new BatchWorld();
        w.Plans.Prepare([54,55],"1/1/0");
        var path=w.InBatch(BatchPlans.Plan);
        foreach (var (old,value,reason) in new[]{
            ("A polite charity auction","A film that gets 80% retention at a polite charity auction","not how films performed"),
            ("Marv wears a bow tie.","Two more views.","not how films performed"),
            ("family = \"contest\"","family = \"musical\"","is not one of"),
            ("test = \"early-goon\"","test = \"early-bird\"","is unknown"),
            ("test = \"early-goon\"\nside = \"yes\"","test = \"clear-early\"\nside = \"no\"","against a rule of the owner"),
            ("test = \"early-goon\"","test = \"rhyme-last\"","never put to a test"),
            ("builds_on = [5]","builds_on = [2]","has no record"),
            ("builds_on = [5]","builds_on = [\"five\"]","as a list of part numbers"),
            ("lane = \"variation\"","lane = \"experiment\"","The lanes of this batch are"),
            ("[part55]","[part56]","is not part of this batch"),
            (Direction,"Something funny.","has 2 words"),
            (Direction,"The word005 thing happens at the bakery again, and the word005 thing happens at the bakery once more.","retells Part 5")})
        {
            Files.Write(path,Plan.Replace(old,value));
            Assert.Contains(reason,Assert.Throws<Failure>(()=>w.Plans.Check(Name)).Message);
        }
        Assert.Null(w.Records.Load(54));
        Assert.Null(w.Records.Load(55));
        Assert.Empty(w.Calls());
    }

    [Fact]
    public void FiveEpisodesNeedDifferentStoriesPlacesAndExamples()
    {
        using var w=new BatchWorld();
        var plan=string.Join('\n',Enumerable.Range(52,5).Select(n=>$"""
            [part{n}]
            lane = "proven"
            builds_on = [5]
            family = "contest"
            place = "home"
            direction = "A long quiet evening number{n} with topic{n} and object{n} and person{n} that nobody planned for at all."
            """));
        var e=Assert.Throws<Failure>(()=>w.Ready("52-56",plan,"5/0/0"));
        Assert.Contains("share the story type \"contest\"",e.Message);
        Assert.Contains("share the place \"home\"",e.Message);
        Assert.Contains("all build on Part 5",e.Message);
    }

    [Fact]
    public void HistoryDoesNotBelongToANewBatchOrACandidateWithTheSameNumber()
    {
        using var w=new BatchWorld();
        w.Set("films/5/out/candidate_5.mp4","a new experimental cut");
        w.Set("films/5/script.md","Marv: What is this?");
        var original=w.Text("realkevbase_analytics/learning/episodes/part5.json");
        var film=new BatchFilm(w.Store.Context,5);
        Assert.Equal("released",film.State);
        Assert.Equal(w.At("history/films/part5.mp4"),film.Movie);
        Assert.Null(film.Draft);
        Assert.Contains("Part 5 is not free",Assert.Throws<Failure>(()=>w.Plans.Prepare([5,54])).Message);
        w.Set("masters/part5.mp4","a different, local release");
        Assert.Equal(w.At("masters/part5.mp4"),Contracts.Master(w.Store.Context,5));
        Assert.Equal(film.Movie,new BatchFilm(w.Store.Context,5).Movie);
        w.Clear("history/films/part5.mp4");
        Assert.Equal([5],w.Records.Refresh([5]).Missing);
        w.Clear("masters/part5.mp4");
        Assert.Equal([5],w.Records.Refresh([5]).Missing);
        Assert.Equal(1,w.Run("describe","5").Code);
        Assert.Contains("published",Assert.Throws<Failure>(()=>w.Plans.Prepare([5,54])).Message);
        Assert.Equal(original,w.Text("realkevbase_analytics/learning/episodes/part5.json"));
        Assert.Empty(w.Calls());
    }

    [Fact]
    public void OnlyDroppedReservationsBecomeAvailableAgain()
    {
        using var w=new BatchWorld();
        w.Ready();
        Assert.Contains("already belong",Assert.Throws<Failure>(()=>w.Plans.Prepare([55,56])).Message);
        Assert.Contains("Free for a new plan: Parts 54 and 55.",w.Ok("drop",Name));
        Assert.Null(w.Records.Load(54));
        Assert.Null(w.Plans.Load(Name));
        var dropped=Assert.Single(Directory.EnumerateDirectories(w.Store.PathAt("batches"),Name+".dropped-*"));
        Assert.Equal(Plan,File.ReadAllText(Path.Join(dropped,BatchPlans.Plan)));
        Assert.Equal("planning",w.Plans.Prepare([55,56],"1/1/0").Batch.S("state"));
        Assert.Equal("55-56",Assert.Single(w.Plans.Everything()).S("name"));
    }

    [Fact]
    public void AStartedFilmAndAScriptAreKeptWhenThePlanIsDropped()
    {
        using var w=new BatchWorld();
        w.Ready();
        w.Set("films/54/script.md","owner's work");
        w.Set("films/55/brief.md");
        w.Set("films/55/card.md","unfinished");
        string result=w.Ok("drop",Name);
        Assert.Contains("A script or brief is already there: Part 54.",result);
        Assert.Contains("Production had begun: Part 55.",result);
        Assert.DoesNotContain("Free for a new plan",result);
        Assert.Equal("owner's work\n",w.Text("films/54/script.md"));
        Assert.Equal("unfinished\n",w.Text("films/55/card.md"));
    }

    [Fact]
    public void RenewUntilCheckedThenKeepTheExactPlan()
    {
        using var w=new BatchWorld();
        var first=w.Plans.Prepare([54,55],"1/1/0").Batch;
        var plan=w.InBatch(BatchPlans.Plan);
        Files.Write(plan,Plan);
        var later=new BatchPlans(w.Place(w.Now.AddDays(1)));
        var next=later.Prepare([54,55],"1/1/0").Batch;
        Assert.Equal(Plan,File.ReadAllText(plan));
        Assert.NotEqual(first.S("brief"),next.S("brief"));
        var fixedPlan=later.Check(Name);
        string page=File.ReadAllText(w.InBatch("part54.md"));
        var (again,info)=w.Plans.Prepare([54,55]);
        Assert.Null(info);
        Assert.Equal(fixedPlan.S("brief"),again.S("brief"));
        Assert.Equal(page,File.ReadAllText(w.InBatch("part54.md")));
    }

    [Fact]
    public void AReleasedNumberIsNotFreeForACheckedPlan()
    {
        using var w=new BatchWorld();
        w.Ready();
        w.Film(54);
        Assert.Contains("not free",Assert.Throws<Failure>(()=>w.Plans.Check(Name)).Message);
        Assert.Equal("planned",w.Plans.Load(Name)!.S("state"));
        Assert.Empty(w.Calls());
    }

    [Fact]
    public void ABrokenStudioStopsTheTenFilmStartBeforeAnyChat()
    {
        if (!Files.Regular(Path.Combine(Program.Home,"masters/part66.mp4"))) return;
        using var w=new BatchWorld(false);
        w.StandIns();
        w.Set("doctor.json","""
            {"ok":false,"capabilities":[{"name":"voices","ok":false,"detail":"pocket-tts is gone"}]}
            """);
        var command=w.Client("ten",BatchWorld.Ten);
        command.Environment["GIA_ROOT"]=Program.Home;
        command.Environment.Remove("SHOWRUNNER_NOW");
        var refused=BatchWorld.Call(command);
        Assert.Equal(1,refused.Code);
        Assert.Contains("pocket-tts is gone",refused.Stdout);
        Assert.Empty(w.Rows("sessions"));
        Assert.Equal("planning",w.Plans.Load(BatchWorld.Ten)!.S("state"));
    }
}
