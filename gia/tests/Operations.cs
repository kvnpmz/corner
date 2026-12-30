using System.Text.Json;
using Reqnroll;

[assembly: CollectionBehavior(DisableTestParallelization = true)]

namespace Gia.Tests;

[Binding]
public sealed class Operations
{
    string[] request = [];
    string raw = "";
    int code;

    [Given("a caller requests JSON")]
    public void Request() => request = ["help", "--json"];

    [When("the command returns")]
    public void Return()
    {
        using var output = new StringWriter();
        code = Program.Dispatch(Program.Home, request, output);
        raw = output.ToString();
    }

    [Then("standard output contains one object with outcome and diagnostic fields")]
    public void Fields()
    {
        Assert.Equal(0, code);
        Assert.Single(raw.TrimEnd().Split('\n'));
        using var doc = JsonDocument.Parse(raw);
        var obj = doc.RootElement;
        Assert.True(obj.GetProperty("ok").GetBoolean());
        Assert.Equal("ok", obj.GetProperty("result").GetString());
        Assert.Equal("help", obj.GetProperty("cmd").GetString());
        foreach (var name in new[] { "episode", "secs", "log", "artifacts", "errors", "summary", "next" })
            Assert.True(obj.TryGetProperty(name, out _), name);
    }

    [Then("the ordinary command's summary is bounded even for a long failure")]
    public void Bound()
    {
        var result = Result.From(new Failure("Unusable audio"));
        for (var i = 0; i < 50; i++) result.Note($"line {i}");
        using var output = new StringWriter();
        Assert.Equal(1, result.Emit("build", true, false, System.Diagnostics.Stopwatch.GetTimestamp(), output));
        using var doc = JsonDocument.Parse(output.ToString());
        Assert.Equal(15, doc.RootElement.GetProperty("summary").GetArrayLength());
        Assert.Equal("fail", doc.RootElement.GetProperty("result").GetString());
        Assert.Equal("Unusable audio", doc.RootElement.GetProperty("errors")[0].GetString());
    }
}

public sealed class CommandTests
{
    [Fact]
    public void RefusesOutsideProjectsAndLinkedFolders()
    {
        var root = Program.Home;
        Assert.Throws<Failure>(() => new Context(root, ["help", "--project", Path.GetDirectoryName(root)!]));
        var link = Path.Combine(root, ".build", Path.GetRandomFileName());
        Directory.CreateSymbolicLink(link, Path.GetDirectoryName(root)!);
        try { Assert.Throws<Failure>(() => Files.Inside(root, link, "not-a-film")); }
        finally { Directory.Delete(link); }
    }

    [Fact]
    public void UsageAndQuiet()
    {
        using var output = new StringWriter();
        Assert.Equal(2, Program.Dispatch(Program.Home, ["missing", "--quiet"], output));
        Assert.StartsWith("RESULT error cmd=missing ep=- secs=", output.ToString());
        Assert.Single(output.ToString().TrimEnd().Split('\n'));
    }

    [Theory]
    [InlineData("0-3,6,9-10", 7)]
    [InlineData("0-3,3,4", null)]
    [InlineData("5-1", null)]
    [InlineData("0,2,4", 3)]
    public void CountsCpuList(string text, int? count) => Assert.Equal(count, Capacity.Cpus(text));
}
