using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia.Tests;

public sealed class RepairTests
{
    [Fact]
    public void AProbeNameRefersToARealPreflightStepAndRepairsNeverReplaceWork()
    {
        Assert.Equal(14,Preflight.Probes.Distinct().Count());
        Assert.Equal(Repairs.Catalogue.Length,Repairs.ByKey.Count);
        var ctx=new Context(Program.Home,["explain"]);
        foreach (var row in Repairs.Catalogue)
        {
            Assert.Same(row,Assert.Single(Repairs.Lookup(row.Key)));
            if (row.Probe!=null) Assert.Contains(row.Probe,Preflight.Probes);
            var (commands,note,stop)=Recovery.Advise(ctx,row.Key,null);
            string answer=string.Join('\n',[row.Title,row.Cause,note,stop,..commands]);
            Assert.DoesNotMatch(@"\brm\b|\bunlink|git (reset|checkout|restore|stash|clean|revert|commit)|chmod|--force|state\.json|approval\.json|\bmv\b|find .*-delete",answer);
            Assert.DoesNotMatch(@"films/part|EPISODE\.md|review-notes\.txt|episodes/part|starter files|corner build|the archive or the discard folder",answer);
            Assert.NotEmpty(row.Patterns);
            foreach (var phrase in row.Patterns) Assert.NotEmpty(new Regex(phrase,RegexOptions.IgnoreCase).ToString());
            foreach (string command in commands)
            {
                if (command.StartsWith("git ",StringComparison.Ordinal))
                {
                    Assert.Matches("^git -C "+Regex.Escape(ctx.Root)+@" (status --short|diff) -- ",command);
                    continue;
                }
                Assert.StartsWith("gia ",command);
                Assert.Contains(command.Split(' ')[1],Parts.Commands.Keys);
            }
        }
    }

    [Theory]
    [InlineData("run gia prepare 42, which commits films/42/set.lua","uncommitted-own")]
    [InlineData("run corner prepare 42, which commits episodes/part42/mix.py","uncommitted-own")]
    [InlineData("masters/part26.mp4 already exists as a folder","master-conflict")]
    [InlineData("conflicting delivery record masters/part42.md","delivery-exists")]
    [InlineData("The normal and deep scene checks must both be registered","checker-missing")]
    [InlineData("The film card needs attention","card-unfinished")]
    [InlineData("Bad setting in gia.toml","config-toml")]
    [InlineData("Use reviews = {name=true} in checks.lua and supply review_name","config-toml")]
    [InlineData("gia build 26 voices","takes-unlocked")]
    [InlineData("gia build 26 prep","direction-stale")]
    public void BothCurrentAndHistoricalMessagesReachTheCorrectRepair(string text,string key) =>
        Assert.Contains(key,Repairs.Match(text).Select(r=>r.Key));

    [Fact]
    public void ADirectoryCannotOccupyTheMasterName()
    {
        using var project=new ReleaseProject();
        var ctx=project.Ready(16);
        var path=project.At("masters","part16.mp4");
        Assert.True(Preflight.Run(ctx,16,probes:["master"]).B("ok"));
        Directory.CreateDirectory(path);
        var failure=Preflight.Run(ctx,16,probes:["master"]);
        Assert.False(failure.B("ok"));
        Assert.Equal("master-conflict",Assert.Single(failure.A("findings")).Obj().S("key"));
        Assert.True(Directory.Exists(path));
    }

    [Fact]
    public void CheckingTheReviewListReadsItsSettingsWithoutRunningFilmCode()
    {
        using var project=new ReleaseProject();
        var ctx=project.Ready(16);
        string path=project.At("films","16","checks.lua");
        JsonObject Probe(string body)
        {
            Files.Write(path,"error('never run this')\nreturn {reviews={"+body+"}}");
            var reply=Preflight.Run(ctx,16,probes:["checker","reviews"]);
            Assert.Equal(["state","config","checker","reviews"],reply.A("checked").Strings());
            Assert.Equal(typeof(VideoCheck).FullName,reply.O("facts").S("checker"));
            return reply;
        }
        Assert.True(Probe("missing=false").B("ok"));
        Assert.Equal("review-missing",Assert.Single(Probe("missing=true").A("findings")).Obj().S("key"));
        var damaged=Assert.Single(Probe("missing=1").A("findings")).Obj();
        Assert.Equal("config-toml",damaged.S("key"));
        Assert.Contains("checks.lua",damaged.S("message"));
    }
}
