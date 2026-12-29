using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

public sealed partial class ActingSteps
{
    double[] smiles = [];
    double[] accented = [];
    string diagnostic = "";
    string problem = "";
    Exception? failure;

    [Given("warmth settles on frame 20 and hurt takes over at 60 until 90 with a ten-frame transition")]
    public void TwoMoods()
    {
        Standing();
        Cue("warm","M","feel",20,new { mood = "warm", over = 10 });
        Cue("hurt","M","feel",60,new { mood = "hurt", over = 10, until = 90 });
    }

    [When("the filmmaker examines the smile on frames 50, 90 and 101")]
    public void Examine()
    {
        Play();
        smiles = new[] { 9,20,50,60,90,101,149 }.Select(f => Math.Round(Value(f,"smile"),6)).ToArray();
    }

    [Then("it expresses warmth, hurt and warmth in that order")]
    public void HandBack() => Assert.Equal(new double[] { 0,.95,.95,-1.05,-1.05,.95,.95 },smiles);

    [Then("mood strength scales the preset while explicit channel values override it")]
    public void CustomMood()
    {
        Cues.Clear();
        Scene["moods"] = Data.Object(new { smug = new { smile = .4, brow = -.2 } });
        Cue("smug","M","feel",20,new { mood = "smug", strength = .5, values = new { pitch = 7 } });
        Play();
        Assert.Equal(new double[] { .2,-.1,7 }, new[] { "smile","brow","pitch" }.Select(c => Math.Round(Value(60,c)-Value(0,c),6)));
    }

    [Then("a head tilt keeps its meaning at different body headings")]
    public void Tilt()
    {
        Cues.Clear();
        Cue("odd","M","feel",20,new { values = new { tilt = 10 } });
        foreach (int heading in new[] { 0,90,200 })
        {
            Actors["M"] = Data.Object(new { stand = new[] {0,0,heading} });
            PerformScene();
            var first = crew.Pose("M",0).R["head"];
            var last = crew.Pose("M",60).R["head"];
            Assert.Equal(10,Model.Deg(Math.Acos(((first.T * last).Trace - 1)/2)),3);
            Assert.Equal(1, first.Col(2).Dot(last.Col(2)),6);
        }
    }

    [Given("a lively idle, an accented syllable and two consecutive holds spanning a cut")]
    public void Accent()
    {
        Standing();
        Actors.O("M")["idle"] = "lively";
        Scene["end"] = 600;
        Events.Add(Data.Object(new { id = "hey", speaker = "M", start = 40, end = 100 }));
        Shot("held",200);
        Shot("after",300);
        Shots[0]!["hold"] = Data.Object(new { why = "he waits", from = 100, to = 200 });
        Shots[1]!["hold"] = "he still waits";
        accented = [.3,.6,.9,1,.9,.6,.3];
    }

    [When("the same performance is built twice")]
    public void Twice()
    {
        void Loud(Dictionary<string, double[][]> art)
        {
            for (int i = 0; i < accented.Length; i++) art["M"][70+i][0] = accented[i];
        }
        before = Play(Loud);
        Play(Loud);
    }

    [Then("both tracks agree and a speaking nod follows the vocal accent")]
    public void Nod()
    {
        Assert.Equal(Directed.Encode(before),Directed.Encode(Anim));
        var plain = Directions.Animate(Plan,Animation.Silence(Plan));
        var change = Column(Anim,"pitch").Zip(Column(plain,"pitch"),(x,y) => x-y).ToArray();
        Assert.Equal(73,System.Array.IndexOf(change,change.Max()));
        Assert.True(change[73] > 3);
    }

    [Then("automatic blinks stay clear of the cut")]
    public void Clear()
    {
        var lids = Column(Anim,"blink");
        Assert.True(lids.Max() > .5);
        foreach (int f in new[] { 0,1,2,198,199,200,201,202,298,299,300,301,302 })
            Assert.True(lids[f] < .1);
    }

    [Then("idle motion stays quiet through the joined holds")]
    public void Still()
    {
        foreach (var channel in new[] { "bx","yaw","blink" }) Assert.InRange(Span(Column(Anim,channel)[108..292]),0,1e-9);
        Assert.True(Span(Column(Anim,"yaw")[310..]) > 1);
    }

    [Given("two actors with lively idles")]
    public void BothLively()
    {
        Seated();
        Scene["end"] = 300;
        foreach (var (_, actor) in Actors) actor!["idle"] = "lively";
        before = Play();
    }

    [When("one has a temporary mood with life set to zero")]
    public void Stiff()
    {
        Cue("stiff","M","feel",60,new { mood = "neutral", life = 0, until = 240 });
        Play();
    }

    [Then(@"^that actor's idle subsides and later resumes$")]
    public void Freeze()
    {
        foreach (var name in new[] { "bx","yaw","blink" }) Assert.InRange(Span(Column(Anim,name)[62..238]),0,1e-9);
        Assert.True(Span(Column(Anim,"bx")[260..]) > 0);
        for (int f = 260; f < 300; f++) Assert.Equal(Column(before,"bx")[f], Value(f,"bx"), 9);
    }

    [Then(@"^the other actor's movement is unchanged$")]
    public void Partner() => Assert.Equal(Directed.Encode(before.Actors["C"]),Directed.Encode(Anim.Actors["C"]));

    [Then("a life value of two is refused")]
    public void Limit()
    {
        Cues[0].Arr()[4]!["life"] = 2;
        Assert.Matches("stiff.*life", Assert.Throws<Failure>(() => Play()).Message);
    }

    [Given("an episode computes the position of a dial from a case moved by the scene")]
    public void Dial()
    {
        Standing();
        Scene["props"] = JsonNode.Parse("""{"case":{"at":[0,1,0.4]},"dial":"lua"}""");
        Cue("lift","case","move",60,new { to = new double[] {0,1.2,.4}, over = 20 });
        Cue("turn","M","hand",30,new { side = "R", to = "dial", grip = "tap" });
    }

    [When("a hand touches the dial and the case rises")]
    public void Rise()
    {
        string folder = Directory.CreateTempSubdirectory("ride-").FullName;
        try
        {
            Files.Write(Path.Combine(folder,"scene.lua"), """
                return {prop = function(name, f)
                    local origin, turn = prop_at("case", f)
                    return origin + turn * vec(0, .1, .02), turn
                end}
                """);
            using var lua = new FilmLua(folder, Path.Combine(Program.Home,"house"));
            var hooks = new FilmHooks(lua, Resolve());
            diagnostic = Assert.Throws<InvalidDataException>(() => hooks.Prop("dial",0)).Message;
            Anim = Directions.Animate(Plan,Animation.Silence(Plan),hooks);
            crew = Performance.Playback(Plan,Anim,hooks);
            dialHeights = new[] {30,100}.Select(f => Math.Round(crew.Prop("dial",f).At.Y,6)).ToArray();
            missed = crew.Check();
        }
        finally { Directory.Delete(folder,true); }
    }

    double[] dialHeights = [];
    List<string> missed = [];

    [Then("the dial follows the case and the hand can track the computed target")]
    public void Track()
    {
        Assert.Equal(new[] { 1.1,1.3 },dialHeights);
        Assert.Empty(missed);
    }

    [Then("requesting the loaded crew before an edit is available gives a diagnostic")]
    public void Early() => Assert.Contains("still being put together", diagnostic);

    [Given(@"^a scene contains (.+)$")]
    public void Mistake(string mistake)
    {
        Seated();
        switch (mistake)
        {
            case "a look at an unknown actor": Cue("see","M","look",9,new { to="X" }); problem="see.*name one of"; break;
            case "an actor looking at itself by name": Cue("see","M","look",9,new { to="M" }); problem="see.*someone else"; break;
            case "an unknown manner or mood":
                Cue("sad","M","feel",9,new { mood = "blue" });
                Assert.Matches("sad.*choose a mood", Assert.Throws<Failure>(() => Resolve()).Message);
                Cues.Clear();
                Cue("see","M","look",9,new { to="C", manner="odd" }); problem="see.*choose a manner"; break;
            case "a hand with no side": Cue("take","M","hand",9,new { to="cup" }); problem="take.*name the hand"; break;
            case "an unknown grip": Cue("take","M","hand",9,new { side="R", to="cup", grip="odd" }); problem="take.*choose a grip"; break;
            case "a hand with neither target nor pose": Cue("take","M","hand",9,new { side="R" }); problem="take.*hand goes"; break;
            case "a move whose subject is an actor": Cue("push","M","move",30,new { to = new[] {0,1,0} }); problem="push.*move one"; break;
            case "a move with no destination or change": Cue("push","cup","move",30); problem="push.*where it goes"; break;
            case "a walk with no starting position":
                Stage(new { M = new { } });
                Cue("go","M","walk",60,new { to = new[] {1,1} }); problem="go.*place to walk"; break;
            case "an unknown gait":
                Standing();
                Cue("go","M","walk",60,new { to = new[] {1,1}, gait="odd" }); problem="go.*choose a gait"; break;
            case "a prop with no starting location": Scene.O("props").O("cup").Remove("at"); problem="cup.*where it starts"; break;
            case "a front carry with no solid or spot":
                Standing();
                Scene.O("props")["box"] = Data.Object(new { at="M.front" }); problem="box.*give it a solid"; break;
            case "a standing pose with a seat height":
                Standing();
                Actors.O("M")["seat"] = .4; problem="M.*height of a chair"; break;
            default: throw new InvalidOperationException(mistake);
        }
    }

    [When("the filmmaker checks the direction")]
    public void Check() => failure = Record.Exception(() => Resolve());

    [Then("the error identifies the affected cue, actor or prop and gives a repair")]
    public void Problem() => Assert.Matches(problem,Assert.IsAssignableFrom<Failure>(failure).Message);

    [Given("a look peaks on frame 2 and needs four frames of lead")]
    public void Soon()
    {
        Standing();
        Scene["end"] = 150;
        Cue("face","M","look",2,new { to = new[] {1,1,2} });
    }

    [When("a nod is tied to the start of that look plus 30 frames")]
    public void Bind()
    {
        Cue("yes","M","nod","cue.face.start+30");
        Scene["moments"] = Data.Object(new { cut = "cue.face.start+30" });
        Shot("next","moment.cut+1");
        Shots[1]!["visible"] = new JsonArray("M");
        Resolve();
    }

    [Then("the edit, hooks, saved beats and scene checker agree on frame 30")]
    public void Bound()
    {
        Assert.Equal(30,Plan.Beats.O("yes").I("peak"));
        Assert.Equal(31,Plan.Board.A("shots")[1].Obj().I("start"));
        Assert.Equal(30,Directions.When(Plan,"cue.face.start+30"));
        var saved = Plan with { Board = JsonNode.Parse(Directed.Encode(Plan.Board)).Obj(), Beats = JsonNode.Parse(Directed.Encode(Plan.Beats)).Obj() };
        Assert.Equal(30,Directions.When(saved,"cue.face.start+30"));
        Timeline.Anchors(saved);
        saved.Beats.O("yes")["peak"] = 31;
        Assert.Contains("expected frame 30", Assert.Throws<Failure>(() => Timeline.Anchors(saved)).Message);
    }

    [Then("the look still uses four frames of preparation")]
    public void Preparation()
    {
        Assert.Equal(-4,Plan.Specs.O("face").I("begin"));
        Assert.Equal(0,Plan.Beats.O("face").I("start"));
    }

    [Then("a look peaking on the last picture has the film length as its exclusive end")]
    public void Last()
    {
        Cues[0].Arr()[3] = 149;
        Cues[1].Arr()[3] = "cue.face.end-30";
        Scene.O("moments")["cut"] = "cue.face.end-30";
        Resolve();
        Assert.Equal(150,Plan.Beats.O("face").I("end"));
        Assert.Equal(120,Plan.Beats.O("yes").I("peak"));
        Timeline.Anchors(Plan);
        Cues[0].Arr()[3] = 131;
        Scene["end"] = "cue.face.end+2";
        Assert.Equal(152,Resolve().Frames);
        Scene["end"] = "cue.face.end-1";
        Assert.Contains("fit", Assert.ThrowsAny<Failure>(() => Resolve()).Message);
    }
}
