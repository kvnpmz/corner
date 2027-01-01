using System.Text.Json.Nodes;
using static Gia.Tests.BatchWorld;

namespace Gia.Tests;

public sealed class BatchReadingTests
{
    [Fact]
    public void MeasurementsUseTheFinishedWordsAndActualSoundEffects()
    {
        using var w=new BatchWorld(false);
        w.Film(5,"Late",seconds:57,goon:7,mix:"s.add(sound.raw(marv_pistol.SOUND))  neon_drive_bed.wav");
        var saved=w.Records.Load(5)!;
        var measured=saved.O("measured");
        Assert.Equal(57,measured.N("seconds"));
        Assert.Equal(.5,measured.N("first_word_at"));
        Assert.Equal(2,measured.I("goon_count"));
        Assert.Equal(7.4,measured.N("goon_first"),1);
        Assert.Equal("Marv",measured.O("closing_line").S("speaker"));
        Assert.True(measured.B("marv_speaks_last"));
        Assert.True(measured.B("gunshot"));
        Assert.Equal(["Neon Drive"],new BatchFilm(w.Store.Context,5).Songs());
        Assert.True(w.Records.Traits(saved).B("rhyme_is_last"));
        var line=new BatchLine(1.3,2.9,"Gus","Where did goon go?",[.0,.3,.7,1.3]);
        Assert.Equal(2.0,line.Moment(line.Text.IndexOf("goon",StringComparison.Ordinal)));
    }

    [Fact]
    public void AChangedMovieInvalidatesAnOldDescriptionAndMissingFactsRemainMissing()
    {
        using var w=new BatchWorld(false);
        w.Film(5);
        Assert.Empty(w.Records.Refresh().Undescribed);
        const string checks="history/films/part5.checks.json";
        w.Set(checks,w.Text(checks).Replace(5.ToString("x64"),new string('f',64)));
        Assert.Equal([5],w.Records.Refresh().Undescribed);
        Assert.DoesNotContain("family",w.Records.Traits(w.Records.Load(5)).Keys());
        w.Film(6,described:false);
        w.Clear("archive/part6/performance.json");
        w.Records.Refresh();
        Assert.DoesNotContain("goon_first",w.Records.Load(6)!.O("measured").Keys());
        Assert.Null(BatchLearn.Check(w.Records.Traits(w.Records.Load(6)),"goon_first <= 10"));
    }

    [Fact]
    public void EveryDescriptionMustUseTheSameVocabularyAndValidTimes()
    {
        using var w=new BatchWorld(false);
        w.Film(5,described:false);
        w.Records.Refresh();
        var input=Told("a new kind");
        input["premise_clear_at"]=300;
        input["twists"]=new JsonArray(new JsonObject {["at"]=-2,["what"]="impossible"});
        input["stray"]="other";
        var refused=Assert.Throws<Failure>(()=>w.Records.Describe(5,input,"test"));
        foreach (string fragment in new[]{"\"family\" is \"a new kind\"","premise_clear_at","twists","stray"})
            Assert.Contains(fragment,refused.Message);
        Assert.Equal("missing",w.Records.State(w.Records.Load(5)));
        Assert.Empty(w.Records.Problems(Told(),55));
        Assert.Equal("current",w.Records.State(w.Records.Describe(5,Told(),"test")));
        Assert.Null(w.Store.Load("nothing.json"));
    }

    [Fact]
    public void DescriptionKeepsTheWritersOriginalTextAndUsesOnlyMusicThatWasPlayed()
    {
        using var w=new BatchWorld(false);
        w.Cut(54,evidence:false);
        const string home="films/54/";
        w.Set(home+"out/briefs/draft.md","Gus: Why are you late?\nMarv: The first idea.\n## Timing\nMarv: Not dialogue.");
        w.Set(home+"script.md","M: I was gooning.");
        w.Set(home+"sound.lua","library/music/skyline.wav");
        w.Set(home+"out/direction.json","""
            {"inputs":{"library/music/neon_drive.wav":"a","library/music/skyline.wav":"b"}}
            """);
        var film=new BatchFilm(w.Store.Context,54);
        Assert.Equal(["Skyline"],film.Songs());
        Assert.False(film.Shot);
        w.Set(home+"out/audio/sources.json","""["library/music/neon_drive.wav","library/props/marv_pistol/sync.wav"]""");
        film=new(w.Store.Context,54);
        Assert.Equal(["Neon Drive"],film.Songs());
        Assert.True(film.Shot);
        var draft=film.CompareDraft()!;
        Assert.Equal(2,draft.I("draft_lines"));
        Assert.Equal(1,draft.I("kept_lines"));
        Assert.False(draft.B("opening_changed"));
        Assert.True(draft.B("ending_changed"));
        w.Ok("describe","54");
        string form=w.Text("Describe-54.evidence");
        Assert.Contains("Marv: The first idea.",form);
        Assert.DoesNotContain("M: I was gooning.",form);
        Assert.Contains("Neon Drive",form);
        Assert.Contains("A gunshot is heard",form);
        w.Clear(home+"out/briefs/draft.md");
        Assert.Null(new BatchFilm(w.Store.Context,54).CompareDraft());
    }

    static DateTimeOffset Train(BatchWorld w)
    {
        var at=w.Now.AddDays(-11);
        w.Film(5,"Late","A late train.");
        w.Post(5,at,"A late train");
        return at;
    }

    [Fact]
    public void WindowsChooseClosestObservationsAndFlagApproximateTimes()
    {
        using var w=new BatchWorld(false);
        var at=Train(w);
        foreach (var (hours,views) in new[]{(25,100),(35,200),(80,300),(170,700)})
            w.Capture(at.AddHours(hours),replacements:new(){[5]=Data.Object(new {views})});
        var row=BatchResults.Load(w.Store).Table[5].O("tiktok").O("at");
        var snapshots=new[]{"24 h","72 h","7 days"}.Select(k=>row.O(k)).ToArray();
        Assert.Equal([100,300,700],snapshots.Select(s=>s.I("views")));
        Assert.Equal([false,true,false],snapshots.Select(s=>s.B("approximate")));
    }

    [Fact]
    public void DistinguishANeverCollectedReadingFromOneNotYetDue()
    {
        using var w=new BatchWorld(false);
        var at=Train(w);
        w.Capture(at.AddHours(25));
        Assert.Contains("after 7 days: not that old when it was last read",w.Ok("film","5"));
        w.Capture(at.AddHours(230));
        var row=BatchResults.Load(w.Store).Table[5].O("tiktok").O("at");
        Assert.Null(row["72 h"]);
        Assert.Null(row["7 days"]);
        Assert.Contains("after 7 days: missing, nobody collected numbers around that time",w.Ok("film","5"));
    }

    [Fact]
    public void IncompleteAndRunningSitesAreIgnoredIndependently()
    {
        using var w=new BatchWorld(false);
        var at=Train(w);
        w.Capture(at.AddHours(24));
        string path=Path.Join(w.Capture(at.AddHours(40)),"status.json");
        var status=Files.Load(path).Obj();
        foreach (var (site,state) in new[]{("youtube","running"),("tiktok","incomplete")})
        {
            status.O(site)["status"]=state;
            status.O(site)["reason"]="the page did not load";
        }
        Files.Save(path,status);
        var data=BatchResults.Load(w.Store);
        Assert.Single(data.Captures,c=>c.Site=="tiktok");
        Assert.Equal(2,data.Table[5].O("instagram").A("seen").Count);
        var issues=new BatchFresh(w.Store).LastAttempt();
        Assert.Equal(new[]{"tiktok","youtube"},issues.Keys.Order());
        Assert.All(issues.Values,v=>Assert.Equal("the page did not load",v));
    }

    [Fact]
    public void MissingAndStaleResultsHaveDifferentMessages()
    {
        using var w=new BatchWorld(false);
        w.Capture(w.Now.AddDays(-3),sites:["youtube","instagram"]);
        var fresh=new BatchFresh(w.Store);
        var now=fresh.State(BatchPosts.Captures(w.Store));
        Assert.False(now.B("fresh"));
        Assert.Equal(["youtube","instagram"],now.A("stale").Strings());
        Assert.Equal(["tiktok"],now.A("missing").Strings());
        Assert.Contains("3 days ago",now.S("text"));
        Assert.Contains("no numbers from TikTok",now.S("text"));
        Assert.False(fresh.Wait(.002).B("fresh"));
        w.Capture(w.Now.AddHours(-1));
        Assert.True(fresh.Wait(1).B("fresh"));
    }
}
