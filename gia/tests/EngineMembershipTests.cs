namespace Gia.Tests;

public sealed class EngineMembershipTests
{
    [Fact]
    public void BuildAndRuntimeClassifyEverySourceAndDetectUnbuiltChanges()
    {
        using var stamp=typeof(Inputs).Assembly.GetManifestResourceStream("Gia.Engine.inputs");
        Assert.NotNull(stamp);
        using var reader=new StreamReader(stamp);
        var compiled=reader.ReadToEnd().Split('\n',StringSplitOptions.RemoveEmptyEntries)
            .Select(line=>"app/"+line[..line.LastIndexOf(' ')].Replace('\\','/')).Order(StringComparer.Ordinal).ToArray();
        var sources=Directory.EnumerateFiles(Path.Combine(Program.Home,"app"),"*.cs",SearchOption.AllDirectories)
            .Select(p=>Path.GetRelativePath(Program.Home,p)).Where(name=>!name.StartsWith("app/obj/") && !name.StartsWith("app/bin/"))
            .ToArray();
        Assert.Equal(compiled,sources.Where(name=>!Inputs.Telling(name)).Order(StringComparer.Ordinal));
        Assert.Contains("app/Parts.cs",compiled);
        Assert.Contains("app/Catalog/RepairAdvice.cs",compiled);
        Assert.Contains("app/Catalog/Repairs.cs",compiled);
        Assert.DoesNotContain("app/Parts.Reporting.cs",compiled);
        Assert.False(Inputs.Telling("app/Scene/NewEngineCode.cs"));
        Assert.True(Inputs.Telling("app/Batch/NewReport.cs"));

        using var p=new ReviewProject();
        var isolated=new Context(p.Ctx.Root,["help"]);
        foreach (string name in sources)
        {
            string path=isolated.PathTo(name);
            Directory.CreateDirectory(Path.GetDirectoryName(path)!);
            File.Copy(Path.Combine(Program.Home,name),path);
        }
        Inputs.Built(isolated);
        string help=isolated.PathTo("app/Parts.Reporting.cs");
        var before=Inputs.Tooling(isolated);
        File.AppendAllText(help,"\n");
        Inputs.Built(isolated);
        Assert.True(System.Text.Json.Nodes.JsonNode.DeepEquals(before,Inputs.Tooling(isolated)));
        string added=isolated.PathTo("app/Scene/NewEngineCode.cs");
        Files.Write(added,"sealed class NewEngineCode {}");
        Assert.Throws<Failure>(()=>Inputs.Built(isolated));
        File.Delete(added);
        string existing=isolated.PathTo("app/Parts.cs");
        File.AppendAllText(existing,"\n");
        Assert.Throws<Failure>(()=>Inputs.Built(isolated));
        File.Delete(existing);
        Assert.Throws<Failure>(()=>Inputs.Built(isolated));
    }
}
