using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia.Tests;

public sealed class PlanningTests
{
    [Fact]
    public void NamesAndOptions()
    {
        using var project = new PlanningProject();
        foreach (string command in new[] { "fork","new" })
        {
            var result = project.Run(command);
            Assert.Equal(2,result.Code);
            Assert.Contains("the owner assigned",Assert.Single(result.Errors));
        }
        Assert.Equal(2,project.Run("new","31","--from","25").Code);
        Assert.Equal(2,project.Run("prompt","save","31",project.Draft).Code);
        Assert.Equal(2,project.Run("prompt","iterate","31").Code);
        Assert.Equal(3,project.Run("prompt","iterate","31","--notes","Tighten it").Code);
        Assert.Equal(3,project.Run("prompt","release","31","--sha","short").Code);
        Assert.Equal(3,project.Run("prompt","release","31","--sha",new string('0',64)).Code);
        Assert.Equal(3,project.Run("fork","31","--from","31").Code);
        Assert.Equal(3,project.Run("fork","31","--from","14").Code);
        Assert.False(Directory.Exists(project.Film));
    }

    [Theory]
    [InlineData("{{later","unfinished placeholders {{")]
    [InlineData("See episodes/part25/props.py","paths of another episode, episodes/part25")]
    [InlineData("See films/N/props.lua","an episode path without its number")]
    [InlineData("See episodes/partN/props.py","an episode path without its number")]
    public void WrongAddress(string defect,string expected)
    {
        using var project = new PlanningProject();
        File.AppendAllText(project.Draft,defect);
        Assert.Contains(expected,Assert.Single(project.SavePlan().Errors));
        Assert.False(Directory.Exists(project.Film));
    }

    [Fact]
    public void ReadyScriptAndIndependentFixedDecisions()
    {
        using var project = new PlanningProject();
        Assert.Equal($"Write new Example episodes with me, following {project.Root}/guides/WRITING.md.",project.Ok("prompt","write").Data["prompt"]);
        string script = project.FileAt("script.md");
        Files.Write(script,"**G / line** We live here now.\n");
        string Prompt(params string[] options) => (string)project.Ok(["prompt","plan","31",..options]).Data["prompt"]!;
        var prompt = Prompt("--decision","Choose A.","--decision","Ask {N} later.");
        Assert.Contains($"Its draft script is saved in {script}.",prompt);
        Assert.EndsWith("Choose A.\n\nAsk {N} later.",prompt);
        Assert.Contains(project.Ok("prompt","check","31").Summary,line => line.Contains(script));
        Assert.DoesNotContain(script,(string)project.Ok("prompt","plan","30").Data["prompt"]!);
        project.Begin();
        Assert.DoesNotContain(script,Prompt());
        project.Claim();
        Assert.Equal("**G / line** We live here now.\n",File.ReadAllText(script));
        Assert.Equal(3,project.Run("prompt","plan","31").Code);
    }

    [Fact]
    public void OwnTitleAndStoryCanChangeWithoutRestamping()
    {
        using var project = new PlanningProject();
        project.Begin();
        var text = File.ReadAllText(project.Brief).Replace("It never stops.","It stops.").Replace("Late Bus","Last Bus");
        Files.Write(project.Brief,text);
        Assert.Empty(project.Ok("prompt","check","31").Errors);
        File.AppendAllText(project.Guide,"\nStop at the review movie.\n");
        var sha = Files.Sha(project.Brief);
        var save = project.Ok("prompt","save","31",project.Brief,"--replace",sha);
        Assert.Empty(Assert.IsType<string[]>(save.Data["cautions"]));
        var restored = File.ReadAllText(project.Brief);
        Assert.Contains("Stop at the review movie.",restored);
        Assert.Contains("Part 31 • Last Bus",restored);
        Assert.Equal(1,Regex.Count(restored,"It stops\\."));
        Files.Write(project.Brief,PlanningProject.Story);
        Assert.Equal(1,project.Run("prompt","check","31").Code);
        Assert.Equal(3,project.Run("prompt","produce","31").Code);
    }

    [Fact]
    public void FirstClaimWinsBetweenIndependentPlanners()
    {
        using var project = new PlanningProject();
        string[] names = ["Marv","Gus"];
        foreach (var name in names) Files.Write(project.Ctx.PathTo(name+".md"),PlanningProject.Story.Replace("Marv",name));
        var saved = new Result[2];
        Parallel.For(0,2,i => saved[i] = project.Run("prompt","save","31",project.Ctx.PathTo(names[i]+".md"),"--title",names[i]));
        Assert.Equal(new[] { 0,3 },saved.Select(row => row.Code).Order());
        string winner = names[Array.FindIndex(saved,r => r.Code == 0)];
        string text = File.ReadAllText(project.Brief);
        Assert.Contains("Part 31 • "+winner,text);
        Assert.Contains(winner+" waits",text);
        Assert.Equal(project.Brief,Assert.Single(Directory.GetFileSystemEntries(project.Film)));
    }

    [Fact]
    public void HistoricalReferencesResolveWithoutCopyingTheMovieIntoTheNewSeries()
    {
        using var project=new PlanningProject();
        Files.Write(project.Ctx.PathTo("gia.toml"),$"[paths]\ncorner = \"{project.Root}/earlier\"\n");
        var ctx=new Context(Program.Home,["--project",project.Root]);
        var text=Briefs.Compose(ctx,31,"Cues",PlanningProject.Story+"Watch films/part19.mp4, 0 to 2 seconds.");
        Assert.Contains(Briefs.Cautions(ctx,31,text),line=>line.Contains("films/part19.mp4"));
        Files.Write(ctx.PathTo("earlier/films/part19.mp4"),"A local reference");
        Assert.Empty(Briefs.Cautions(ctx,31,text));
        Files.Write(ctx.PathTo("masters/part19.md"),"A later local card");
        Assert.Contains(Briefs.Cautions(ctx,31,text),line=>line.Contains("films/part19.mp4"));
    }

    [Fact]
    public void TemplateRoundTripFitsTheBudget()
    {
        var ctx = new Context(Program.Home,[]);
        var (intro,film,shared) = Briefs.Template(ctx);
        Assert.Contains("{{title}}",intro);
        Assert.Equal("{{N}}",Assert.Single(Regex.Matches(shared,@"\{\{.*?\}\}").Select(m => m.Value).Distinct()));
        var names = Briefs.Sections(film).Keys;
        Assert.NotEmpty(names);
        string story = Briefs.Film+string.Concat(names.Select(name => $"\n\n### {name}\n\nSomething decided."));
        var text = Briefs.Compose(ctx,26,"Late Bus",story);
        Assert.Empty(Briefs.Problems(ctx,text,26));
        Assert.Empty(Briefs.Cautions(ctx,26,text));
        Assert.True(System.Text.Encoding.UTF8.GetByteCount(text) <= 10240);
    }

    [Fact]
    public void AuditPromptRequiresAWholeReleasedBatch()
    {
        using var project = new PlanningProject();
        foreach (int part in new[] { 25,26 }) Files.Write(project.Ctx.PathTo("masters",$"part{part}.mp4"),"local");
        Files.Write(project.Ctx.PathTo("benchmarks","AUDIT-24.md"),"Done");
        var data = project.Ok("prompt","audit").Data;
        Assert.Equal($"Audit Example Parts 25 to 26, following {project.Root}/guides/AUDITING.md.",data["prompt"]);
        Assert.Equal(new[] { 25,26 },Assert.IsType<int[]>(data["parts"]));
        Assert.Null(data["open"]);
        string path = project.Ctx.PathTo("benchmarks","AUDIT-25-26.md");
        Files.Write(path,"WRITE why\n");
        Assert.Equal(1,project.Ok("prompt","audit","25-26").Data["open"]);
        Assert.Equal(3,project.Run("prompt","audit").Code);
        var waiting = project.Run("prompt","audit","26-28");
        Assert.Equal(3,waiting.Code);
        Assert.Equal("Part 27, Part 28 not released yet",Assert.Single(waiting.Errors));
        Assert.Equal("gia prompt audit 26",Assert.Single(waiting.Next));
        foreach (var failed in new[] { "26-","28-26","1-52" }) Assert.Equal(2,project.Run("prompt","audit",failed).Code);
        Assert.Equal("WRITE why\n",File.ReadAllText(path));
    }

    [Fact]
    public void OnlyAnUnusedSlotCanReceiveAPlan()
    {
        using var project = new PlanningProject();
        Files.Write(project.Ctx.PathTo("masters","part25.mp4"),"released");
        project.Ok("new","26");
        Files.Write(project.Ctx.PathTo("films","27","idea.txt"),"mine");
        Directory.CreateDirectory(project.Ctx.PathTo("films","28"));
        Assert.Equal(new[] { "released","production","taken","free","free" },Enumerable.Range(25,5).Select(n => Contracts.State(project.Ctx,n).Word));
        foreach (int n in new[] { 25,26,27 })
        {
            string next = n == 26 ? "gia status 26 --resume" : $"gia status {n}";
            foreach (var result in new[] { project.Run("prompt","plan",n.ToString()),project.Run("prompt","save",n.ToString(),project.Draft,"--title","Bus") })
            {
                Assert.Equal(3,result.Code);
                Assert.Equal(next,Assert.Single(result.Next));
            }
        }
        Assert.Equal("mine",File.ReadAllText(project.Ctx.PathTo("films","27","idea.txt")));
        Assert.False(File.Exists(project.Ctx.PathTo("films","26","brief.md")));
    }
}
