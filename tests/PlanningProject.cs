using System.Text.Json.Nodes;

namespace Gia.Tests;

internal sealed class PlanningProject : IDisposable
{
    public const string Story = "## This film\n\n### Story\n\nMarv waits for a bus. It never stops.\n\n### Unresolved\n\nNone\n";
    public const string Template = "# {{series}} • Part {{N}} • {{title}}\n\n## This film\n\n### Story\n\n{{Two sentences.}}\n\n"+
        "### Unresolved\n\n{{Open questions.}}\n\n## How to work\n\nClaim it with `gia fork {{N}}` and work only in `films/{{N}}/`.\n";
    public readonly string Root = Directory.CreateTempSubdirectory("planning-").FullName;
    public readonly int Number;
    public string Name => Number.ToString();
    public string Film => Path.Combine(Root,"films",Name);
    public string Out => Path.Combine(Film,"out");
    public string FileAt(string file) => Files.Inside(Film,file);
    public string Draft => Path.Combine(Root,"draft.md");
    public string Brief => FileAt("brief.md");
    public string Guide => Path.Combine(Root,"guides","Brief.md");
    public readonly Context Ctx;

    public PlanningProject(int number=31)
    {
        Number = number;
        Files.Write(Path.Combine(Root,"gia.toml"),"[series]\nname = \"Example\"\n");
        Ctx = new Context(Program.Home,["--project",Root]) { Episode=number };
        Files.Write(Guide,Template);
        Files.Write(Draft,Story);
    }

    public Result Run(params string[] args)
    {
        var ctx = new Context(Program.Home,["--project",Root,..args]);
        try
        {
            return Parts.Commands[ctx.Command].Run(ctx);
        }
        catch (Failure error) { return Result.From(error); }
    }

    public Result Ok(params string[] args)
    {
        var result = Run(args);
        Assert.True(result.Code == 0,string.Join("\n",result.Summary));
        return result;
    }

    public Result SavePlan(params string[] args) => Run(["prompt","save",Name,Draft,"--title","Late Bus",..args]);

    public string Begin()
    {
        var result = SavePlan();
        Assert.True(result.Code == 0,string.Join("\n",result.Summary));
        return Assert.IsType<string>(result.Data["sha256"]);
    }

    public Result Claim() => Ok("fork",Name);

    public Dictionary<string,string> Snapshot()
    {
        return Directory.EnumerateFiles(Root,"*",SearchOption.AllDirectories).Order().ToDictionary(path => path,Files.Sha);
    }

    public void Dispose() => Directory.Delete(Root,true);
}
