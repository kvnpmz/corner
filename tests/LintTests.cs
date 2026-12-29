using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class LintTests
{
    [Fact]
    public void StaticChecksCompileWithoutExecutingTheFilm()
    {
        using var project = new PlanningProject();
        project.Claim();
        string path = project.FileAt("set.lua");
        Files.Write(path,"error('this must not execute')\n");
        Fitness.Structural(project.Ctx,31);
        Files.Write(path,"local a = require('discard.corner')\nreturn a\n");
        var error = Assert.Throws<Failure>(() => Fitness.Structural(project.Ctx,31));
        Assert.Equal(3,error.Code);
        Assert.Contains("F1 set.lua imports discard.corner",error.Message);
        Files.Write(path,"return 'require(\"discard.corner\")'\n");
        Fitness.Structural(project.Ctx,31);
        Files.Write(path,"return [=[require('discard.corner')]=]\n");
        Fitness.Structural(project.Ctx,31);
        Files.Write(path,"return function(\n");
        Assert.Contains("set.lua",Assert.Throws<Failure>(() => Fitness.Structural(project.Ctx,31)).Message);
        Files.Write(path,"return {}\n");
        Files.Write(project.FileAt("glow.glsl"),"float glow() { return .4; }");
        Fitness.Structural(project.Ctx,31);
        Directory.CreateDirectory(project.FileAt("media"));
        File.Move(project.FileAt("glow.glsl"),project.FileAt("media/glow.glsl"));
        Assert.Contains("executable media media/glow.glsl",Assert.Throws<Failure>(() => Fitness.Structural(project.Ctx,31)).Message);
        File.Delete(project.FileAt("media/glow.glsl"));
        Files.Write(project.FileAt("media/drawing.lua"),"return {x=1}\n");
        Assert.Contains("executable media",Assert.Throws<Failure>(() => Fitness.Structural(project.Ctx,31)).Message);
    }

    [Fact]
    public void RefuseNormalizedCopiesAndWarnOnCloseOnes()
    {
        using var project = new PlanningProject();
        project.Claim();
        string shared = project.Ctx.PathTo("house","example.lua");
        string local = project.FileAt("extra.lua");
        Files.Write(shared,"local function example()\n    return 'a long example value'\nend\nreturn example\n");
        Files.Write(local,"local function example() return \"a long example value\" end return example\n");
        var error = Assert.Throws<Failure>(() => Fitness.Structural(project.Ctx,31));
        Assert.Contains("F2 extra.lua resembles house/example.lua",error.Message);
        Files.Write(local,File.ReadAllText(shared).Replace("value","value2"));
        Assert.DoesNotContain(Fitness.Static(project.Ctx,31,false).Findings,x => x.Key == "F2");
        Assert.Contains(Fitness.Static(project.Ctx,31).Findings,x => x.Key == "F2" && x.Level == "warning");
        Fitness.Structural(project.Ctx,31);
    }

    [Fact]
    public void LineAndGuideLimitsMarkWarningsAndFailuresSeparately()
    {
        using var project = new PlanningProject();
        project.Begin();
        project.Claim();
        Files.Write(project.Ctx.PathTo("guides","PLAN_NEXT.md"),"short\n");
        Files.Write(project.Ctx.PathTo("guides","FILMMAKING.md"),"short\n");
        Files.Write(project.FileAt("x.lua"),"local x = 1\n\nreturn x\n");
        var report = project.Ok("lint","31");
        Assert.Contains("2 authored",report.Summary.First());
        Assert.Contains(report.Summary,line => line.StartsWith("F4 pass",StringComparison.Ordinal));
        Assert.Contains(report.Summary,line => line.StartsWith("F5 pending",StringComparison.Ordinal));
        Assert.True(report.Summary.Count <= 15);
        Files.Write(project.FileAt("big.lua"),string.Concat(Enumerable.Repeat("x=0\n",1600)));
        report = project.Ok("lint","--strict");
        Assert.Contains(report.Summary,line => line.StartsWith("F3 warning",StringComparison.Ordinal));
        Assert.Empty(report.Errors);
        File.AppendAllText(project.FileAt("big.lua"),string.Concat(Enumerable.Repeat("x=0\n",1500)));
        File.AppendAllText(project.Ctx.PathTo("guides","PLAN_NEXT.md"),new string('x',4100));
        report = project.Run("lint","--strict","31");
        Assert.Equal(1,report.Code);
        Assert.Contains(report.Errors,line => line.StartsWith("F3 ",StringComparison.Ordinal));
        Assert.Contains(report.Summary,line => line.StartsWith("F4 warning",StringComparison.Ordinal));
        Assert.Empty(project.Ok("lint","31").Errors);
        project.Ok("new","26");
        Assert.Equal(2,project.Run("lint").Code);
    }

    [Fact]
    public void RegistryEvidenceBindsActorsOperationsAndScene()
    {
        using var project = new PlanningProject();
        project.Claim();
        string scene = project.FileAt("scene.lua");
        string cues = project.FileAt("out/cues.json");
        Files.Write(scene,"return {actors={M={}}}\n");
        Files.Save(cues,new { actors=new { M=new {} } });
        var record = Data.Object(new
        {
            actors=new[] { "M" },
            operations=new { paint=1,cast=2,pose=2,build=3,dress=3 },
            inputs=new Dictionary<string,string> { ["scene.lua"]=Files.Sha(scene) },
            outputs=new Dictionary<string,string> { ["cues.json"]=Files.Sha(cues) }
        });
        string State()
        {
            Files.Save(project.FileAt("out/direction.json"),record);
            return Fitness.Inspect(project.Ctx,31).O("checks").O("F5").S("state");
        }
        Assert.Equal("pass",State());
        record.O("operations")["paint"]=2;
        Assert.Equal("failure",State());
        record.O("operations")["paint"]=1;
        File.AppendAllText(scene,"\n");
        Assert.Equal("failure",State());
    }
}
