using System.Security.Cryptography;
using Reqnroll;

namespace Gia.Tests;

[Binding]
public sealed class StorageTests
{
    [Fact]
    [Then("a low volume holds the batch before a reservation or render")]
    public void HoldsBeforeWork()
    {
        using var sample=new ReleaseProject();
        Files.Write(sample.At("gia.toml"),"[storage]\nreserve_mib=2000000000\n");
        var ctx=sample.Film(16);
        var disk=new Storage(ctx);
        var estimate=disk.Plan(10,5,2);
        Assert.False(estimate.fits);
        Assert.Throws<Failure>(()=>disk.RequireBatch(10,5,2));
        Assert.Throws<Failure>(()=>disk.Admit(true));
        Assert.False(Directory.Exists(ctx.Film));
        Files.Write(sample.At("gia.toml"),"[limits]\nrender_slots=2\n[storage]\nfilms_mib=1\n");
        disk=new Storage(sample.Film(16));
        Assert.Equal(2,disk.Plan(10,5,2).renderers);
        Assert.False(disk.Plan(10,5,2).fits);
        Assert.True(disk.Plan(10,5,2).temporary<estimate.temporary);
    }

    [Fact]
    public void OneInodeAndNoLinkedDirectoryTraversal()
    {
        using var sample=new ReleaseProject();
        Files.Write(sample.At("films/16/demo"),"one");
        ProcessTool.Run("ln",["films/16/demo","films/16/again"],sample.Root).Require("ln");
        Directory.CreateSymbolicLink(sample.At("films/16/outside"),sample.At("house"));
        var usage=new Storage(sample.Film(16)).Films()[16];
        Assert.Equal(3,usage.logical);
        Assert.Equal(1,usage.excluded);
        Assert.True(usage.shared>0);
    }

    [Fact]
    public void OnlyVerifiedDecodesExpire()
    {
        using var sample=new ReleaseProject();
        Files.Write(sample.At("gia.toml"),"[storage]\nspeech_mib=1\nauto_trim=1\nretain_days=1\n");
        var ctx=sample.Film(16);
        string file=sample.At("library/vo/cache/original.wav");
        Files.Write(file,"original");
        string key=Files.Digest("decoder"+Files.Sha(file));
        var data=new byte[1024*1024];
        Convert.FromHexString(key).CopyTo(data,0);
        SHA256.HashData(data.AsSpan(0,data.Length-32),data.AsSpan(data.Length-32));
        string target=sample.At(".build/cache/speech",key[..2],key);
        Files.Write(target,"");
        File.WriteAllBytes(target,data);
        Assert.Equal(-1,DecodeRetention.MakeRoom(ctx,"decoder",4096));
        File.SetLastWriteTimeUtc(target,DateTime.UtcNow.AddDays(-2));
        using (File.OpenRead(target)) Assert.Equal(-1,DecodeRetention.MakeRoom(ctx,"decoder",4096));
        Files.Write(file,"changed");
        Assert.Equal(-1,DecodeRetention.MakeRoom(ctx,"decoder",4096));
        Files.Write(file,"original");
        Assert.True(DecodeRetention.MakeRoom(ctx,"decoder",4096)>0);
        Assert.False(File.Exists(target));
        Assert.True(File.Exists(file));
    }

    [Fact]
    [Then("only verified leftovers can be staged, restored and explicitly removed")]
    public void RecoveryPreservesEvidence()
    {
        using var sample=new ReleaseProject();
        string sha=ReleaseProject.Sha(16),relative="out/versions/"+sha+".mp4";
        var ctx=sample.Ready(16,c=>{
            Files.Write(Path.Combine(c.Film,relative),"candidate16");
            Files.Write(Path.Combine(c.Out,"work/early/still.png"),"history");
            Files.Write(Path.Combine(c.Out,"work/workprint.mp4"),"protected");
        });
        DeliveryTests.Run(ctx).Execute();
        Result Call(params string[] args) => Cleanup.Run(new Context(sample.Root,["cleanup",..args]));
        Cleanup.Item[] Rows() => ((List<Cleanup.Item>)Call("--preview").Data["items"]!).ToArray();
        var version=Rows().Single(r=>r.path==relative);
        Assert.Equal("redundant",version.category);
        Assert.Equal("within retention",version.reason);
        Files.Write(sample.At("gia.toml"),"[storage]\nretain_days=0\n");
        var rows=Rows();
        var history=rows.Single(r=>r.category=="historical");
        Assert.NotEmpty(rows.Single(r=>r.path.EndsWith("workprint.mp4")).reason);
        Assert.DoesNotContain(rows,r=>r.path.Contains("evidence"));
        string original=sample.At("films/16/out/discard",relative);
        using (Locks.Film(ctx,16)) Assert.Throws<Failure>(()=>Call("stage","16",version.id));
        using (File.OpenRead(original)) Assert.Throws<Failure>(()=>Call("stage","16",version.id));
        Files.Write(original,"candidate17");
        Assert.Throws<Failure>(()=>Call("stage","16",version.id));
        Files.Write(original,"candidate16");
        Assert.Equal(0,Call("stage","16",version.id).Data["reclaimed_bytes"]);
        Call("stage","16",version.id);
        Assert.False(File.Exists(original));
        Call("restore","16",version.id);
        Assert.Equal(sha,Files.Sha(original));
        Call("stage","16",history.id);
        Assert.Throws<Failure>(()=>Call("delete","16",history.id,"--sha",sha));
        Call("restore","16",history.id);
        Call("stage","16",version.id);
        Assert.Throws<Failure>(()=>Call("delete","16",version.id));
        Call("delete","16",version.id,"--sha",sha);
        Assert.Equal(sha,Files.Sha(sample.At("masters/part16.mp4")));
        Durable.Verify(ctx,16,Files.Load(sample.At("masters/part16.checks.json")).Obj());
    }
}
