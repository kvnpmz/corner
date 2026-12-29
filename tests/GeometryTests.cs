using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class GeometryTests
{
    [Theory]
    [InlineData("M", "ensemble", 24720, 8240, "Mfront")]
    [InlineData("D", "legacy", 6996, 8848, "Dhair")]
    public void CastOnBothStages(string actor, string stage, int vertices, int triangles, string fabric)
    {
        var writer = new StringWriter();
        Assert.Equal(0,Program.Dispatch(Program.Home,["geometry","--cast",actor,"--path",stage,"--json"],writer));
        var report = JsonNode.Parse(writer.ToString()).Obj().O("geometry");
        Assert.Equal(stage,report.S("path"));
        Assert.Equal(actor,report.S("cast"));
        Assert.Equal(vertices,report.I("vertices"));
        Assert.Equal(triangles,report.I("triangles"));
        Assert.Contains(fabric,report.A("textures").Strings());
        Assert.True(report.I("maps") > 0);
    }

    [Theory]
    [InlineData("D","ensemble")]
    [InlineData("F","legacy")]
    [InlineData("G","third")]
    public void UnsupportedCombinationsAreUsageErrors(string actor,string stage) =>
        Assert.Equal(2,Program.Dispatch(Program.Home,["geometry","--cast",actor,"--path",stage],new StringWriter()));
}
