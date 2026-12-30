using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class ClearanceTests
{
    static JsonObject ShortScene()
    {
        var scene = BusinessFilm.Scene("{}");
        scene["end"] = 4;
        return scene;
    }

    [Fact]
    public void TheGatePublishesBeforeFailureAndOnlyReusesTheRequestedReport()
    {
        using var film = new ClearanceFilm();
        var ctx = film.Context;
        string path = Path.Combine(ctx.Out, "checks/clearance.json");
        var log = new List<string>();
        using (var play = film.Open(ShortScene()))
        {
            var report = Clearance.Run(play, log: log.Add);
            Assert.Empty(report.A("cases"));
            Assert.True(JsonNode.DeepEquals(Files.Load(path), report));
            Assert.Equal(Files.Sha(Path.Combine(ctx.Out, "direction.json")), report.S("direction"));
            Assert.StartsWith("PASS clearance 4 figure frames over 4 frames", Assert.Single(log));
            string receipt = Files.Sha(path);
            log.Clear();
            Clearance.Run(play, reuse: receipt, log: log.Add);
            Assert.Contains("REUSE clearance", log);
            log.Clear();
            Clearance.Run(play, reuse: receipt, fresh: true, log: log.Add);
            Assert.DoesNotContain("REUSE clearance", log);
            File.AppendAllText(path, " ");
            log.Clear();
            Clearance.Run(play, reuse: receipt, log: log.Add);
            Assert.DoesNotContain("REUSE clearance", log);
        }
        using var broken = film.Open(ShortScene(), checks: "return {floor=.03}");
        log.Clear();
        var error = Assert.Throws<Failure>(() => Clearance.Run(broken, log: log.Add));
        Assert.Contains("clearance found 1 problem.", error.Message);
        Assert.Contains(log, text => text.StartsWith("FAIL clearance frames 0-3 M shoes and floor"));
        Assert.Equal("sole", Assert.Single(Files.Load(path).Obj().A("cases")).Obj().S("kind"));
        string digest = Files.Sha(path);
        using var stopped = new CancellationTokenSource();
        stopped.Cancel();
        Assert.ThrowsAny<OperationCanceledException>(() => Clearance.Run(broken, cancel: stopped.Token));
        Assert.Equal(digest, Files.Sha(path));
    }

    [Fact]
    public void AVisibleSkippedActorNeedsAReasonOrAnExportedTestFunction()
    {
        using var film = new ClearanceFilm();
        using (var scene = film.Open(ShortScene(), checks: "return {unaudited={M='see test_shoes'}}"))
        {
            var (report, warnings) = Clearance.Survey(scene);
            Assert.Empty(report.O("figures"));
            Assert.Contains("there is no function test_shoes", Assert.Single(warnings));
        }
        using (var scene = film.Open(ShortScene(), checks:
            "return {unaudited={M='see test_shoes'},test_shoes=function(play) assert(play) end}"))
        {
            scene.Staging.Story();
            Assert.Empty(Clearance.Survey(scene).Warnings);
        }
        using (var scene = film.Open(ShortScene(), checks: "return {unaudited={M='not physical'}}"))
            Assert.Empty(Clearance.Survey(scene).Warnings);
    }

    [Fact]
    public void TheStairAndSplitFloorHooksUseTheWholeShoe()
    {
        using var film = new ClearanceFilm();
        using var play = film.Open(ShortScene(), checks: """
            local function floor(key,frame,shoes)
                assert(key=="M" and shoes.count>0)
                if frame==0 then return {kind="steps",tread=.1,rise=.05} end
                if frame==1 then return {kind="split",z=.1,before=.02,after=-.1} end
                if frame==2 then return shoes.car end
                return 0
            end
            return {floor=floor}
            """);
        var (report, warnings) = Clearance.Survey(play);
        Assert.Empty(warnings);
        Assert.Equal("function", report.S("floor"));
        var worst = report.O("figures").O("M").O("worst").A("sole");
        Assert.Equal(2, worst[1].Int());
        Assert.Equal(-Cabin.Floor, worst[0].Num(), 6);
        var cases = Assert.Single(MeshChecks.Cases(report)).Obj();
        Assert.Equal("sole", cases.S("kind"));
        Assert.Equal(2, cases.I("worst"));
        Assert.Contains("203.0 mm", cases.S("text"));
    }

    [Fact]
    public void ADeclaredLuaPairJoinsTheAutomaticCoverage()
    {
        using var film = new ClearanceFilm();
        var input = BusinessFilm.Cup();
        input.A("actions").Add(new JsonArray("take", "M", "hand", 20,
            Data.Object(new { side = "R", to = "cup", grip = "rim" })));
        using var play = film.Open(input, """
            return {props={cup=function(m,f)
                m:lathe(O,{{0,0},{0,.04},{.1,.04},{.1,0}},"ffffff","grain",24)
            end}}
            """, """
            local d=require("house.drawing")
            return {cast={M="marv"},crossings=function(frame,people)
                local a=d.shape(function(m) m:box(O,{1,1,1},"ffffff") end)
                local b=d.shape(function(m) m:box({.544,0,0},{.1,.1,.1},"ffffff") end)
                return {{"hand",b,"wall",a,.004}}
            end}
            """);
        var (report, warnings) = Clearance.Survey(play, [60]);
        Assert.Empty(warnings);
        Assert.Equal(6, report.I("pairs"));
        Assert.Equal("hand", report.A("declared")[0].Obj().S("first"));
        Assert.StartsWith("frame 60: hand and wall overlap 6.0 mm", Assert.Single(MeshChecks.Findings(report)));
        var rows = Clearance.Contacts(play, 61);
        Assert.Equal(6, rows.Count);
        Assert.Equal("hand / wall", rows[^1].Obj().S("pair"));
        Assert.Equal(6, rows[^1].Obj().N("mm"));
        Assert.Equal(4, rows[^1].Obj().N("give"));
    }
}
