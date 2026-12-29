using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class EyelineTests
{
    [Theory]
    [InlineData(true, false, -74, 91.36966804309394)]
    [InlineData(true, true, 30.952706622498685, .002219310324365651)]
    [InlineData(false, false, 30.952706622498685, .002219310324365651)]
    [InlineData(false, true, 30.952706622498685, .002219310324365651)]
    public void ATargetThatCrossedBehindCanAffectALaterLook(bool behind, bool mark, double yaw, double miss)
    {
        var scene = JsonNode.Parse("""
            {
              "version":1, "end":240,
              "actors":{"M":{"stand":[0,0,0]},"C":{"stand":[-1,1,90]}},
              "cameras":{"one":[0,1.4,3,0,1,0,40]},
              "shots":[{"id":"wait","at":0,"camera":"one","visible":["M"]},
                       {"id":"meet","at":165,"camera":"one","visible":["M","C"]}],
              "actions":[["cross","C","walk",150,{"via":[],"to":[1,1],"face":-90,"over":140}],
                         ["see","M","look",180,{"to":"C"}]]
            }
            """).Obj();
        var cues = scene.A("actions");
        if (behind) cues[0]![4]!["via"] = JsonNode.Parse("[[-1,-1],[1,-1]]");
        var fixedEyes = new Vec(.7932587322278697,1.709248018581455,1);
        if (mark) cues[1]![4]!["to"] = new JsonArray(fixedEyes.X,fixedEyes.Y,fixedEyes.Z);
        var film = BusinessFilm.Play(scene);
        var observer = film.Crew.Pose("M",225);
        var visitor = film.Crew.Pose("C",225);
        var eyes = visitor.H + visitor.R["head"] * Acting.Eyes;
        Assert.True((eyes-fixedEyes).Length < 1e-10);
        var target = eyes - observer.H - observer.R["head"] * Acting.Eyes;
        var ray = observer.R["head"] * Acting.Direction(observer.Gaze,observer.Look);
        double angle = Model.Deg(Math.Acos(Math.Clamp(ray.Dot(target)/target.Length,-1,1)));
        Assert.Equal(yaw,film.Column("yaw")[225],9);
        Assert.Equal(miss,angle,6);
        if (Environment.GetEnvironmentVariable("GIA_EXTENDED_VECTORS") != "1") return;
        var cases = Files.Load(Path.Combine(Program.Home,".golden","Scene","around.json")).Arr();
        var item = cases[(behind ? 0 : 2) + (mark ? 1 : 0)].Obj();
        Assert.True(JsonNode.DeepEquals(scene,item["source"]));
        Assert.Equal(item.A("columns").Strings(),film.Animation.Columns);
        foreach (string actor in new[] {"M","C"})
        {
            var expected = item.O("animation").A(actor).Select(row=>row.Doubles()).SelectMany(row=>row).ToArray();
            var actual = film.Animation.Actors[actor].SelectMany(row=>row).ToArray();
            Assert.Equal(240*34,actual.Length);
            Assert.Equal(expected.Length,actual.Length);
            Assert.InRange(expected.Zip(actual,(a,b)=>Math.Abs(a-b)).Max(),0,1e-10);
        }
    }

    [Theory]
    [InlineData("whole",.59,-36.52190592202455,0)]
    [InlineData("turn",.59,-11.520290179143228,.03335822272474061)]
    [InlineData("turn",.54,-11.520290179143228,0)]
    public void TurningTheShoulderCanPutThePhoneOutOfReach(string manner, double z, double body, double miss)
    {
        var scene=BusinessFilm.Scene("""{"phone":{"at":[0,1.375,0],"solid":{"box":[0.077,0.153,0.012]}}}""");
        scene.O("props").O("phone").A("at")[2]=z;
        scene["actions"]=JsonNode.Parse("""
            [["read","M","hand",90,{"side":"L","to":"phone","grip":"handset","lean":false}],
             ["see","M","look",60,{"to":[-2,1.7,0.4],"manner":"whole"}]]
            """);
        scene.A("actions")[1]![4]!["manner"]=manner;
        foreach (int angle in new[]{34,56})
        {
            scene.O("cameras").A("one")[6]=angle;
            var film=BusinessFilm.Play(scene);
            Assert.Equal(body,film.Column("by")[120],9);
            int[] frames=[90,105,120,134,149];
            var gaps=frames.Select(f=>(film.Crew.Pose("M",f).P["wrist.L"]-film.Crew.Arm("M","L",f).Wrist).Length).ToArray();
            Assert.All(gaps,v=>Assert.Equal(miss,v,9));
            if (miss==0) Assert.Empty(film.Crew.Check());
            else Assert.Contains("left hand stops 33 mm short of phone",Assert.Single(film.Crew.Check()));
            if (Environment.GetEnvironmentVariable("GIA_EXTENDED_VECTORS")!="1") continue;
            var rows=Files.Load(Path.Combine(Program.Home,".golden","Scene","turn.json")).Arr();
            var expected=Assert.Single(rows.Select(Data.Obj),r=>JsonNode.DeepEquals(scene,r["source"]));
            Assert.Equal(frames,expected.A("frames").Select(f=>f.Int()).ToArray());
            Assert.Equal(expected.N("angle"),film.Column("by")[120],9);
            Assert.Equal(gaps.Length,expected.A("distances").Count);
            Assert.All(gaps.Zip(expected.A("distances").Doubles()),p=>Assert.Equal(p.Second,p.First,9));
        }
    }
}
