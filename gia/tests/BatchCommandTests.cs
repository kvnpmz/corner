using System.Diagnostics;
using System.Text.Json.Nodes;
using static Gia.Tests.BatchWorld;

namespace Gia.Tests;

public sealed class BatchCommandTests
{
    [Fact]
    public void FullBriefAndReportAreAvailableInBothTerminalAndJson()
    {
        using var w=new BatchWorld();
        string text=w.Ok("prepare","54","to","55","--lanes","1/1/0");
        Assert.Contains("# Brief for the next batch",text);
        Assert.Contains("NEXT: fill in",text);
        Assert.Contains(File.ReadAllText(w.InBatch(BatchPages.Brief)),text);
        Assert.DoesNotContain("more lines (use --json)",text);
        string Head(string s) => s[..s.LastIndexOf("RESULT ",StringComparison.Ordinal)];
        JsonObject Answer(params string[] args) => JsonNode.Parse(w.Ok([..args,"--json"])).Obj();
        var json=Answer("prepare",Name,"--lanes","1/1/0");
        Assert.True(json.B("ok"));
        Assert.Equal(15,json.A("summary").Count);
        Assert.Equal(Head(text),json.S("text"));
        Assert.Equal(json.S("text"),string.Join('\n',json.A("lines").Strings())+"\n");
        Assert.Contains("5 Men argue (called out, agency)",w.Ok("stories"));
        var refused=w.Run("check",Name);
        Assert.Equal(1,refused.Code);
        Assert.Contains("the direction has 0 words",refused.Stdout);
        Files.Write(w.InBatch(BatchPlans.Plan),Plan);
        Assert.Contains($"NEXT: gia batch run {Name}",w.Ok("check",Name));
        Assert.Contains("works in the background",w.Ok("run",Name));
        int polls=0;
        ToolOutput seen;
        while ((seen=w.Run("watch",Name,"--minutes","0.1")).Code==5)
        {
            Assert.Contains($"NEXT: gia batch watch {Name}",seen.Stdout);
            Assert.True(++polls<20);
        }
        Assert.Equal(0,seen.Code);
        Assert.Contains($"NEXT: gia batch report {Name}",seen.Stdout);
        w.Finish();
        string report=w.Ok("report",Name);
        Assert.Contains("2 of 2 review movies are ready",report);
        Assert.Equal(Head(report),Answer("report",Name).S("text"));
        Assert.Contains(Name+": finished",w.Ok("status"));
        Assert.Contains("has nothing left",w.Ok("run",Name));
        Assert.Single(w.Ok("status",Name,"--quiet").Split('\n',StringSplitOptions.RemoveEmptyEntries));
    }

    [Fact]
    public void ACollectionRequiresTheExplicitFlagAndGoesToTheIsolatedGatewayOnly()
    {
        using var w=new BatchWorld(false);
        w.Capture(w.Now.AddDays(-3));
        var stale=w.Run("refresh");
        Assert.Equal(5,stale.Code);
        Assert.Contains("Please run gia numbers",stale.Stdout);
        Assert.Equal(1,w.Run("refresh","--collect").Code);
        Assert.False(File.Exists(w.At("collection")));
        var desktop=w.Client("refresh");
        Assert.Contains("background",stale.Stdout);
        w.Set("realkevbase_analytics/desktop.json","{\"firefox_profile\":\"Fixture\",\"youtube_channel\":\"UC"+new string('x',22)+"\"}");
        w.Set(".mozilla/firefox/profiles.ini","[Profile0]\nName=Fixture\nIsRelative=1\nPath=test.default");
        Assert.Contains("Please run gia numbers",Call(desktop).Stdout);
        w.Set(".mozilla/firefox/test.default/cookies.sqlite","fake");
        desktop.Environment["REEL_ANALYTICS_PROFILE"]=w.At("missing");
        Assert.Contains("Please run gia numbers",Call(desktop).Stdout);
        desktop.Environment.Remove("REEL_ANALYTICS_PROFILE");
        var before=Call(desktop);
        Assert.Equal(5,before.Code);
        Assert.Contains("refresh --collect",before.Stdout);
        Assert.False(File.Exists(w.At("collection")));
        desktop.ArgumentList.Add("--collect");
        var result=Call(desktop);
        Assert.Equal(0,result.Code);
        Assert.Contains("desktop fixture",result.Stdout);
        Assert.Equal(new[]{"numbers"},w.Rows("requests"));
        Assert.False(File.Exists(w.At("desktop-invocation")));
        w.Capture(w.Now.AddHours(-1));
        Assert.Contains("new enough",w.Ok("refresh"));
        Assert.Single(w.Rows("requests"));
    }

    [Fact]
    public async Task TheRequestIsVisibleWhileTheCommandWaitsForANewCapture()
    {
        using var w=new BatchWorld(false);
        w.Capture(w.Now.AddDays(-2));
        using var child=Process.Start(w.Client("refresh","--wait",".06"))!;
        child.StandardInput.Close();
        using var limit=new CancellationTokenSource(TimeSpan.FromSeconds(12));
        string? first=await child.StandardOutput.ReadLineAsync(limit.Token);
        string? request=await child.StandardOutput.ReadLineAsync(limit.Token);
        Assert.Contains("2 days ago",first);
        Assert.Contains("Please run gia numbers",request);
        Assert.False(child.HasExited);
        w.Capture(w.Now.AddHours(-1));
        string rest=await child.StandardOutput.ReadToEndAsync(limit.Token);
        await child.WaitForExitAsync(limit.Token);
        Assert.Equal(0,child.ExitCode);
        Assert.Contains("All platforms are new",rest);
        Assert.DoesNotContain("Please run",rest);
        Assert.False(File.Exists(w.At("collection")));
    }

    [Fact]
    public void MisuseCannotStartChatOrCollector()
    {
        using var w=new BatchWorld(false);
        foreach (var command in new string[][]{
            [],["invalid"],["ask","--measure","attention"],["describe"],["prepare"],["run"],
            ["learn","--collect"],["watch","54","--minutes","never"],["produce","54","bad"],["produce","0"],
            ["question","example"],["link","54","youtube","yt0054"],["status","54","55"],["replay","--into",w.At("old")]})
            Assert.Equal(2,w.Run(command).Code);
        Assert.Empty(w.Rows("requests"));
        Assert.Empty(w.Calls());
    }
}
