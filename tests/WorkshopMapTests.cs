namespace Gia.Tests;

public sealed class WorkshopMapTests : IDisposable
{
    readonly string root = Directory.CreateTempSubdirectory("shared-map-").FullName;
    string Map => Path.Combine(root,"REPO_MAP.txt");
    void Put(string file,string text) => Files.Write(Files.Inside(root,file),text);
    Context ContextFor(params string[] args) => new(root,["workshop","map",..args]);
    Result Run(params string[] args) => Workshop.Run(ContextFor(args));

    public WorkshopMapTests()
    {
        Put("gia.toml","");
        Put("house/place.lua","function place(x,y) return x+y end\n");
        Put("films/7/set.lua","function older(f) return f end\n");
        Put("films/8/set.lua","error('never run this')\nfunction newest(f) return f end\n");
        Put("films/8/out/sample.lua","function private_copy() end");
        Put("films/8/media/picture.lua","function unlisted() end");
    }

    public void Dispose() => Directory.Delete(root,true);

    [Fact]
    public void WriteOnlyWhenSharedDeclarationsChange()
    {
        var missing = Run("--check");
        Assert.Equal(1,missing.Code);
        Assert.Contains("missing",Assert.Single(SharedMap.Check(ContextFor())));
        Assert.False(File.Exists(Map));
        Assert.Contains("wrote",Assert.Single(Run().Summary));
        var data = File.ReadAllBytes(Map);
        Assert.Equal(RepoMap.Build(ContextFor()).Text,File.ReadAllText(Map));
        var past = DateTime.UtcNow.AddDays(-3);
        File.SetLastWriteTimeUtc(Map,past);
        var stamp = File.GetLastWriteTimeUtc(Map);
        Put("house/place.lua","\nfunction place(x,y) return x-y end\n");
        Put("films/7/set.lua","function change() end");
        Directory.Delete(Path.Combine(root,"films","8"),true);
        Assert.Equal(0,Run("--check").Code);
        Assert.Contains("unchanged",Assert.Single(Run().Summary));
        Assert.Equal(stamp,File.GetLastWriteTimeUtc(Map));
        Assert.Empty(SharedMap.Check(ContextFor()));
        Put("house/place.lua","function raised(x,y) return x+y end\n");
        var stale = Run("--check");
        Assert.Equal(1,stale.Code);
        Assert.Contains("out of date",Assert.Single(stale.Errors));
        Assert.Contains(stale.Summary,line => line.StartsWith('-') && line.Contains("place("));
        Assert.Contains(stale.Summary,line => line.StartsWith('+') && line.Contains("raised("));
        Assert.Equal(data,File.ReadAllBytes(Map));
        Assert.Equal(stamp,File.GetLastWriteTimeUtc(Map));
        Assert.Equal(0,Run().Code);
        Assert.Empty(SharedMap.Check(ContextFor()));
        Assert.Empty(Directory.GetFiles(root,".REPO_MAP*"));
    }

    [Fact]
    public void SelectOnlyOneFilmWithoutTouchingTheSharedCopy()
    {
        Assert.Equal(0,Run().Code);
        var saved = File.ReadAllBytes(Map);
        var stamp = File.GetLastWriteTimeUtc(Map);
        var seven = Run("7");
        var eight = Run("8","--json");
        string first = Assert.IsType<string>(seven.Data["content"]);
        string other = Assert.IsType<string>(eight.Data["content"]);
        Assert.Contains("films/7/set.lua: 1 older",first);
        Assert.Contains("films/8/set.lua: 2 newest",other);
        Assert.DoesNotContain("newest",first);
        Assert.DoesNotContain("older",other);
        Assert.DoesNotContain("sample.lua",other);
        Assert.DoesNotContain("picture.lua",other);
        Assert.Equal(2,Assert.Throws<Failure>(() => Run("8","--check")).Code);
        Assert.Equal(2,Assert.Throws<Failure>(() => Run("9")).Code);
        using var output = new StringWriter();
        Assert.Equal(0,Program.Dispatch(root,["workshop","map","7"],output));
        Assert.StartsWith(first+"RESULT ok cmd=workshop ep=7",output.ToString());
        Assert.Equal(saved,File.ReadAllBytes(Map));
        Assert.Equal(stamp,File.GetLastWriteTimeUtc(Map));
    }

    [Fact]
    public void CheckAndWriteRejectLinkedOrNonFileTargets()
    {
        string target = Path.Combine(root,"keep");
        File.WriteAllText(target,"protected");
        File.CreateSymbolicLink(Map,target);
        Assert.NotEmpty(SharedMap.Check(ContextFor()));
        Assert.NotEqual(0,Run().Code);
        Assert.NotNull(new FileInfo(Map).LinkTarget);
        Assert.Equal("protected",File.ReadAllText(target));
        File.Delete(Map);
        Directory.CreateDirectory(Map);
        Assert.NotEmpty(SharedMap.Check(ContextFor()));
        Assert.NotEqual(0,Run().Code);
        Assert.True(Directory.Exists(Map));
    }

    [Fact]
    public void OversizeMapLeavesTheLastGoodCopyAlone()
    {
        Assert.Equal(0,Run().Code);
        var data = File.ReadAllBytes(Map);
        for (int i=0;i<180;i++) Put("house/"+new string('x',150)+i+".lua","return {}");
        foreach (var answer in new[] { Run("--check"),Run() })
        {
            Assert.Equal(1,answer.Code);
            Assert.Contains("4000",Assert.Single(answer.Errors));
        }
        Assert.Equal(1,Assert.Throws<Failure>(() => Run("8")).Code);
        Assert.Equal(data,File.ReadAllBytes(Map));
    }

    [Fact]
    public void CheckShowsAtMostFortyLinesAndRewritingPreservesTheMode()
    {
        Put("REPO_MAP.txt",string.Join('\n',Enumerable.Range(0,120)));
        if (!OperatingSystem.IsWindows()) File.SetUnixFileMode(Map,(UnixFileMode)416);
        var check = Run("--check");
        Assert.Equal(40,Assert.IsType<string[]>(check.Data["diff"]).Length);
        Assert.Equal(0,Run().Code);
        if (!OperatingSystem.IsWindows()) Assert.Equal((UnixFileMode)416,File.GetUnixFileMode(Map));
        Assert.Equal(0,Run("--check").Code);
    }
}
