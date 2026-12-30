using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
public sealed class DoctorSteps : IDisposable
{
    readonly JobProject project=new();
    JsonObject doctor=[],lint=[];
    string[] before=[];
    public void Dispose()=>project.Dispose();
    string[] List()=>Directory.EnumerateFiles(project.Folder,"*",SearchOption.AllDirectories).Order().Select(p=>p+Files.Sha(p)).ToArray();

    [Given("a workspace with a missing optional capability")]
    public void Missing()
    {
        string config=project.Here("gia.toml");
        var text=File.ReadAllText(config);
        Files.Write(config,text.Replace(project.Here("speak"),project.Here("absent"))
            .Replace("/workspace/tools/phonon/say",project.Here("unavailable")).Replace("codex = \"codex\"","codex = \"missing-gia-optional-tool\""));
        Files.Write(project.Here("guides/PLAN_NEXT.md"),new string('a',4600));
        before=List();
    }

    [When("the operator runs diagnostics")]
    public void Run()
    {
        doctor=project.Run(0,"doctor");
        Assert.Equal(before,List());
        lint=project.Run(0,"lint","33");
    }

    [Then("the machine report can remain successful while naming the missing capability")]
    public void Capabilities()
    {
        Assert.True(doctor.B("ok"));
        var checks=doctor.A("capabilities").Select(Data.Obj).ToDictionary(row=>row.S("name"));
        Assert.All(checks.Values.Where(c=>c.B("needed")),c=>Assert.True(c.B("ok")));
        foreach (string name in new[]{"commits","voices","listening"})
        {
            Assert.False(checks[name].B("ok"));
            Assert.False(checks[name].B("needed"));
        }
        Assert.Contains("Codex CLI",checks["listening"].S("detail"));
        Assert.Contains("30 frames",checks["movies"].S("detail"));
        Assert.Contains("Zig",checks["native"].S("detail"));
        Assert.Contains("O02",checks["scenario"].S("detail"));
        Assert.Equal("vulkan",doctor.O("listener").S("backend"));
        Assert.Empty(doctor.A("jobs"));
        Assert.True(doctor.A("summary").Count<=14);
        Assert.Equal(Parts.Checks.Keys,doctor.O("strategies").A("checks").Strings());
    }

    [Then("lint reports the state of the guides independently")]
    public void Separate()
    {
        Assert.DoesNotContain("PLAN_NEXT",doctor.ToJsonString());
        Assert.Equal(4600,lint.O("bytes").I("PLAN_NEXT.md"));
        Assert.Contains(lint.O("checks").O("F4").A("reasons"),s=>s.Obj().S("message").Contains("PLAN_NEXT.md"));
    }
}

public sealed class DoctorTests
{
    [Fact]
    public void NeverCreateATemporaryNullDeviceOrUseALink()
    {
        using var project=new JobProject();
        string blank=project.Here("absent");
        Doctor.CheckNull();
        Assert.Throws<Failure>(()=>Doctor.CheckNull(blank));
        Assert.False(File.Exists(blank));
        Files.Write(blank,"leave intact");
        Assert.Throws<Failure>(()=>Doctor.CheckNull(blank));
        Assert.Equal("leave intact",File.ReadAllText(blank));
        string link=project.Here("link");
        File.CreateSymbolicLink(link,"/dev/null");
        Assert.Throws<Failure>(()=>Doctor.CheckNull(link));
    }
}
