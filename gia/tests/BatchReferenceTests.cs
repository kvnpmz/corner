namespace Gia.Tests;

public class BatchReferenceTests
{
    [Fact]
    public void LegacyCannotSubstituteForCurrent()
    {
        using var w=new BatchWorld();
        w.Set("library/cast_sh2/marv.glb","historical");
        Assert.Contains("library/cast/marv.npz",Assert.Throws<Failure>(()=>BatchReference.Pin(w.Root)).Message);
        var actor=Figure.Create("M",66);
        Assert.Equal("marv.npz",actor.Design.Head);
        Assert.Equal("eyeM",actor.Design.EyeMap);
        Assert.Equal("Mfront",actor.Design.CoatMap);
        Assert.Equal("study",actor.Design.Hair);
    }

    [Fact]
    public void DirectingChaptersChangeTheExistingSnapshotWithoutAddingKeys()
    {
        using var w=new BatchWorld();
        const string index="guides/DIRECTING.md",chapter="guides/Directing-Sound.md";
        var before=w.Plans.Guides();
        w.Set(index,"[Sound](Directing-Sound.md)");
        Assert.Contains(chapter,Assert.Throws<Failure>(()=>w.Plans.Guides()).Message);
        w.Set(chapter,"First version");
        var first=w.Plans.Guides();
        Assert.Equal(before.Keys().Order(),first.Keys().Order());
        w.Set(chapter,"New version");
        Assert.NotEqual(first.S(index),w.Plans.Guides().S(index));
    }

    [Fact]
    public void ReleasedReferenceAndAdviceAreSeparate()
    {
        var home=Program.Home;
        Assert.Contains("MASTER.md > this brief > CONTRACT.md",BatchReference.Rules);
        if (!File.Exists(Path.Combine(home,"masters/part66.mp4"))) return;
        var pins=BatchReference.Pin(home);
        Assert.Equal(27,pins.Count(x=>x.Key.StartsWith("library/vo/")));
        Assert.DoesNotContain(pins,k=>k.Key.EndsWith(".glb"));
        using var w=new BatchWorld();
        w.Set("guides/MASTER.md","original");
        var batch=Data.Object(new {reference=pins,rules=w.Plans.Guides()});
        BatchReference.Current(batch,w.Plans,home);
        w.Set("guides/MASTER.md","changed");
        Assert.Contains("MASTER.md",Assert.Throws<Failure>(()=>BatchReference.Current(batch,w.Plans,home)).Message);
    }
}
