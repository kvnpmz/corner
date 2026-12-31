using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature = "Produce and inspect a cut without losing previous work")]
public sealed class Marv67Steps : IDisposable
{
    readonly DirectoryInfo project = Directory.CreateTempSubdirectory("marv67-");
    readonly Dictionary<int, Play> plays = new();
    readonly Dictionary<(int Part, string Key), (Pose Pose, Dictionary<string,float[]> Mesh)> actors = new();

    public void Dispose()
    {
        foreach (var play in plays.Values) play.Dispose();
        project.Delete(true);
    }

    [Given("Marv and Gus in the same staged shot for Parts 66, 67, 68 and 100")]
    public void Stage()
    {
        foreach (int part in new[] { 66, 67, 68, 100 })
        {
            var ctx = new Context(Program.Home, ["--project", project.FullName]) { Episode = part };
            void Add(string file, string text) => Files.Write(Files.Inside(ctx.Film,file + ".lua"),text);
            Add("scene", """
                return {
                    version=1, ["end"]=24, actors={M={stand={0,0,25}},G={stand={.65,0,0}}},
                    cameras={close="lua"}, shots={{id="talk",at=0,camera="close",visible={"M","G"}}},
                    actions=array{}
                }
                """);
            Add("voices", "return {silent=true,lines={}}");
            if (part == 68) Add("checks", "return {cast=ordered{'M','shirt','G','shirt'}}");
            Add("set", """
                return {sets=function(m) end, light="day", camera=function(f)
                    return vec(0,1.68,1.95), spot("M.nose",f), 28
                end}
                """);
            using var lua = new FilmLua(ctx.Film, ctx.House);
            var show = Directed.Play(ctx, lua, [], checkLength:false);
            plays[part] = new Play(ctx, show);
        }
    }

    [When("the camera follows Marv and the renderer dresses both agents")]
    public void Draw()
    {
        foreach (var (part, play) in plays)
            foreach (string key in new[] { "M", "G" })
            {
                var (pose, mesh) = play.Person(key, 12);
                actors[(part, key)] = (pose, mesh.Pack());
            }
    }

    [Then("Part 67 uses the approved face and upper back with matching head marks")]
    public void Fitted()
    {
        var play = plays[67];
        var actor = play.Actor("M");
        var stock = plays[66].Actor("M");
        var a = actors[(66,"M")];
        var b = actors[(67,"M")];
        var shift = b.Pose.H - a.Pose.H;
        Assert.Equal(.022, shift.Length, 10);
        Assert.Equal(0, shift.Y, 10);
        foreach (string joint in new[] { "head","jaw" })
            Assert.True((b.Pose.P[joint] - a.Pose.P[joint] - shift).Length < 1e-10);
        var nose = b.Pose.H + b.Pose.R["head"] * new Vec(0,-.035,.123);
        Assert.True((nose - play.Show.Cameras[12].Aim).Length < 1e-10);
        Assert.True((nose - play.Crew.Spot("M.nose",12).At).Length < 1e-10);
        Assert.Equal(b.Pose.H, play.Pose("M",12).H);
        Assert.Equal(stock.Base, actor.Rest);
        var before = stock.Expression(a.Pose);
        var after = actor.Expression(b.Pose);
        Assert.Equal(9, 1055 * (after[125].Z - before[125].Z), 5);
        var straight = Figure.Create("M",66);
        straight.Base[61] = straight.Base[61] with { Z = .10177224717667203 };
        Assert.Equal(2, 1055 * (after[61].Z - straight.Expression(b.Pose)[61].Z), 5);
        Assert.Equal(8, 1055 * (before.Max(v => v.Y) - after.Max(v => v.Y)), 5);
        Assert.Equal(4, 1055 * before.Zip(after, (u,v) => u.Y - v.Y).Where((_,i) => before[i].Y < 0).Max(), 5);
        var coat = b.Pose.Coat.Zip(a.Pose.Coat, (u,v) => u-v).ToArray();
        Assert.Equal(.025, coat.Max(v => v.Z), 10);
        Assert.True(coat.All(v => Math.Abs(v.X) + Math.Abs(v.Y) < 1e-10 && v.Z >= -1e-10));
        Assert.False(a.Mesh["locks"].SequenceEqual(b.Mesh["locks"]));
        Assert.Equal(a.Mesh["eyeM"].Length, b.Mesh["eyeM"].Length);
        Assert.True(b.Mesh.Values.All(block => block.All(float.IsFinite)));
    }

    [Then("later parts keep the same Marv while Part 66 and Gus remain unchanged")]
    public void Continuity()
    {
        Assert.Equal(Figure.Create("M",66).Base, plays[66].Actor("M").Base);
        void Same(string key, int reference, int part)
        {
            var a = actors[(reference,key)];
            var b = actors[(part,key)];
            Assert.Equal(a.Pose.H, b.Pose.H);
            Assert.Equal(a.Mesh.Keys, b.Mesh.Keys);
            foreach (var (name, block) in a.Mesh) Assert.True(block.SequenceEqual(b.Mesh[name]),name);
        }
        foreach (int part in new[] { 68, 100 })
        {
            Same("M", 67, part);
            Assert.Equal(plays[67].Show.Cameras[12].Aim, plays[part].Show.Cameras[12].Aim);
        }
        foreach (int part in new[] { 67, 68, 100 }) Same("G", 66, part);
    }
}
