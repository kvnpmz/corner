using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature = "A second hearing can clear a line without rewriting the script")]
public sealed class HearingSteps
{
    sealed class Listener(string original, string retry) : IListener
    {
        public string Backend => "test";
        public int Retries;
        public Transcript Hear(float[] samples)
        {
            if (samples.Length == 6000 || samples.Length == 1600) return new(original,[]);
            Assert.Equal(1600+19200,samples.Length);
            Assert.True(samples.AsSpan(0,9600).IndexOfAnyExcept(0f) < 0);
            Assert.True(samples.AsSpan(11200).IndexOfAnyExcept(0f) < 0);
            Retries++;
            return new(retry,[]);
        }
        public void Dispose() { }
    }

    readonly JsonObject row = Data.Object(new { id = "due", startSample = 900, endSample = 2500, correlation = .99 });
    string first = "", retry = "";
    [Given(@"^the written line is ""([^""]+)""$")]
    public void Script(string line) => row["text"] = line;

    [Given("the line has poor correlation with the chosen recording")]
    public void Weak() => row["correlation"] = .65;

    [When(@"^the recording is heard as ""([^""]+)""$")]
    public void Heard(string line) => first = line;

    [When(@"^the padded line is heard as ""([^""]+)""$")]
    public void Second(string line) => retry = line;

    [Then(@"^the recording is (accepted|flagged)$")]
    public void Result(string outcome)
    {
        var report = new JsonObject { ["lines"] = new JsonArray(row) };
        using var fake = new Listener(first,retry);
        Mixer.Transcribe(report,Enumerable.Repeat(.5f,12000).ToArray(),new Recognition(fake));
        Assert.Equal(outcome == "flagged",report.A("inspect").Strings().Contains("due"));
        Assert.Equal(first,row.S("heard"));
        Assert.Equal(SpeechCheck.Match(first,row.S("text")) ? 0 : 1, fake.Retries);
    }

    [Then(@"^the displayed text stays ""([^""]+)""$")]
    public void Display(string text)
    {
        Assert.Equal(text,row.S("text"));
        var events = new JsonArray(row.DeepClone());
        var lines = Subtitles.Compose(events,[],60,new(),_ => AuditionFilm.Pause());
        Assert.Equal(text,string.Join(" ",lines.Select(c => c.Obj().S("text").Replace('\n',' '))));
    }

    [Then("both hearings remain in the report")]
    public void Answers()
    {
        Assert.Equal(first,row.S("heard"));
        Assert.Equal(retry,row.S("padded"));
        Assert.True(row.B("paddedMatch"));
        Assert.True(row.B("wordsMatch"));
    }
}

public class HearingTests
{
    [Theory]
    [InlineData("I have 9 minutes.", "I have nine minutes.",true)]
    [InlineData("45th floor","forty-fifth floor",true)]
    [InlineData("12:05.","Twelve o’ five.",true)]
    [InlineData("We need 101.","We need a hundred and one.",true)]
    [InlineData("Seven million dollars.","$7 million.",true)]
    [InlineData("He said 4 percent.","He said four percent.",true)]
    [InlineData("It's 18 percent.","It's 80 percent.",false)]
    [InlineData("You have one day.","You have 100 days.",false)]
    [InlineData("K.","Okay.",false)]
    [InlineData("Should have.","Should've.",false)]
    public void Figures(string written,string heard,bool same) => Assert.Equal(same,SpeechCheck.Match(heard,written));

    [Fact]
    public void LockCoversUnchosenAlternativesAndAuditionClips()
    {
        using var film = new AuditionFilm();
        var audition = film.Audition();
        var options = Voicebank.Options(film.Context);
        var other = audition.Bank.A("greeting")[1].Obj();
        var clip = Files.Inside(film.Context.Root,other.S("clip"));
        File.AppendAllText(clip,"bad");
        Assert.Contains("clip changed",Assert.Throws<Failure>(() => film.Lock()).Message);
        var again = film.Audition();
        Assert.Equal((1,1),(again.Measured,again.Reused));
        film.Lock();
        var data = Files.Load(options).Obj();
        data.A("greeting")[1].Obj().A("words")[0] = .3;
        Files.Save(options,data);
        Assert.Contains("stale lock",Assert.Throws<Failure>(() => film.Lock(false)).Message);
    }

    [Fact]
    public void UnusableMeasurementsCannotBeLocked()
    {
        using var film = new AuditionFilm();
        Assert.Throws<Failure>(() => Voicebank.ScriptLines("**G / repeat** Hello.\n**M / repeat** Bye."));
        var scene = Data.Object(new { actors = new { M = new { } } });
        var row = film.Voices.O("lines").O("greeting");
        row["reads"] = new JsonArray("One");
        Assert.Contains("two",Assert.Throws<Failure>(() => Voicebank.Lines(film.Context,scene,film.Voices,film.Script)).Message);
        row["reads"] = new JsonArray(Data.Object(new { tag="one" }),Data.Object(new { tag="one" }));
        film.Write();
        Assert.Contains("duplicate",Assert.Throws<Failure>(() => film.Audition()).Message);
        row["reads"] = new JsonArray("Hello there!","Hello there.");
        row["why"] = " ";
        film.Write();
        film.Audition();
        Assert.Contains("explain why",Assert.Throws<Failure>(() => film.Lock()).Message);
        Assert.False(File.Exists(Path.Combine(film.Context.Out,"approved.json")));
    }

    [Fact]
    public void CorrectPlacementAtSubframeOffsetsAndInterruptions()
    {
        var first = Data.Object(new { id="one",speaker="G",samples=1601 });
        var next = Data.Object(new { id="two",speaker="M",samples=3200 });
        var placed = Voicebank.Placed(first,Data.Object(new { sample=1599 }),[]);
        Assert.Equal((0,2,1599,3200),(placed.I("start"),placed.I("end"),placed.I("startSample"),placed.I("endSample")));
        JsonArray events = [placed];
        Assert.Throws<Failure>(() => Voicebank.Placed(next,Data.Object(new { sample=1600 }),events));
        Assert.Equal(1,Voicebank.Placed(next,Data.Object(new { sample=1600,overlap=true }),events).I("start"));
        Assert.Throws<Failure>(() => Voicebank.Placed(first,Data.Object(new { sample=1600,overlap=true }),events));
        Assert.Throws<Failure>(() => Voicebank.Placed(next,Data.Object(new { sample=1,overlap=true }),events));
        Assert.Equal(2,Voicebank.Placed(first,Data.Object(new { sample=3200 }),events).I("start"));
    }
}
