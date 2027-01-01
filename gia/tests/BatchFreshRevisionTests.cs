using Reqnroll;
using System.Text.Json.Nodes;
using static Gia.Tests.BatchWorld;

namespace Gia.Tests;

[Binding]
public sealed class BatchFreshRevisionTests : IDisposable
{
    static bool Available => Files.Regular(Path.Combine(Program.Home,"masters/part66.mp4"));
    readonly BatchWorld w=new(false);
    JsonObject before=null!,after=null!;
    public void Dispose() => w.Dispose();

    [Given("a finished ten-film batch past its deadline, an earlier guide and a page retired since")]
    public void Finished()
    {
        if (!Available) return;
        w.StandIns();
        w.TenClient("ten",Ten);
        before=w.Finish(Ten,90);
        foreach (var (_,entry) in before.O("episodes"))
        {
            Assert.NotNull(entry!["finished"]);
            entry["until"]=DateTimeOffset.UtcNow.AddHours(-1).ToUnixTimeSeconds();
        }
        before["deadline"]=DateTimeOffset.UtcNow.AddHours(-1).ToUnixTimeSeconds();
        before.O("rules")["guides/MASTER.md"]=Files.Digest("earlier owner rule");
        before.O("rules")["guides/WRITE_ALONE.md"]=Files.Digest("a page of the earlier routine");
        w.Plans.Save(before);
    }

    [When("the owner requests fresh revisions of two exact cuts")]
    public void Revise()
    {
        if (!Available) return;
        var request=new JsonObject();
        foreach (string part in new[]{"9102","9105"})
            request[part]=Data.Object(new {sha256=before.O("episodes").O(part).O("finished").S("sha256"),
                notes="Give the starter a second beat.",recurring="gunshot"});
        var wrong=request.DeepClone();
        wrong["9105"]!["sha256"]=new string('0',64);
        w.Set("fresh.json",wrong.ToJsonString());
        string file=w.At("fresh.json");
        var reply=BatchCommand.Run(new Context(Program.Home,["--project",w.Root,"batch","revise","9102,9105",file,"--fresh"]),TextWriter.Null);
        Assert.Contains("SHA-256",Assert.Single(reply.Errors));
        Assert.True(JsonNode.DeepEquals(before,w.Plans.Load(Ten)));
        w.Set("fresh.json",request.ToJsonString());
        w.TenClient("revise","9102,9105",file,"--fresh");
        after=w.Finish(Ten,90);
        w.TenClient("revise","9102,9105",file,"--fresh");
    }

    [Then("only the two requested cuts change and the original production limits stay recorded")]
    public void Verify()
    {
        if (!Available) return;
        foreach (var key in new[]{"rules","reference","deadline","plan_sha","budget"})
            Assert.True(JsonNode.DeepEquals(before[key],after[key]),key);
        Assert.Equal(before.I("calls")+2,after.I("calls"));
        Assert.Equal(after.I("calls"),w.Rows("sessions").Length);
        foreach (var (n,original) in before.O("episodes"))
        {
            var now=after.O("episodes").O(n);
            if (n is not ("9102" or "9105")) { Assert.True(JsonNode.DeepEquals(original,now)); continue; }
            Assert.Equal(original.Obj().N("until"),now.N("until"));
            var history=Assert.Single(now.O("revisions")).Value.Obj();
            Assert.True(history.N("until")>now.N("until"));
            Assert.True(history.N("until")>after.N("deadline"));
            Assert.Equal(history.N("until"),now.A("sessions").Last().Obj().N("until"));
            Assert.True(JsonNode.DeepEquals(original!["finished"],history["before"]));
            Assert.NotEqual(history.O("before").S("sha256"),now.O("finished").S("sha256"));
            Assert.Contains("gunshot",now.O("finished").A("recurring").Strings());
            Assert.Equal("revision",now.A("sessions").Last().Obj().S("role"));
        }
        Assert.False(Directory.Exists(w.At("masters")));
    }
}
