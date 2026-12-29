namespace Gia.Tests;

public sealed class ReplyTests
{
    [Fact]
    public void ActiveCommandsIncludeTheFilmRulesAndHelpStaysUnnumbered()
    {
        using var project=new JobProject();
        foreach (string[] command in new string[][]
        {
            ["build","33","prep","--dry-run"],
            ["verify","33","--dry-run","--only","standard"],
            ["direct","33","rehearse","0","--dry-run"],
            ["status","33","--brief"]
        })
        {
            var result=project.Run(0,command);
            Assert.Equal(33,result.I("episode"));
            Assert.Equal(Contracts.Current,result.S("contract"));
            if (command[0]=="status") Assert.EndsWith(" • "+Contracts.Current,result.A("summary")[0].Str());
        }
        Assert.False(project.Run(0,"direct","actions").ContainsKey("contract"));
        Assert.False(project.Run(0,"help","build").ContainsKey("contract"));
        Assert.False(project.Run(2,"direct","33","rehearse").ContainsKey("contract"));
    }

    [Theory]
    [InlineData("build 26 prep --dry-run")]
    [InlineData("verify 26 --dry-run")]
    [InlineData("direct 26 rehearse 0 --dry-run")]
    [InlineData("prepare 26 --dry-run")]
    [InlineData("check 26 --dry-run")]
    [InlineData("save 26 prep")]
    [InlineData("review 26 --frame 0 --dry-run")]
    [InlineData("evidence 26 --report --dry-run")]
    public void AnUnclaimedFilmHasOneNextStepAndNoWrites(string command)
    {
        using var project=new JobProject();
        string[] words=command.Split(' ');
        var result=project.Run(3,words);
        Assert.Equal("refused",result.S("result"));
        Assert.Equal("gia prompt plan 26",Assert.Single(result.A("next")).Str());
        Assert.False(Directory.Exists(project.Context(26).Film));
        Files.Write(project.FileAt(26,"brief.md"),"Planned");
        var planned=project.Run(3,words);
        Assert.Equal("gia fork 26",Assert.Single(planned.A("next")).Str());
        Assert.False(Directory.Exists(project.Context(26).Out));
    }

    [Fact]
    public void SingularSearchIncludesSourcesWithInflectedWordsAndChecksWholeWords()
    {
        using var project=new PlanningProject(26);
        var card=project.Ctx.PathTo("masters","part26.md");
        Files.Write(card,"# Part 26\nCities and concert halls\nA foiled plot near the glass cases\n");
        Files.Write(project.Ctx.PathTo("films","26","room.lua"),"local code = 'The cities'\nreturn 'have concert halls'\n");
        var reply=project.Ok("reference","find","city","hall");
        var matches=Data.Node(reply.Data["matches"]).Arr();
        var row=Assert.Single(matches).Obj();
        Assert.False(row.B("near"));
        Assert.Equal("films/26/room.lua:1",Assert.Single(row.A("sources")).Str());
        Assert.NotEqual(0,project.Run("reference","find","supercities").Code);
    }

    [Theory]
    [InlineData("check 33 --deep --replay")]
    [InlineData("verify 33 --changed --full")]
    [InlineData("gate 33")]
    [InlineData("prompt iterate 33")]
    [InlineData("prompt release 33")]
    [InlineData("review 33 --frame 2 --motion")]
    [InlineData("evidence 33 --history --report")]
    [InlineData("look 33 --tell --repair")]
    public void InvalidOptionsFailBeforeAProductionIsSelected(string command)
    {
        using var project=new JobProject();
        var reply=project.Run(2,command.Split(' '));
        Assert.Null(reply["episode"]);
        Assert.Empty(reply.A("next"));
        Assert.False(reply.ContainsKey("contract"));
    }

    [Fact]
    public void DeliveryRetainsItsReporterNameStepAndSeparateNextLine()
    {
        using var project=new JobProject();
        var status=project.Run(0,"release","33","--status");
        Assert.Equal("gia-release",status.S("cmd"));
        Assert.Equal("approve",status.S("step"));
        Assert.Equal("approve",status.S("next_step"));
        Assert.Equal("gia release 33 --preflight",Assert.Single(status.A("next")).Str());
        Assert.DoesNotContain(status.A("summary"),node=>node.Str().StartsWith("NEXT ",StringComparison.Ordinal));
        using var text=new StringWriter();
        int code=Program.Dispatch(Program.Home,["--project",project.Folder,"release","33","--status"],text);
        Assert.Equal(0,code);
        Assert.Contains("\nNEXT gia release 33 --preflight\nRESULT incomplete cmd=gia-release ep=33 step=approve secs=",text.ToString());
        var preflight=project.Run(1,"release","33","--preflight");
        Assert.Equal("release",preflight.S("cmd"));
        Assert.False(preflight.ContainsKey("step"));
    }

    [Fact]
    public void DeliveryTextShowsAllStepsAndJsonKeepsTheLastOne()
    {
        using var project=new ReleaseProject();
        var ctx=project.Ready(16);
        var begin=System.Diagnostics.Stopwatch.GetTimestamp();
        var plan=DeliveryTests.Run(ctx).Execute(until:"verify",dry:true);
        using var text=new StringWriter();
        using var json=new StringWriter();
        Assert.Equal(0,plan.Emit("gia-release",false,false,begin,text));
        Assert.Equal(0,plan.Emit("gia-release",true,false,begin,json));
        Assert.Contains("APPROVE ",text.ToString());
        Assert.Contains("PROMOTE ",text.ToString());
        Assert.Contains("step=verify",text.ToString());
        var reply=System.Text.Json.Nodes.JsonNode.Parse(json.ToString()).Obj();
        Assert.Equal("verify",reply.S("step"));
        Assert.StartsWith("PLAN validate",Assert.Single(reply.A("summary")).Str());
        Assert.False(File.Exists(Path.Combine(ctx.Out,"checks/release/state.json")));
        Assert.False(File.Exists(Path.Combine(ctx.Out,"checks/release/approval.json")));
    }

    [Fact]
    public void StatusAsksForTheNumberWhenTwoFilmsAreLive()
    {
        using var project=new JobProject();
        project.Install(26);
        var result=project.Run(2,"status","--brief");
        Assert.Contains("26, 33",result.A("errors")[0].Str());
        Assert.Equal(26,project.Run(0,"status","26","--brief").I("episode"));
        Assert.Equal(33,project.Run(0,"status","33","--brief").I("episode"));
    }
}
