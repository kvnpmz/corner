using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature = "Check the real edit, invented variations and authored constraints")]
public sealed class ScreeningSteps : IDisposable
{
    readonly DirectoryInfo folder = Directory.CreateTempSubdirectory("screen-");
    Context ctx = null!;
    Play play = null!;
    Failure? gaze, projection;
    string[] warnings = [];
    JsonObject[] rows = [];
    bool drew;

    public void Dispose()
    {
        play?.Dispose();
        folder.Delete(true);
    }

    internal static Play Film(Context ctx, string scene, string? checks = null)
    {
        Directory.CreateDirectory(ctx.Film);
        if (checks != null) Files.Write(Files.Inside(ctx.Film,"checks.lua"),checks);
        var plan = Directions.Resolve(JsonNode.Parse(scene).Obj(),[],SceneSetup.ReadHouse(ctx.House),checkLength:false);
        var art = Animation.Silence(plan);
        var animation = Directions.Animate(plan,art);
        var cameras = Enumerable.Repeat(new CameraRow("all",new(0,1.4,3),new(0,1,0),40),plan.Frames).ToArray();
        return new(ctx,new Performance(plan,animation,art,cameras,[]));
    }

    [Given("a requested sightline and a visible principal face")]
    public void Principal()
    {
        ctx = new Context(Program.Home,["--project",folder.FullName]) { Episode=56 };
        play = Film(ctx,"""
            {"version":1,"end":12,"actors":{"G":{"stand":[0,0,0]}},"cameras":{"one":[0,1.4,3,0,1,0,40]},
             "shots":[{"id":"rail","at":0,"camera":"one","visible":["G"]}],"actions":[]}
            ""","""
            return {
              sights={{"G",{1,1,0},{1},13}},
              landmarks=function(key,p)
                return {centre={0,1,0},ray={0,0,1},eyes={{-.1,1,0},{.1,1,0}},mouth={0,.93,0},talk=.1,blink=0}
              end
            }
            """);
    }

    [When("the scene is examined early")]
    public void Early()
    {
        IEnumerable<(int,byte[])> Draw(int[] frames)
        {
            drew = true;
            foreach (int f in frames) yield return (f,new byte[720*1280*3]);
        }
        string[] Check() => Screening.Early(play,new([],[]),Draw);
        gaze = Assert.Throws<Failure>(() => Check());
        var cameras = play.Show.Cameras;
        var lens = cameras[0];
        play.Checks.A("sights")[0].Arr()[1] = new JsonArray(0,1,1);
        Array.Fill(cameras,new CameraRow("rail",new(0,1,3),new(0,-10,3.1),30));
        projection = Assert.Throws<Failure>(() => Check());
        Assert.False(drew);
        Array.Fill(cameras,lens);
        warnings = Check();
    }

    [Then("a failed gaze or required projection fails the check")]
    public void Geometry()
    {
        Assert.Contains("sightline error 90.00",gaze?.Message);
        Assert.Contains("rail: G's eyes outside the picture on frames 0 to 11",projection?.Message);
    }

    [Then("a suspect sampled eye colour calls for review")]
    public void Risk()
    {
        Assert.True(drew);
        var warning = Assert.Single(warnings);
        Assert.StartsWith("G's eyes in rail: encoded risk,",warning);
        Assert.EndsWith("See gia direct 56 rehearse 0,5,11",warning);
    }

    [Given("a visible actor looks at a person, a prop spot or a mark")]
    public void Looks()
    {
        ctx = new Context(Program.Home,["--project",folder.FullName]) { Episode=56 };
        play = Film(ctx,"""
            {"version":1,"end":150,"actors":{"M":{"sit":[0,-0.75,0]},"C":{"sit":[0,0.75,180]}},
             "cameras":{"one":[0,1.4,3,0,1,0,40]},"shots":[{"id":"all","at":0,"camera":"one","visible":["M","C"]}],
             "surfaces":{"table":[0,0,1.4,0.9,0.75]},
             "props":{"cup":{"at":[0,0.75,-0.1],"solid":{"cylinder":[0.04,0.1]},"spots":{"rim":[0,0.1,0]}}},
             "marks":{"sign":[1,1.5,1]},
             "actions":[["see","M","look",10,{"to":"C"}],["cup","C","look",10,{"to":"cup.rim"}],
                        ["sign","M","look",80,{"to":"sign"}],["off","C","look",80,{"to":"M","miss":[30,0]}]]}
            """);
        play.Checks["sights"] = JsonNode.Parse("""[["M",[0,0,-9],[5],1]]""");
    }

    FaceMarks Face(string actor,int f)
    {
        var pose = play.Pose(actor,f);
        Vec centre = pose.H+pose.R["head"]*Acting.Eyes;
        return Eyes.Landmarks(play.Actor(actor),pose) with { Centre=centre };
    }

    [When("the film is screened")]
    public void Screen() => rows = Screening.Aims(play,Face).Select(Data.Obj).ToArray();

    [Then("settled looks contribute samples against the intended targets")]
    public void Targets()
    {
        Assert.Equal(["C","cup.rim","sign"],rows.Skip(1).Select(r => r.S("at")).Distinct().Order().ToArray());
        Assert.All(rows.Skip(1),row => Assert.InRange(row.N("angle"),0,.9999999));
        Assert.Equal(new Vec(0,.85,-.1),Vec.From(rows.First(s => s.S("at") == "cup.rim")["target"]));
    }

    [Then("a deliberate miss is excluded and a 20 degree cheat raises the limit to 28 degrees")]
    public void Allowed()
    {
        Assert.DoesNotContain(rows,s => s.S("actor") == "C" && s.S("at") == "M");
        play.Show.Plan.Beats.O("sign").O("look")["cheat"] = 20;
        var revised = Screening.Aims(play,Face).Select(Data.Obj).Where(s => s.S("at") == "sign").ToArray();
        Assert.NotEmpty(revised);
        Assert.All(revised,s => Assert.Equal(28,s.N("limit")));
    }

    [Then("hidden shots or eyes outside the picture suppress automatic samples")]
    public void Hidden()
    {
        play.Checks["hidden"] = Data.Object(new {all="Seen through her own eyes"});
        Assert.Equal("a fixed point",Assert.Single(Screening.Aims(play,Face)).Obj().S("at"));
        play.Checks.Remove("hidden");
        Array.Fill(play.Show.Cameras,new CameraRow("all",new(0,1,1.5),new(0,.4,0),30));
        Assert.Equal("a fixed point",Assert.Single(Screening.Aims(play,Face)).Obj().S("at"));
    }

    [Then("an explicit sightline still contributes its declared frames")]
    public void Explicit()
    {
        Assert.Equal("a fixed point",rows[0].S("at"));
        Assert.Equal(5,rows[0].I("frame"));
        Assert.True(rows[0].N("angle") > 90);
    }
}
