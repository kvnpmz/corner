using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class PoseCheckTests
{
    const string Scene = """
        {"version":1,"end":20,"actors":{"G":{"stand":[0,0,0]}},
         "cameras":{"one":[0,1.4,3,0,1,0,40]},
         "shots":[{"id":"all","at":0,"camera":"one","visible":["G"]}],"actions":[]}
        """;

    [Fact]
    public void ExactSeekIsRequiredEvenAfterRoundingJitter()
    {
        byte[] a = new byte[18];
        byte[] b = a.ToArray();
        b[1] = 1;
        static JsonObject Seek(byte[][] frames, bool changed = false)
        {
            int index = 0;
            return PoseChecks.Repeat(20,f => f == 10 ? ("middle",[]) :
                (changed && index != 0 ? "unstable" : "first",frames[index++]));
        }
        Assert.Equal(1,Assert.Single(Seek([a,b,b]).A("retryPixels")).Int());
        Assert.Contains("never repeated",Assert.Throws<Failure>(() => Seek([a,b,a,b,a,b,a,b])).Message);
        Assert.Contains("geometry",Assert.Throws<Failure>(() => Seek([a,a],true)).Message);
        Assert.Contains("resolution",Assert.Throws<Failure>(() => Seek([a,new byte[15]])).Message);
        Assert.Contains("changed the image",Assert.Throws<Failure>(() => Seek([a,b.Select(x => (byte)(2*x)).ToArray()])).Message);
        Assert.Contains("changed the image",Assert.Throws<Failure>(() => Seek([a,Enumerable.Repeat((byte)1,18).ToArray()])).Message);
    }

    [Fact]
    public void ActualDressedTrianglesRoundTripWithTheirBounds()
    {
        var folder = Directory.CreateTempSubdirectory("posed-");
        try
        {
            var ctx = new Context(Program.Home,["--project",folder.FullName]) {Episode=56};
            using var play = ScreeningSteps.Film(ctx,Scene);
            Assert.Equal([0,7,19],PoseChecks.Samples(play,new() {["G"]=new JsonArray(7,19)})["G"].ToArray());
            Assert.Throws<Failure>(() => PoseChecks.Samples(play,new() {["G"]=new JsonArray(20)}));
            Assert.Throws<Failure>(() => PoseChecks.Samples(play,new() {["G"]=new JsonArray(2.5)}));
            Assert.Throws<Failure>(() => PoseChecks.Samples(play,new() {["X"]=new JsonArray(7)}));
            string dest = Files.Inside(ctx.Out,"checks","trial");
            var row = PoseChecks.Export(play,"G",7,dest);
            Assert.Equal("G-007.glb",row.S("name"));
            var path = Files.Inside(dest,row.S("name"));
            var glb = Glb.Read(path);
            Assert.Equal(Files.Sha(path),row.S("sha256"));
            var parts = glb.Document.A("meshes")[0].Obj().A("primitives").Select(Data.Obj).ToArray();
            int triangles = parts.Sum(part => glb.Faces(part.I("indices")).Length);
            Assert.Equal(row.I("triangles"),triangles);
            Assert.True(triangles > 5000);
            var points = parts.SelectMany(part => glb.Points(part.O("attributes").I("POSITION"))).ToArray();
            Assert.Equal(triangles*3,points.Length);
            Assert.Equal(Enumerable.Range(0,3).Select(c => points.Min(p => p[c])),row.A("bounds")[0].Doubles());
            Assert.Equal(Enumerable.Range(0,3).Select(c => points.Max(p => p[c])),row.A("bounds")[1].Doubles());
            Assert.Throws<Failure>(() => PoseChecks.Export(play,"G",20,dest));
            Assert.Throws<Failure>(() => PoseChecks.Export(play,"G",7,ctx.Root));
            File.CreateSymbolicLink(Path.Combine(dest,"G-008.glb"),path);
            Assert.Throws<Failure>(() => PoseChecks.Export(play,"G",8,dest));
            Assert.Equal(row.S("sha256"),Files.Sha(path));
        }
        finally { folder.Delete(true); }
    }

    [Fact]
    public void StudioChecksItsBorrowedStageAndLeavesItOpen()
    {
        var folder = Directory.CreateTempSubdirectory("borrowed-");
        try
        {
            var ctx = new Context(Program.Home,["--project",folder.FullName]) {Episode=56};
            using var play = ScreeningSteps.Film(ctx,Scene);
            using var stage = new Renderer(play,180,0);
            var image = Movie.Studio(ctx,play.Show,[1],180,0,stage:stage).Single().Image;
            Assert.Equal(180*320*3,image.Length);
            Assert.Throws<Failure>(() => Movie.Studio(ctx,play.Show,[1],180,4,stage:stage).ToArray());
            Assert.Throws<Failure>(() => Movie.Studio(ctx,play.Show,[1],360,0,stage:stage).ToArray());
            Assert.Throws<Failure>(() => Movie.Studio(ctx,play.Show,[1],180,0,deliver:360,stage:stage).ToArray());
            Assert.Throws<Failure>(() => Movie.Studio(ctx,play.Show with { },[1],180,0,stage:stage).ToArray());
            Assert.Equal(image,stage.Render(play.Prepare(1)));
        }
        finally { folder.Delete(true); }
    }
}
