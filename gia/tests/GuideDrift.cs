using System.Text.RegularExpressions;

namespace Gia.Tests;

public sealed partial class GuideCommands
{
    [Fact]
    public void UnattendedChatsKeepThePartnersVoicesAndSeparateSuggestionsFromWishes()
    {
        var writer=Read("guides/WRITE_ALONE.md");
        var planner=Read("guides/PLAN_ALONE.md");
        foreach (var page in new[]{writer,planner})
        {
            Assert.Contains("Marv and Gus in their usual voices",page);
            Assert.Contains("What the owner asked for",page);
            Assert.Contains("Keep this through every rewrite",page);
        }
        Assert.Contains("Keep your suggestions separate",writer);
        Assert.Contains("suggestion in the draft belongs under Flexible",planner);
        Assert.Contains("setup and punchline together",planner);
    }

    static readonly Regex Retired=new(@"\b(?:corner (?:build|review|verify|prepare|fork|direct|release)|gia reference (?:seed|compare)|gia build \S+ candidate, then)|next/build\.sh|build\.sh (?:voices|prep|candidate)|guide-draft|--guides\b");

    [Fact]
    public void AllSuggestedCommandsAndActionsAreInTheCatalogue()
    {
        int mentions=0,actions=0;
        var supported=Parts.Commands.Keys.Concat(["bootstrap","test","publish-numbers"]).ToHashSet();
        foreach (string path in Directory.EnumerateFiles(Files.Inside(Root,"app"),"*.cs",SearchOption.AllDirectories))
        {
            string raw=File.ReadAllText(path).Replace("<!-- gia brief 1","").Replace("gia did not create","");
            if (Path.GetFileName(path) is not ("Repairs.cs" or "AuditLabels.cs")) Assert.DoesNotMatch(Retired,raw);
            foreach (Match match in Regex.Matches(raw,@"\bgia ([a-z][a-z-]*)\b(?![./])"))
            {
                string verb=match.Groups[1].Value;
                Assert.True(supported.Contains(verb),path+" mentions "+match.Value);
                mentions++;
            }
            foreach (Match match in Regex.Matches(raw,@"\bgia (build|direct|save) (?:\{[\w.]+\}|N|\d+) ([a-z][a-z-]*)\b|\bgia (prompt|reference|index|workshop|batch) ([a-z][a-z-]*)\b"))
            {
                string verb=match.Groups[1].Success ? match.Groups[1].Value : match.Groups[3].Value;
                string action=match.Groups[1].Success ? match.Groups[2].Value : match.Groups[4].Value;
                bool ok=Modes.TryGetValue(verb,out string[]? names) ? names.Contains(action) :
                    CommandGuide.Example(["gia",verb,action])!=null;
                Assert.True(ok,path+" mentions "+match.Value);
                actions++;
            }
        }
        Assert.True(mentions>200);
        Assert.True(actions>75);
    }

    [Fact]
    public void ABriefComposesWithARealNumberAndNoUnexpandedWorkInstructions()
    {
        var ctx=new Context(Root,["prompt","check","26"]);
        string made=Briefs.Compose(ctx,26,"Late Bus",PlanningProject.Story);
        Assert.Empty(Briefs.Problems(ctx,made,26));
        var shared=Briefs.Split(made,"Late Bus").Shared;
        Assert.DoesNotContain("{{",shared);
        int examples=0;
        foreach (Match command in Regex.Matches(shared,@"\x60((?:\./)?gia [^\x60]+)\x60"))
        {
            string line=command.Groups[1].Value;
            if (Split(line)[1]!="help") Assert.Contains(" 26",line);
            Parse(line);
            examples++;
        }
        Assert.Contains("gia fork 26",shared);
        Assert.Contains("gia status 26 --resume",shared);
        Assert.True(examples>=2);
    }

    [Fact]
    public void TheInstalledSharedMapMatchesTheCheckedOutSource()
    {
        var ctx=new Context(Root,["workshop","map","--check"]);
        var result=Workshop.Run(ctx);
        Assert.True(result.Code==0,string.Join('\n',result.Summary));
        Assert.False(Assert.IsType<bool>(result.Data["changed"]));
        Assert.Empty(Catalog.Validate(ctx));
    }
}
