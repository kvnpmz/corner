using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class BatchOperationsTests
{
    [Fact]
    public void OverlapDuplicateJobsAndUnknownMeters()
    {
        using var project=new ReleaseProject();
        var ctx=project.Film(16);
        var start=DateTimeOffset.Parse("2026-12-18T09:00:00-06:00");
        var batch=Data.Object(new {name="16-17",prepared=BatchStore.Iso(start),finished_at=BatchStore.Iso(start.AddSeconds(100)),
            peak_work_bytes=4096,initial_bytes=0});
        var empty=BatchOperations.Measure(ctx,batch);
        Assert.Null(empty["queue_job_seconds"]);
        Assert.Null(empty["repeated_candidates"]);
        Assert.Empty(BatchOperations.Advice(empty,null,0));
        void Job(int n,int seconds,string id)
        {
            double at=start.ToUnixTimeSeconds()+seconds;
            var row=new {ep=n,cmd="build",mode="candidate",result="ok",ts=start.AddSeconds(seconds+20).UtcDateTime.ToString("O"),
                resources=new {version=1,id,requested=at,completed=at+20,work_started=at+5,queue_seconds=5,
                    execution_seconds=15,total_seconds=20,activity=new object[]{
                        new {stage="picture",episode=n,mode="candidate",decision="render",seconds=8,sha=Files.Digest("movie")},
                        new {stage="cache",hits=5,misses=2},new {stage="verification",seconds=4,reused=3}}}};
            Telemetry.Append(Jobs.Events(ctx,n),row);
        }
        Job(16,1,"one");
        Job(16,1,"one");
        Job(17,4,"second");
        Job(16,30,"third");
        Job(16,200,"future");
        var data=BatchOperations.Measure(ctx,batch);
        Assert.Equal(3,data.I("jobs"));
        Assert.Equal(100,data.N("elapsed_seconds"));
        Assert.Equal(33,data.N("active_job_seconds"));
        Assert.Equal(15,data.N("queue_job_seconds"));
        Assert.Equal(24,data.N("render_encode_seconds"));
        Assert.Equal(12,data.N("verification_seconds"));
        Assert.Equal(15,data.I("cache_hits"));
        Assert.Equal(6,data.I("cache_misses"));
        Assert.Equal(1,data.I("repeated_candidates"));
        Assert.True(data.N("film_growth_bytes")>0);
        foreach (string meter in new[]{"tokens","credits","cost","reclaimed_bytes"}) Assert.Null(data[meter]);
        Assert.Single(BatchOperations.Advice(data,empty,0));
        Assert.Equal(2,BatchOperations.Advice(data,data,0).Length);
        var other=data.DeepClone().AsObject();
        other["schema"]=2;
        Assert.Single(BatchOperations.Advice(data,other,0));
    }
}
