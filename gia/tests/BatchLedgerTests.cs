using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class BatchLedgerTests
{
    [Fact]
    public void LateResultsAndReservations()
    {
        using var w=new BatchWorld(false);
        w.History();
        w.Set("guides/IDEAS.md","## My ideas\n* The clock betrays the cover.");
        var ledger=new BatchLedger(w.Store);
        var first=w.Plans.Prepare([9101],"0/0/1").Batch;
        first["contract"]=BatchTen.Contract;
        ledger.Snapshot(first);
        string id=first.O("ideas").Single().Key;
        var mine=first.O("episodes").O("9101");
        mine["idea"]=id;
        string sha=Files.Digest("stand-in\n");
        mine["finished"]=Data.Object(new {sha256=sha});
        first["state"]="finished";
        w.Plans.Save(first);
        ledger.Update(first);
        string file=w.InBatch("production.json","9101");
        Assert.Empty(Files.Load(file).Obj().A("released"));
        w.Set("masters/part9101.mp4","stand-in");
        w.Set("masters/part9101.md",sha);
        w.Set("masters/part9101.checks.json",Data.Object(new {episode=9101,approval=new {approved_sha256=sha},verified=new {master_sha256=sha}}).ToJsonString());
        var next=w.Plans.Prepare([9102],"0/0/1").Batch;
        next["contract"]=BatchTen.Contract;
        ledger.Snapshot(next);
        Assert.False(next.O("ideas").ContainsKey(id));
        Assert.Equal(9101,Files.Load(file).Obj().A("released").Single().Int());
        var time=File.GetLastWriteTimeUtc(file);
        ledger.Update(first);
        Assert.Equal(time,File.GetLastWriteTimeUtc(file));
        var found=w.Store.Load(w.InBatch(BatchLearn.Findings,"9102"))!;
        var numbers=next.O("numbers");
        Assert.NotEmpty(ledger.Lessons(found,numbers));
        Assert.Empty(ledger.Lessons(found,Data.Object(new {fresh=false})));
        foreach (var question in found.O("questions")) question.Value.Obj()["strength"]="mixed";
        Assert.Empty(ledger.Lessons(found,numbers));
    }

    [Fact]
    public void OnlyCurrentEvidenceCanSupportContradictOrStrengthenAdvice()
    {
        using var w=new BatchWorld(false);
        var ledger=new BatchLedger(w.Store);
        static JsonObject Result(string platform,string grade,double luck,bool yes) => Data.Object(new
        {
            platform,grade,luck,share=yes ? .8 : .2,yes_median=yes ? 8 : 2,no_median=5,won=yes ? 8 : 2,pairs=10,days=4
        });
        var youtube=Result("youtube","clear",.03,true);
        var instagram=Result("instagram","likely",.09,true);
        var tiktok=Result("tiktok","clear",.001,false);
        tiktok["tested_side"]="yes";
        var entry=Data.Object(new {strength="mixed",if_yes="Try this",if_no="Avoid this",measure="share"});
        entry["platforms"]=new JsonArray(youtube,instagram,tiktok);
        var found=new JsonObject {["questions"]=new JsonObject {["test"]=entry}};
        JsonArray Lessons(params string[] sites)
        {
            var readings=BatchPosts.Sites.Select(s=>new BatchCapture(s,"","",w.Now.AddHours(sites.Contains(s) ? -1 : -15),""));
            return ledger.Lessons(found,new BatchFresh(w.Store).State(readings));
        }
        string before=found.ToJsonString();
        var pair=Assert.Single(Lessons("youtube","instagram")).Obj();
        Assert.Equal("fair",pair.S("confidence"));
        Assert.Equal(["youtube","instagram"],pair.A("platforms").Strings());
        Assert.DoesNotContain("TikTok",pair.S("evidence"));
        Assert.Empty(Lessons("youtube","tiktok"));
        Assert.Empty(Lessons("youtube"));
        Assert.Empty(Lessons("instagram"));
        Assert.Empty(Lessons());
        var only=Assert.Single(Lessons("tiktok")).Obj();
        Assert.Equal("Avoid this",only.S("change"));
        Assert.Contains("TikTok",only.S("evidence"));
        Assert.Equal(before,found.ToJsonString());
        instagram["yes_median"]=5;
        Assert.Empty(Lessons("youtube","instagram"));
        instagram["yes_median"]=8;
        entry["guide"]="no";
        Assert.Empty(Lessons("youtube","instagram"));
    }
}
