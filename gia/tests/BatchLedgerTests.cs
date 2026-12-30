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
        var numbers=Data.Object(new {fresh=true});
        Assert.NotEmpty(ledger.Lessons(found,numbers));
        Assert.Empty(ledger.Lessons(found,Data.Object(new {fresh=false})));
        foreach (var question in found.O("questions")) question.Value.Obj()["strength"]="mixed";
        Assert.Empty(ledger.Lessons(found,numbers));
    }
}
