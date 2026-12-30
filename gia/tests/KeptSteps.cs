using Reqnroll;
using System.Text.Json.Nodes;

namespace Gia.Tests;

[Binding]
[Scope(Feature = "Produce and inspect a cut without losing previous work")]
public sealed class KeptSteps : IDisposable
{
    readonly string root = Directory.CreateTempSubdirectory("measurement-").FullName;
    readonly Context ctx;
    readonly List<string> asked = [];
    (JsonNode[] Answers,int Misses) result;

    public KeptSteps() => ctx = new Context(Program.Home,["--project",root]) { Episode = 46 };

    (JsonNode[] Answers,int Misses) Ask(string text,string program="one",bool fresh=false)
    {
        var items = text.Select(c => (JsonNode)c.ToString()).ToArray();
        IEnumerable<JsonNode> Measure(int[] indices)
        {
            var request = new string(indices.Select(i => text[i]).ToArray());
            asked.Add(request);
            return request.Select(c => (JsonNode)(program+c));
        }
        return Kept.Answers(ctx,"heard",program,items,Measure,3,fresh);
    }

    [Given("a prior set of measurements for exact inputs and a particular measuring program")]
    public void Prior()
    {
        Assert.Equal(2,Ask("AB").Misses);
        Assert.Equal("AB",Assert.Single(asked));
    }

    [When("a measurement is requested again")]
    public void Again() => result = Ask("BBAB");

    [Then("unchanged inputs can reuse their answers in request order")]
    public void Ordered()
    {
        Assert.Equal(0,result.Misses);
        Assert.Equal(new[] { "oneB","oneB","oneA","oneB" },result.Answers.Select(Data.Str));
        Assert.Single(asked);
    }

    [Then("changed inputs, a changed program, damaged cache or forced freshness require new answers")]
    public void RejectChanged()
    {
        Assert.Equal(1,Ask("BCAC").Misses);
        Assert.Equal("C",asked[^1]);
        Assert.Equal(1,Ask("A","two").Misses);
        var file = Files.Inside(ctx.Out,"cache/heard.json");
        var cache = Files.Load(file).Obj();
        cache.O("answers")[cache.O("answers").Keys().First()] = "error";
        Files.Save(file,cache);
        Assert.Equal(2,Ask("AB").Misses);
        Files.Write(file,"cut off");
        Assert.Equal(2,Ask("AB").Misses);
        Assert.Equal(1,Ask("AA",fresh:true).Misses);
    }

    [Then("forcing a fresh check of one item need not discard other usable answers")]
    public void KeepOthers() => Assert.Equal(0,Ask("AB").Misses);

    [Given("four measurements A through D and room for three unused answers")]
    public void Fill()
    {
        foreach (string s in new[] { "A","B","C","D" }) Assert.Equal(1,Ask(s).Misses);
        Assert.Equal(0,Ask("ABCD").Misses);
    }

    [When("the next request is for A, E and A in that order")]
    public void Current() => result = Ask("AEA");

    [Then("only E needs a new measurement and both copies of A are returned in order")]
    public void Recent()
    {
        Assert.Equal(1,result.Misses);
        Assert.Equal("E",asked[^1]);
        Assert.Equal(new[] { "oneA","oneE","oneA" },result.Answers.Select(Data.Str));
        Assert.Equal(1,Ask("F").Misses);
        Assert.Equal(0,Ask("AEDF").Misses);
        Assert.Equal(1,Ask("B").Misses);
    }

    [Then("a batch larger than the unused allowance can itself be reused intact")]
    public void LargeBatch()
    {
        Assert.Equal(6,Ask("MNOPQR").Misses);
        Assert.Equal(0,Ask("MNOPQR").Misses);
    }

    public void Dispose() => Directory.Delete(root,true);
}

public sealed class KeptTests : IDisposable
{
    readonly string root = Directory.CreateTempSubdirectory("checked-pose-").FullName;
    readonly Context ctx;

    public KeptTests() => ctx = new Context(Program.Home,["--project",root]) { Episode = 46 };

    [Fact]
    public void BlenderNeedsOneReplyPerImportedPoseAndRefusesPartialAnswers()
    {
        var path = ctx.PathTo("import");
        Files.Write(path,"first");
        var judge = Kept.Program(path);
        JsonNode[] items = ["A","A"];
        Assert.Throws<Failure>(() => Kept.Answers(ctx,"blender",judge,items,_ => ["short"]));
        Assert.False(File.Exists(Files.Inside(ctx.Out,"cache/blender.json")));
        var (answers,misses) = Kept.Answers(ctx,"blender",judge,items,indices => indices.Select(i => (JsonNode)i));
        Assert.Equal(2,misses);
        Assert.Equal(new[] { 1,1 },answers.Select(Data.Int));
        Assert.Equal(0,Kept.Answers(ctx,"blender",judge,items,_ => throw new Failure("unexpected")).Misses);
        Files.Write(path,"changed");
        Assert.Equal(2,Kept.Answers(ctx,"blender",Kept.Program(path),items,_ => [0,1]).Misses);
    }

    public void Dispose() => Directory.Delete(root,true);
}
