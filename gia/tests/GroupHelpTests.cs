using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class GroupHelpTests
{
    static JsonObject Answer(int code,params string[] command)
    {
        using var text=new StringWriter();
        Assert.Equal(code,Program.Dispatch(Program.Home,[..command,"--json"],text));
        return JsonNode.Parse(text.ToString())!.AsObject();
    }

    [Fact]
    public void OptionsAndAliasesKeepTheRequestedFormat()
    {
        var terms=Answer(0,"help")["commands"];
        Assert.True(JsonNode.DeepEquals(terms,Answer(0,"--help")["commands"]));
        Assert.True(JsonNode.DeepEquals(terms,Answer(0,"-h")["commands"]));
        Assert.Equal("direct",Answer(0,"--help","direct")["command"]!.GetValue<string>());
        Assert.Equal("direct",Answer(0,"direct","56","--help")["command"]!.GetValue<string>());
        var context=new Context(Program.Home,["batch","question","early","--ask","--json","--try-yes","--project","--if-no","--quiet"]);
        Assert.False(context.Json);
        Assert.False(context.Quiet);
        Assert.Equal(Program.Home,context.Root);
        var rule=context.Parse(values:"ask try-yes if-no");
        Assert.Equal("--json",rule.Get("ask"));
        Assert.Equal("--project",rule.Get("try-yes"));
        Assert.Equal("--quiet",rule.Get("if-no"));
        Assert.Equal(["question","early"],rule.Words);
    }

    [Fact]
    public void HelpForEveryRegisteredGroupIsReadOnlyAndComplete()
    {
        var groups=Parts.Commands.Keys.Where(CommandGuide.Group).ToArray();
        Assert.NotEmpty(groups);
        foreach (var group in groups)
        {
            var data=Answer(0,"help",group);
            var options=data["subcommands"]!.AsArray();
            using var text=new StringWriter();
            Assert.Equal(0,Program.Dispatch(Program.Home,[group,"--help"],text));
            Assert.DoesNotContain("more lines",text.ToString());
            var names=options.Select(o=>o!["name"]!.GetValue<string>()).ToArray();
            Assert.Equal(names.Length,names.Distinct().Count());
            Assert.NotEmpty(names);
            foreach (string name in names)
            {
                Assert.Contains("  "+name+" ",text.ToString());
                var byTopic=Answer(0,"help",group,name);
                var byFlag=Answer(0,group,name,"--help");
                foreach (string key in new[]{"subcommand","usage","help","examples","note"})
                    Assert.True(JsonNode.DeepEquals(byTopic[key],byFlag[key]),group+" "+name+" "+key);
                Assert.Equal(name,byTopic["subcommand"]!.GetValue<string>());
                Assert.StartsWith("usage: gia "+group+" "+name,byTopic["usage"]!.GetValue<string>());
            }
            Assert.NotEmpty(Answer(2,group,"no-such-command","--help")["errors"]!.AsArray());
            Assert.NotEmpty(Answer(2,"help",group,"no-such-command")["errors"]!.AsArray());
        }
    }
}
