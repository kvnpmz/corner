using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia.Tests;

public sealed partial class GuideCommands
{
    static readonly string Root=Program.Home;
    static string Read(string name) => File.ReadAllText(Files.Inside(Root,name));
    static readonly Dictionary<string,string[]> Modes=new()
    {
        ["direct"]="actions takes take preview compile check shot actor geometry rehearse eyes where levels trial".Split(),
        ["build"]="turn fit clip beat delivery rendered engine-check test listen dialogue screen review ready verify-direction models gates sidecar workprint look candidate voices approve prep".Split(),
        ["reference"]="find frames render accept".Split(),
        ["save"]=Saves.Steps,
        ["prompt"]="audit check write plan produce iterate release keep save".Split()
    };

    static IEnumerable<(string Flags,string Values)> Parsers(string command,Command entry)
    {
        string main="app/Commands/"+entry.Run.Method.DeclaringType!.Name+".cs";
        string[] paths=command switch
        {
            "direct"=>[main,"app/Commands/DirectViews.cs"],
            "workshop"=>[main,"app/Workshop/Cycle.cs"],
            _=>[main]
        };
        foreach (string path in paths)
        foreach (Match parse in Regex.Matches(Read(path),@"ctx\.Parse\(([^)]*)\)"))
        {
            var fields=Regex.Matches(parse.Groups[1].Value,"\"([^\"]*)\"").Select(m=>m.Groups[1].Value).ToArray();
            if (parse.Groups[1].Value.StartsWith("values:")) yield return ("",fields.Single());
            else yield return (fields.ElementAtOrDefault(0) ?? "",fields.ElementAtOrDefault(1) ?? "");
        }
    }

    [Fact]
    public void GlobalFlagsDoNotConsumeDeclaredCommandValues()
    {
        var values=Parts.Commands.SelectMany(entry=>Parsers(entry.Key,entry.Value))
            .SelectMany(parser=>parser.Values.Split(' ',StringSplitOptions.RemoveEmptyEntries)).Distinct();
        Assert.Contains("request",values);
        foreach (string key in values)
        {
            var ctx=new Context(Root,["batch","ten","67-76","--"+key,"--json","--quiet"]);
            Assert.False(ctx.Json,"--"+key);
            Assert.True(ctx.Quiet);
            Assert.Equal("--json",ctx.Parse("",key).Get(key));
        }
        var inline=new Context(Root,["batch","ten","67-76","--request=--json"]);
        Assert.False(inline.Json);
        Assert.Equal("--json",inline.Parse("","request").Get("request"));
    }

    static JsonObject Dispatch(params string[] args)
    {
        using var output=new StringWriter();
        Assert.True(Program.Dispatch(Root,args,output)==0,output.ToString());
        return JsonNode.Parse(output.ToString()).Obj();
    }

    [Theory]
    [InlineData("--help")]
    [InlineData("-h")]
    [InlineData("--json")]
    [InlineData("--quiet")]
    public void LiteralOptionsReachBatchPreflight(string value)
    {
        using var w=new BatchWorld(false);
        w.StandIns();
        foreach (string[] request in new[]{new[]{"--request",value},new[]{"--request="+value}})
        {
            string[] args=["--project",w.Root,"batch","ten",BatchWorld.Ten,"--dry-run",..request];
            var context=new Context(Root,args);
            Assert.Equal(value,context.Parse("dry-run","request").Get("request"));
            Assert.False(context.Json);
            Assert.False(context.Quiet);
            var result=Dispatch([..args,"--json"]);
            Assert.Contains("Read-only preflight passed. Nothing reserved.",result.S("text"));
            Assert.Null(result["help"]);
        }
        Assert.Empty(w.Plans.Everything());
        Assert.Empty(w.Rows("sessions"));
    }

    [Theory]
    [InlineData("--help")]
    [InlineData("-h")]
    public void HelpOnlyAppliesBeforeTheEndOfOptions(string flag)
    {
        var help=Dispatch("batch","ten","--request","--help",flag,"--json");
        Assert.Contains("usage: gia batch ten",help.S("usage"));
        var result=Dispatch("explain","--json","--",flag,"--quiet");
        Assert.NotNull(result["fixes"]);
        Assert.Null(result["help"]);
        var context=new Context(Root,["explain","--",flag,"--quiet","--json"]);
        Assert.False(context.Json);
        Assert.False(context.Quiet);
        Assert.Equal(new[]{flag,"--quiet","--json"},context.Parse().Words);
    }

    static string[] Split(string line) => Regex.Matches(line,"\"([^\"]*)\"|'([^']*)'|\\S+")
        .Select(m=>m.Groups[1].Success ? m.Groups[1].Value : m.Groups[2].Success ? m.Groups[2].Value : m.Value).ToArray();

    static void Parse(string text)
    {
        string[] words=Split(text.Replace("{{N}}","26").Replace("{N}","26"));
        if (words.Length<2 || words[0] is not ("gia" or "./gia")) throw Failure.Usage("Expected gia in "+text);
        if (words[1] is "test" or "bootstrap" or "publish-numbers")
        {
            if (!Read("gia").Contains("= "+words[1]+" ]")) throw Failure.Usage("Unknown launcher action in "+text);
            return;
        }
        if (!Parts.Commands.TryGetValue(words[1],out var entry)) throw Failure.Usage("Unknown command in "+text);
        var ctx=new Context(Root,words[1..]);
        if (ctx.HelpRequested) return;
        if (ctx.Command=="prompt") { Prompt.Parse(ctx); return; }
        foreach (var (flags,values) in Parsers(ctx.Command,entry))
        {
            Arguments args;
            try { args=ctx.Parse(flags,values); }
            catch (Failure e) when (e.Code==2) { continue; }
            if (CommandGuide.Group(ctx.Command) && args.Count!=0 && CommandGuide.Example(["gia",ctx.Command,args[0]])==null)
                throw Failure.Usage("Unknown action in "+text);
            if (ctx.Command is "prepare" or "fork" or "gate" or "verify" or "evidence" or "ratchet" or "stop" or "new" or "release")
                args.Require(1);
            if (ctx.Command=="gate" && !args.Has("sha")) throw Failure.Usage("A gate needs a fingerprint");
            if (ctx.Command=="release")
            {
                if (!args.Has("status") && !args.Has("preflight") && !args.Has("sha")) throw Failure.Usage("Missing SHA");
                if (args.Has("preflight") && ctx.Arguments.Any(a=>a.StartsWith("--") && a is not ("--preflight" or "--sha")))
                    throw Failure.Usage("Preflight takes only N and an optional --sha");
            }
            if (!Modes.TryGetValue(ctx.Command,out var verbs)) return;
            int i=ctx.Command is "build" or "save" || ctx.Command=="direct" && args.Words.FirstOrDefault()!="actions" ? 1 : 0;
            if (args.Count<=i || !verbs.Contains(args[i])) throw Failure.Usage("Missing or unknown action in "+text);
            if (ctx.Command=="direct" && args.Has("timing") && args[1]!="takes") throw Failure.Usage("Timing belongs to takes in "+text);
            return;
        }
        throw Failure.Usage("No matching argument parser for "+text);
    }

    [Theory]
    [InlineData("gia build 26 nonsense")]
    [InlineData("gia direct 26 shot offer --timing")]
    [InlineData("gia help --invented")]
    [InlineData("gia prepare 26 --wait")]
    [InlineData("gia save 26 tomorrow")]
    [InlineData("gia batch invent")]
    [InlineData("gia publish-now")]
    [InlineData("gia reference seed")]
    [InlineData("gia prompt keep")]
    [InlineData("gia prompt release 26")]
    [InlineData("gia prompt save 26")]
    [InlineData("gia prompt plan 26 --sha SHA")]
    [InlineData("gia verify")]
    [InlineData("gia gate 26")]
    [InlineData("gia release 26 --from nowhere")]
    [InlineData("gia release 26 --preflight --detach")]
    [InlineData("gia release 26 --force")]
    public void ACommandThatNoLongerExistsIsNoticed(string line) =>
        Assert.Equal(2,Assert.Throws<Failure>(()=>Parse(line)).Code);

    [Fact]
    public void ParseEveryExampleAndRepairWithoutPerformingItsAction()
    {
        int count=0;
        foreach (var cmd in Parts.Commands.Values.SelectMany(entry=>entry.Examples))
        {
            Parse(cmd);
            count++;
        }
        Assert.True(count>100);
        var ctx=new Context(Root,["explain"]);
        foreach (string line in Repairs.Catalogue.SelectMany(item=>item.Fixes))
            if (!line.StartsWith("git ",StringComparison.Ordinal)) Parse(Repairs.Fill(line,ctx,26));
    }
}
