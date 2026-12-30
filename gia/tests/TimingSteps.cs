using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature = "Lock dialogue and turn a scene into a timed performance")]
public sealed class TimingSteps : ActingExample
{
    int length;
    Exception? error;
    readonly List<(int Cut, int Blink)> ending = [];
    CameraRow[] lens = [];
    readonly double[] from = [0, 1, 4, 0, 1, 0, 55], to = [1, 1, 3, 0, 1, 0, 51];
    int body, prop;

    [Given(@"^a valid continuous edit whose end resolves to (\d+) frames$")]
    public void Duration(int frames)
    {
        length = frames;
        Events.Add(Data.Object(new { id = "spoken", start = 4, end = 96, speaker = "M" }));
        Scene["end"] = $"line.spoken.end+{frames-96}";
    }

    [When("the complete film is compiled or checked")]
    public void CompileLength() => error = Record.Exception(() => Resolve(true));

    [Then(@"^the duration is (accepted|rejected)$")]
    public void DurationCheck(string outcome)
    {
        if (outcome == "accepted")
        {
            Assert.Null(error);
            Assert.Equal(length, Plan.Frames);
            Assert.Equal(length, Plan.Board.A("shots")[^1].Obj().I("end"));
        }
        else Assert.Contains(length.ToString(), Assert.IsType<EditBoundsError>(error).Message);
        Scene["end"] = length;
        Assert.Equal(error?.GetType(), Record.Exception(() => Resolve(true))?.GetType());
    }

    [Given("a cut three frames before a line ends and a blink tied to that line")]
    public void Ending()
    {
        Scene["end"] = "line.stop.end+44";
        Shot("peace", "line.stop.end-3");
        Scene["actions"] = Files.Load(Path.Combine(Program.Home, "specs", "vectors", "ending.json"));
    }

    [When("the line end moves from frame 1533 to 1539")]
    public void Retime()
    {
        foreach (int delay in new[] { 0, 6 })
        {
            Events = Data.Array(new[] { new { id = "stop", start = 1460+delay, end = 1533+delay, speaker = "G" } });
            Play();
            int blink = Enumerable.Range(0, Plan.Frames).MaxBy(i => Value(i, "blink"));
            ending.Add((Plan.Board.A("shots")[1].Obj().I("start"), blink));
            Assert.Equal(1542 + delay, Enumerable.Range(0, Plan.Frames).MaxBy(i => Anim.Silent["M"][i]));
            Assert.Equal(-3, Value(Plan.Frames - 1, "bx", "G"));
        }
    }

    [Then("the cut moves from frame 1530 to 1536 and the blink shifts six frames")]
    public void Shift() => Assert.Equal(new[] { (1530, 1550), (1536, 1556) }, ending);

    [Then("equivalent compact and named directions yield the same movement")]
    public void Compact()
    {
        var first = Directed.Encode(Anim);
        Scene["actions"] = Directions.ActionRows(Cues);
        Assert.Equal(first, Directed.Encode(Play()));
    }

    [Given(@"^a scene with (a circular timing reference|a missing timing target|a first shot after frame zero|an invalid camera)$")]
    public void Defect(string defect)
    {
        switch (defect)
        {
            case "a circular timing reference": Shot("close", "shot.open.end"); break;
            case "a missing timing target": Shot("close", "line.unknown.end"); break;
            case "a first shot after frame zero": Shots[0]!["at"] = 1; break;
            case "an invalid camera": Cameras.A("main")[6] = 180; break;
        }
    }

    [When("its direction is checked")]
    public void Check() => error = Record.Exception(() => Directions.CameraFrames(Resolve()));

    [Then("it fails with a location or cue to repair")]
    public void Hint()
    {
        var message = Assert.IsAssignableFrom<Failure>(error).Message;
        Assert.Matches("open|close|main", message);
        Assert.Matches("circular|missing|zero|lens", message);
    }

    [Given("a camera move over a shot of at least two frames")]
    public void Move() => Cameras["main"] = Data.Object(new { from, to });

    [When("the camera track is resolved")]
    public void Camera() => lens = Directions.CameraFrames(Resolve());

    [Then("the first and last pictures use the specified endpoints")]
    public void Ends()
    {
        Assert.Equal(from, lens[0].Values());
        Assert.Equal(to, lens[^1].Values());
        Assert.InRange(lens[90].Fov, 52.9, 53.1);
    }

    [Then("a single-frame shot can also be sampled")]
    public void One()
    {
        Shot("second", 1);
        Camera();
        Assert.Equal(from, lens[0].Values());
        Assert.Equal("open", lens[0].Shot);
        Assert.Equal("second", lens[1].Shot);
    }

    [Given("two gestures make nonzero contributions to the same control of one actor on one frame")]
    public void Both()
    {
        Cue("first", "M", "nod", 30);
        Cue("second", "M", "nod", 30);
    }

    [When("the later gesture has no blending instruction")]
    public void Conflict() => error = Record.Exception(() => Play());

    [Then("direction fails")]
    public void Overlap() => Assert.Contains("overlaps first", Assert.IsType<Failure>(error).Message);

    [When("the later contribution is explicitly additive")]
    public void Add()
    {
        Cues[1].Arr().Add(Data.Object(new { blend = "add" }));
        Play();
    }

    [Then("both contributions can be used")]
    public void Added() => Assert.Equal(12, Value(30, "pitch"));

    [Given("a shot with a reasoned hold tied to a moving cut")]
    public void Hold()
    {
        var vector = Vectors("scene").O("input");
        Scene = vector.O("scene");
        Events = vector.A("events");
        Assert.Equal(160, Resolve().Board.A("shots")[1].Obj().O("hold").I("start"));
    }

    [When("the scene is retimed")]
    public void Retimed()
    {
        Events[0]!["end"] = 116;
        Resolve();
    }

    [Then("the hold follows its anchors")]
    public void Anchors()
    {
        var hold = Plan.Board.A("shots")[1].Obj().O("hold");
        Assert.Equal((166, 196), (hold.I("start"), hold.I("end")));
    }

    [Then("an empty reason or a hold outside its shot is rejected")]
    public void BadHold()
    {
        var hold = Shots[1].Obj().O("hold");
        hold["why"] = "  ";
        Assert.Contains("why", Assert.Throws<Failure>(() => Resolve()).Message);
        hold["why"] = "Wait";
        hold["from"] = 105;
        Assert.Throws<EditBoundsError>(() => Resolve());
    }

    [Given(@"^line all says ""Well, that is all that I did\."" starting at sample 32000$")]
    public void All() => Events = Vectors("word-cues").O("input").A("events");

    [Given(@"^the second ""that"" starts one second into the take$")]
    public void That() => Events[0].Obj().A("words")[4] = 1;

    [When(@"^a nod is timed at (word\.all\..+)$")]
    public void AtWord(string anchor)
    {
        Cue("nod", "M", "nod", anchor);
        error = Record.Exception(() => Resolve());
    }

    [Then(@"^the result is (a peak on frame \d+|a request to choose that\.1 or that\.2|a refusal identifying the possible words)$")]
    public void Outcome(string outcome)
    {
        if (outcome.StartsWith("a peak", StringComparison.Ordinal))
        {
            Assert.Null(error);
            Assert.Equal(int.Parse(outcome.Split()[^1]), Plan.Beats.O("nod").I("peak"));
        }
        else
        {
            var message = Assert.IsType<Failure>(error).Message;
            Assert.Contains(outcome.StartsWith("a request", StringComparison.Ordinal) ? "that.1 or that.2" : "well that.1 is all that.2 i did", message);
        }
    }

    [Given(@"^the moment pop is frame 50 and the look named see peaks at moment\.pop$")]
    public void Pop()
    {
        Scene["moments"] = Data.Object(new { pop = 50 });
        Cue("see", "M", "look", "moment.pop", new { to = "G" });
        Resolve();
    }

    [When(@"^body motion uses cue\.see\.peak for that look and a prop uses moment\.pop\+5$")]
    public void Shared()
    {
        string folder = Directory.CreateTempSubdirectory("moments-").FullName;
        try
        {
            Files.Write(Path.Combine(folder, "scene.lua"), "return {base=function() return when('cue.see.peak') end,prop=function() return when('moment.pop+5') end}");
            using var lua = new FilmLua(folder, Path.Combine(Program.Home, "house"));
            _ = new FilmHooks(lua, Plan);
            body = lua.Call("scene", "base").Int();
            prop = lua.Call("scene", "prop").Int();
        }
        finally { Directory.Delete(folder, true); }
    }

    [Then("the body change begins at frame 50 and the prop uses frame 55 as its reference")]
    public void Common() => Assert.Equal((50,55), (body, prop));

    [Then("a reference to an undeclared moment is refused")]
    public void Missing() => Assert.Throws<Failure>(() => Directions.When(Plan, "moment.none"));

    [Given("a nod peaks on frame 30 with until set to a line starting on frame 66")]
    public void Until()
    {
        Events.Add(Data.Object(new { id = "what", start = 66, end = 96, speaker = "G" }));
        Cue("yes", "M", "nod", 30, new { until = "line.what.start" });
    }

    [When("the performance is sampled")]
    [When("it plays over the base performance")]
    public void Sample() => Play();

    [Then("the nod is still at its peak on frame 66 and has returned to rest on frame 74")]
    public void Release() => Assert.Equal((6d, 6d, 0d), (Value(30,"pitch"), Value(66,"pitch"), Value(74,"pitch")));

    [Then("giving the nod both hold and until is refused")]
    public void TwoHolds()
    {
        Cues[0].Arr()[4]!["hold"] = 3;
        Assert.Contains("until", Assert.Throws<Failure>(() => Resolve()).Message);
    }

    [Given("a default bend peaking at frame 45 with a six-frame hold")]
    public void Bend() => Cue("pick", "M", "bend", 45, new { hold = 6 });

    [Then(@"^the torso is bent by 38 degrees and height drops by 0\.1 metres at frames 45 and 51$")]
    public void Bent()
    {
        foreach (int f in new[] { 45, 51 }) Assert.Equal((38d, -.1), (Value(f, "bx"), Value(f, "y")));
    }

    [Then("other channels are unchanged and the bend subsides")]
    public void Rest()
    {
        foreach (var channel in Anim.Columns.Except(["bx","y"])) Assert.All(Anim.Actors["M"], row => Assert.Equal(0, row[Anim.Slots[channel]]));
        Assert.All(Anim.Row("M", 71), n => Assert.Equal(0,n));
    }

    [Then("a conflicting unblended lean is refused")]
    public void NoLean()
    {
        Cue("extra", "M", "lean", 48);
        Assert.Contains("overlaps pick", Assert.Throws<Failure>(() => Play()).Message);
    }

    [Given("a word begins on frame 12 and a gesture peaks on frame 32")]
    public void Word()
    {
        Events.Add(Data.Object(new { id = "four", speaker = "M", text = "He was punctual.", start = 0, end = 16, startSample = 0, words = new double[] {0, .15, .4} }));
        Cue("dip", "M", "nod", 32);
        Shot("other", 62, "reverse");
        Cameras["reverse"] = Data.Array(from);
    }

    void CameraSpan(object options)
    {
        Cameras["main"] = Data.Object(new { from, to }).Merge(Data.Object(options));
        Camera();
    }

    [When("a camera moves from that word until that peak")]
    public void Span() => CameraSpan(new { at = "word.four.punctual", until = "cue.dip.peak" });

    [Then("the first lens holds through frame 12 and the final lens holds from frame 32")]
    public void Held()
    {
        Assert.All(lens[..13], r => Assert.Equal(from,r.Values()));
        Assert.All(lens[32..62], r => Assert.Equal(to,r.Values()));
        Assert.Equal(53, lens[22].Fov, 12);
        Assert.Equal(54.375, lens[17].Fov, 12);
    }

    [Then("either endpoint can be replaced by a duration of 20 frames")]
    public void DurationAlternative()
    {
        CameraSpan(new { at = "word.four.punctual", over = 20 });
        Held();
        CameraSpan(new { until = "cue.dip.peak", over = 20 });
        Held();
        CameraSpan(new { at = 12, until = 32, curve = "linear" });
        Assert.Equal(54, lens[17].Fov, 12);
    }

    [Then("a reversed, empty or out-of-shot move is refused")]
    public void Outside()
    {
        foreach (object options in new object[] { new { at = 25, until = 20 }, new { at = 1, until = 1 }, new { at = 0, over = 0 },
            new { at = 20, until = 50, over = 30 }, new { at = 30, over = 32 }, new { until = "word.four.missing" } })
            Assert.ThrowsAny<Failure>(() => CameraSpan(options));
    }
}
