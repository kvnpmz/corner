using System.Text.Json.Nodes;
using People = System.Collections.Generic.IReadOnlyDictionary<string, (Gia.Pose Pose, Gia.Mesh Mesh)>;

namespace Gia.Tests;

internal static class ClearanceScenes
{
    internal static Mesh Box(Vec centre, Vec size)
    {
        var m = new Mesh();
        m.Box(centre, size, "ffffff");
        return m;
    }

    public static float[][] Wall => MeshChecks.Blocks(Box(Vec.Zero, Vec.One));

    public static ContactPair Grip(double depth, double allow = 0) =>
        new("M hand", MeshChecks.Blocks(Box((.55 - depth, 0, 0), new Vec(.1))), "glass", Wall, allow);

    public static ClearanceStage Pairs(int frames, Func<int, People, IEnumerable<ContactPair>> pairs) =>
        new(frames, new Dictionary<string, FigureDesign?>(), _ => [], (_, _) => throw new Failure("no cast")) { Crossings = pairs };

    sealed class Worker : IDisposable
    {
        readonly int owner = Environment.CurrentManagedThreadId;
        readonly Dictionary<string, Figure> members = new() { ["M"] = Figure.Create("M", 24), ["F"] = Figure.Create("F", 24) };
        readonly double[] row = Perform.Row(("y", .94), ("seat", 0), ("lx", .2), ("ly", .85), ("rx", -.2), ("ry", .85));

        public ClearanceStage Stage(int frames, int[] bad, bool duplicate)
        {
            var cast = members.ToDictionary(pair => pair.Key, pair => (FigureDesign?)pair.Value.Design);
            cast["P"] = null;
            (Pose Pose, Mesh Mesh) Person(string key, int frame)
            {
                Assert.Equal(owner, Environment.CurrentManagedThreadId);
                if (key == "P") return (new Pose(), new Mesh());
                var actor = members[key];
                Pose pose = Perform.Pose(row, frame);
                Mesh mesh = new();
                actor.Draw(mesh, pose, frame);
                if (bad.Contains(frame))
                {
                    if (key == "M")
                    {
                        var band = mesh.Batches[actor.Design.BandMap][0];
                        for (int i = 0; i < band.Length; i += Packed.Stride) band[i] += .004f;
                    }
                    foreach (var v in mesh.Batches[actor.Design.ShoesMap])
                        for (int i = 1; i < v.Length; i += Packed.Stride) v[i] -= .5f;
                    if (duplicate) mesh.Append("duplicate", new float[Packed.Stride * 6]);
                }
                return (pose, mesh);
            }
            return new(frames, cast, f => f % 2 == 1 ? ["M", "F"] : ["F"], Person)
            {
                Crossings = (f, _) => [Grip(f is 1 or 2 ? .003 : -.001)],
                Open = () =>
                {
                    var worker = new Worker();
                    return (worker.Stage(frames, bad, duplicate), worker);
                }
            };
        }
        public void Dispose() => Assert.Equal(owner, Environment.CurrentManagedThreadId);
    }

    internal static ClearanceStage Studio(int frames = 6, int[]? bad = null, bool duplicate = false) =>
        new Worker().Stage(frames, bad ?? [], duplicate);
}

internal sealed class ClearanceFilm : IDisposable
{
    const string Cup = """
        return {props={cup=function(m,f)
            m:lathe(O,{{0,0},{0,.04},{.1,.04},{.1,0}},"ffffff","grain",24)
        end}}
        """;
    const string Ball = """
        return {props={cup=function(m,f) m:ball({0,.1,0},.08,"ffffff","grain") end}}
        """;

    readonly string folder;
    internal Context Context { get; }

    public ClearanceFilm()
    {
        string home = BusinessFilm.Root;
        folder = Directory.CreateDirectory(Path.Combine(home, ".build", "tmp", Path.GetRandomFileName())).FullName;
        Files.Write(Path.Combine(folder, "gia.toml"), "[limits]\nmesh_workers = 1\n");
        Context = new(home, ["--project", folder]) { Episode = 31 };
        Directory.CreateDirectory(Context.Film);
        Files.Write(Path.Combine(Context.Out, "direction.json"), "{}\n");
    }

    public Play Open(JsonObject source, string set = "return {}", string checks = "return {}")
    {
        Files.Write(Path.Combine(Context.Film, "set.lua"), set);
        Files.Write(Path.Combine(Context.Film, "checks.lua"), checks);
        var plan = BusinessFilm.Plan(source);
        var art = Animation.Silence(plan);
        var animation = Directions.Animate(plan, art);
        return new Play(Context, new Performance(plan, animation, art, Directions.CameraFrames(plan), new JsonObject()));
    }

    public Play Hold(bool rounded = false, bool missing = false, Vec? inside = null)
    {
        var source = BusinessFilm.Cup();
        var hand = new JsonObject
        {
            ["side"] = "R", ["to"] = inside == null ? "cup" : inside.Value.ToJson(),
            ["grip"] = inside == null ? "rim" : "tap"
        };
        source.A("actions").Add(new JsonArray("take", "M", "hand", 20, hand));
        return Open(source, missing ? "return {}" : rounded ? Ball : Cup, "return {cast={M='marv'}}");
    }

    public void Dispose() => Directory.Delete(folder, true);
}
