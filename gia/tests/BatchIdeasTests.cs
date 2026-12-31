using System.Text.Json.Nodes;

namespace Gia.Tests;

internal sealed partial class BatchWorld
{
    public const string Device="Trying to hide an embarrassing purchase forces someone to prove it happened.";
    public const string Personal="Gus brings a pelican to the laundromat.";
    public const string Overlays="library/instagram/overlays.csv";
    public string Concepts => Files.Inside(workspace,"instagram_ideas","videos","_corner_index","concepts.json");

    public void Inspiration()
    {
        Set("guides/IDEAS.md",$"## My ideas\n* {Personal}\n* Finished personal idea. (Part 8)\n\n## Ideas from Instagram\n1. A used joke. (Part 9)");
        Set(Overlays,""""
            id,filename,status,unreadable_flag,overlay_text
            used,first.mp4,ok,no,Past idea
            hidden,second.mp4,ok,yes,Illegible
            barred,third.mp4,ok,no,Unsuitable
            repeat,fourth.mp4,ok,no,Another film
            signal,private.mp4,ok,no,"PRIVATE CAPTION, ""what
            is your receipt for?"""
            """");
        Files.Save(Concepts,new[]{
            new {id="signal",corner_fit=4,why_it_works=Device,joke_type="exposure",adaptation="Unpublished adaptation",shortlist_rank=0},
            new {id="used",corner_fit=5,why_it_works="Past turn",joke_type="past",adaptation="Old",shortlist_rank=1},
            new {id="hidden",corner_fit=5,why_it_works="Unclear",joke_type="other",adaptation="Hidden",shortlist_rank=0},
            new {id="barred",corner_fit=5,why_it_works="Barred",joke_type="bad",adaptation="Do not adapt: unsuitable",shortlist_rank=0},
            new {id="repeat",corner_fit=4,why_it_works="Recycled",joke_type="old",adaptation="Already a film: Part 7",shortlist_rank=0}
        });
    }
}

public sealed class BatchIdeasTests
{
    [Fact]
    public void ChangedRowsRefreshWithoutRewritingUnchangedInputsOrFrozenChoices()
    {
        using var w=new BatchWorld();
        w.Inspiration();
        string guide=w.Text("guides/IDEAS.md"),source=w.Text(BatchWorld.Overlays);
        var batch=w.Plans.Prepare([54,55],"1/1/0").Batch;
        string id=Files.Digest("instagram:signal");
        var sample=batch.O("ideas");
        Assert.Equal(2,sample.Count);
        Assert.Equal(BatchWorld.Personal,sample.First().Value.Obj().S("owner_idea"));
        Assert.Contains(BatchWorld.Device,sample.O(id).S("mechanism"));
        Assert.Contains("question",sample.O(id).S("mechanism"));
        foreach (string hidden in new[]{"PRIVATE CAPTION","private.mp4","signal","Unpublished adaptation","Past turn","Finished personal"})
            Assert.DoesNotContain(hidden,sample.ToJsonString());
        string path=w.Store.PathAt("inspiration.json");
        var before=w.Store.Load(path)!;
        var stamp=File.GetLastWriteTimeUtc(path);
        new BatchAnswers(w.Store).Learn();
        Assert.Equal(stamp,File.GetLastWriteTimeUtc(path));
        Assert.Equal(source,w.Text(BatchWorld.Overlays));
        var changed=Files.Load(w.Concepts).Arr();
        changed.Add(Data.Object(new {id="next",corner_fit=4,joke_type="switch",why_it_works="A refusal becomes an audition."}));
        Files.Save(w.Concepts,changed);
        w.Set(BatchWorld.Overlays,source+"next,new.mp4,ok,no,PRIVATE CAPTION two");
        new BatchAnswers(w.Store).Learn();
        var after=w.Store.Load(path)!;
        Assert.Equal(before.I("paired")+1,after.I("paired"));
        Assert.True(JsonNode.DeepEquals(before.O("ideas")[id],after.O("ideas")[id]));
        w.Set(BatchWorld.Overlays,source.Replace("what\nis your receipt for?","what if\nnobody asks"));
        new BatchAnswers(w.Store).Learn();
        var latest=w.Store.Load(path)!;
        Assert.Equal(2,latest.O("ideas").Count);
        Assert.Contains("suspicion",latest.O("ideas").O(id).S("mechanism"));
        Assert.True(JsonNode.DeepEquals(sample,w.Plans.Load(BatchWorld.Name)!["ideas"]));
        Assert.Equal(guide,w.Text("guides/IDEAS.md"));
    }
}
