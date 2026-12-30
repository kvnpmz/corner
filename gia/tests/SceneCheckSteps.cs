using Reqnroll;
using System.Text.Json.Nodes;

namespace Gia.Tests;

[Binding]
[Scope(Feature = "Check the real edit, invented variations and authored constraints")]
public sealed class SceneCheckSteps : IDisposable
{
    private SceneTrialFilm? film;
    private JsonArray? original;
    private Func<Exception?>? probe;
    private string message = "";
    private Exception? problem;
    private (int,byte[])[]? queue;
    private JsonObject? cup;
    private BusinessFilm? reaching, walk;
    private List<string>? missed;

    public void Dispose() => film?.Dispose();

    [Given("a valid film near its upper length limit")]
    public void Limit()
    {
        film = new SceneTrialFilm(1800,true);
        original = film.Events.DeepClone().Arr();
        VideoCheck.ValidateBoard(film.Show.Plan.Board,film.Events);
    }

    [When("a trial lengthens a take beyond the allowed edit")]
    public void Delay() => film!.Timeline.Gap(film.Board,VideoCheck.ResizeLine(film.Events,1,1));

    [Then("the hypothetical edit can be counted as unfit")]
    public void Unfit()
    {
        Assert.Equal(1,film!.Timeline.Unfit);
        Assert.Equal(0,film.Timeline.Variations);
    }

    [Then("the real schedule is unchanged")]
    public void Same()
    {
        Assert.True(JsonNode.DeepEquals(original,film!.Events));
        Assert.Equal(1800,film.Board(film.Events).I("frames"));
    }

    [Then("an unexpected error in a trial fails the check")]
    public void Bug()
    {
        Assert.Throws<Failure>(() => film!.Timeline.Gap(_ => throw new Failure("broken resolver"),film.Events));
        Assert.Throws<EditBoundsError>(() => film!.Timeline.Gap(_ => throw new EditBoundsError("bad cut"),film.Events));
    }

    [Given(@"^(.+) in a scene under test$")]
    public void Damage(string fault)
    {
        film = new SceneTrialFilm();
        var show = film.Show;
        var animation = show.Animation;
        var trial = film.Timeline;
        switch (fault)
        {
            case "a missing gesture peak":
                double[] Changed(string k,int f) => f == 50 ? animation.Actors[k][f] : animation.Row(k,f);
                probe = () => Record.Exception(() => trial.Frames(film.Probe(),film.Play,Changed));
                message = "wrong rig input at frame 50";
                break;
            case "a damaged speech curve":
                animation.Actors["G"][1][animation.Slots["fric"]] += .2;
                probe = () => Record.Exception(() => trial.Playback(film.Probe(),film.Play,null));
                message = "recorded mouth";
                break;
            case "invalid camera data":
                show.Cameras[0] = show.Cameras[0] with { Fov=33 };
                probe = () => Record.Exception(() => trial.Frames(film.Probe(),film.Play,animation.Row));
                message = "camera or shot";
                break;
            case "invalid geometry":
                var bad = film.Play.Prepare(0);
                bad.Layers[0] = new(new() { ["bad"]=[float.NaN] });
                probe = () => Record.Exception(() => SceneChecks.Geometry(bad));
                message = "nonfinite geometry";
                break;
            case "a clipped mix":
                film.Pcm(16,100,1,32767);
                probe = () => Record.Exception(() => SceneChecks.CheckMix(film.Mix,1));
                message = "sample 100 channel 1";
                break;
            case "a mix of the wrong length":
                Wave.WriteFloat(film.Mix,new float[1599*2]);
                probe = () => Record.Exception(() => SceneChecks.CheckMix(film.Mix,1));
                message = "48 kHz stereo";
                break;
            default:
                throw new ArgumentException(fault);
        }
    }

    [When("the relevant frame or track is examined")]
    public void Inspect() => problem = probe!();

    [Then("the scene check fails")]
    public void FailureFound()
    {
        Assert.Contains(message,Assert.IsAssignableFrom<Failure>(problem).Message);
        if (message == "wrong rig input at frame 50")
            Assert.Equal(50,Files.Load(film!.Cases).Obj().I("direct.frame"));
    }

    private static byte[] Image(int f) => Enumerable.Repeat((byte)f,180*320*3).ToArray();

    [Given("the same prepared scene and rendering environment")]
    public void Prepared() => queue = Enumerable.Range(1,4).Select(f => (f,Image(f))).ToArray();

    [When("a probe revisits frames after seeking elsewhere")]
    public void Seek()
    {
        List<int> order = [];
        SceneChecks.CompareReadbacks(1,5,queue!,f => { order.Add(f); return Image(f); });
        Assert.Equal([4,3,2,1],order);
        Assert.True(PoseChecks.Repeat(5,f => ("frame"+f,Image(f))).B("exact"));
    }

    [Then("a reordered answer, changed repeat picture or changed input fails the probe")]
    public void Detect()
    {
        Assert.Throws<Failure>(() => SceneChecks.CompareReadbacks(1,5,queue!.Reverse().ToArray(),Image));
        foreach (int wrong in new[] { 2,64 })
        {
            queue![0] = (1,Image(wrong));
            Assert.Throws<Failure>(() => SceneChecks.CompareReadbacks(1,5,queue,Image));
        }
        int i = 0;
        Assert.Throws<Failure>(() => PoseChecks.Repeat(5,f => ("frame"+f,Image(i++))));
        Assert.Throws<Failure>(() => PoseChecks.Repeat(5,f => ("change"+i++,Image(f))));
    }

    [Given("a reachable walk and an actor reaching for a cup")]
    public void Reach()
    {
        cup = BusinessFilm.Cup(.2);
        cup.A("actions").Add(JsonNode.Parse("""["take","M","hand",40,{"side":"R","to":"cup","grip":"rim","until":90}]"""));
        reaching = BusinessFilm.Play(cup);
        var moving = BusinessFilm.Scene("{}");
        moving.A("actions").Add(JsonNode.Parse("""["go","M","walk",110,{"to":[0,2]}]"""));
        walk = BusinessFilm.Play(moving);
    }

    [When("leaning is disabled and the cup is moved too far away")]
    public void Miss()
    {
        var far = cup!.DeepClone().Obj();
        far.A("actions")[0].Arr()[4].Obj()["lean"] = false;
        far.O("props").O("cup").A("at")[2] = .42;
        missed = BusinessFilm.Play(far).Crew.Check();
    }

    [Then("the check reports the cue, hand and distance short of the target")]
    public void Explain() => Assert.Matches(@"take: M's right hand stops [1-9][0-9]* mm short of cup",Assert.Single(missed!));

    [Then("a reachable pose and completed steps can pass")]
    public void Lands()
    {
        Assert.NotEmpty(walk!.Crew.Ground.Spans["M"]);
        Assert.Empty(walk.Crew.Check());
        Assert.Empty(reaching!.Crew.Check(.001));
    }
}
