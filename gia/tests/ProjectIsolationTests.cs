namespace Gia.Tests;

public sealed class ProjectIsolationTests
{
    [Fact]
    public void SamePartInTwoProjectsHasSeparateOutputsAndOneStudioPool()
    {
        using var studio=new ReleaseProject();
        Files.Write(studio.At("gia.toml"),"[limits]\nrender_slots=1\nvoice_slots=1\ntranscribe_slots=1\n");
        Context Project(string name)
        {
            string root=studio.At(name);
            Files.Write(Path.Combine(root,"gia.toml"),"[limits]\nrender_slots=42\nvoice_slots=0\n");
            return new Context(studio.Root,["--project",root,"build","33"]) {Episode=33};
        }
        var a=Project("one");
        var b=Project("two");
        using var film=Locks.Film(a,33);
        using var other=Locks.Film(b,33);
        Files.Write(Path.Combine(a.Out,"candidate.mp4"),"first");
        Files.Write(Path.Combine(b.Out,"candidate.mp4"),"second");
        Assert.Equal("first",File.ReadAllText(Path.Combine(a.Out,"candidate.mp4")));
        Assert.Throws<Failure>(()=>Project("films/33"));
        Assert.Equal(1,Resources.Request(a,"build","candidate").I("slots"));
        Assert.Equal(1,Resources.Request(b,"build","voices").I("slots"));
        foreach (string pool in new[]{"render","voice","transcribe"})
        {
            bool waiting=false;
            using (Resources.Reserve(a,pool,42,1,()=>false,_=>{}))
            {
                Assert.True(Locks.Held(b,pool+"-0"));
                Assert.Throws<Failure>(()=>Resources.Reserve(b,pool,0,.05,()=>false,s=>waiting=s!=null));
                Assert.True(waiting);
            }
            using var recovered=Resources.Reserve(b,pool,1,1,()=>false,_=>Assert.Fail());
            Assert.True(Locks.Held(a,pool+"-0"));
        }
    }

    [Fact]
    public void RejectsMissingMutatedAndUnapprovedFiles()
    {
        using var studio=new ReleaseProject();
        const string asset="library/cast/marv.npz";
        var expected=new Dictionary<string,string>{{asset,Files.Digest("approved")}};
        Files.Write(studio.At("library/cast_sh2/marv.glb"),"approved");
        Assert.Throws<Failure>(()=>ProductionLibrary.Check(studio.Root,expected));
        Files.Write(studio.At(asset),"experiment");
        Assert.Throws<Failure>(()=>ProductionLibrary.Check(studio.Root,expected));
        Files.Write(studio.At(asset),"approved");
        ProductionLibrary.Check(studio.Root,expected);
        Files.Write(studio.At("library/cast/marv-new.npz"),"experiment");
        Assert.Throws<Failure>(()=>ProductionLibrary.Check(studio.Root,expected));
        Assert.Equal(Files.Digest("approved"),expected[asset]);
    }
}
