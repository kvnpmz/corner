using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Rehearse the studio between films")]
public sealed class CycleSteps : IDisposable
{
    readonly PlanningProject project=new(19);
    Context original => project.Ctx;
    Context copy=null!;
    string work="",take="";
    Dictionary<string,string> snapshot=[];
    Cycle.Stamp[] before=[];
    JsonObject verify=null!;
    public void Dispose()=>project.Dispose();

    [Given("a film with a locked recording and a previous review")]
    public void Film()
    {
        foreach (string name in new[]{"set","scene","sound","checks","voices","helper"})
            Files.Write(project.FileAt(name+".lua"),"return {}\n");
        Files.Write(project.FileAt("script.md"),"G: Hello.\n");
        Files.Write(project.FileAt("card.md"),"# Part 19 • Hello\n");
        Files.Write(project.FileAt("media/flag.png"),"staged image");
        Files.Write(project.FileAt("out/candidate_19.mp4"),"previous review");
        Files.Write(project.FileAt("out/checks/release/approval.json"),"old receipt");
        Files.Write(project.FileAt("out/saved-times.json"),"[]");
        Files.Write(project.FileAt("out/take-decisions.json"),"{\"choices\":{}}");
        take="library/vo/cache/selected.wav";
        Files.Write(original.PathTo(take),"simulated speech");
        Files.Write(original.PathTo("library/vo/cache/spare.wav"),"alternate");
        Files.Save(project.FileAt("out/approved.json"),new { greeting=new[]{"first",take,Files.Sha(original.PathTo(take))}});
        File.AppendAllText(original.PathTo("gia.toml"),$"[limits]\nlock_dir = \"{original.PathTo("shared")}\"\ncache_dir = \"{original.PathTo("shared-cache")}\"\n");
        Files.Write(original.PathTo("another/set.lua"),"return {wall=true}\n");
        snapshot=project.Snapshot();
    }

    string Work()
    {
        string path=original.PathTo(".build","cycles",Path.GetRandomFileName());
        Directory.CreateDirectory(path);
        return path;
    }

    [When("the rehearsal overlays a different set and tries the current sound")]
    public void Copy() => copy=Cycle.Project(original,work=Work(),19,"another",true);

    [Then("the private copy contains the chosen take and none of the review or approval")]
    public void Check()
    {
        Assert.Equal("return {wall=true}\n",File.ReadAllText(Files.Inside(copy.Film,"set.lua")));
        Assert.Equal("return {}\n",File.ReadAllText(Files.Inside(copy.Film,"helper.lua")));
        Assert.Equal("staged image",File.ReadAllText(Files.Inside(copy.Film,"media/flag.png")));
        Assert.Equal("current",Files.Load(Files.Inside(copy.Out,"take-decisions.json")).Obj().S("speech_trim"));
        Assert.Equal("simulated speech",File.ReadAllText(copy.PathTo(take)));
        Assert.False(File.Exists(copy.PathTo("library/vo/cache/spare.wav")));
        Assert.False(Files.SameFile(copy.PathTo(take),original.PathTo(take)));
        Assert.False(File.Exists(Files.Inside(copy.Out,"candidate_19.mp4")));
        Assert.False(File.Exists(Files.Inside(copy.Out,"checks/release/approval.json")));
        Assert.Equal(copy.PathTo(".build/locks"),Locks.Folder(copy));
        Assert.Equal("",copy.Settings.Text("limits.cache_dir"));
        Assert.Equal(copy.Root,Repository.Git(copy,"rev-parse","--show-toplevel"));
        Assert.Equal("Private rehearsal",Repository.Git(copy,"log","-1","--format=%s"));
        Assert.Equal("production",Contracts.State(copy,19).Item1);
        Assert.Equal(snapshot,project.Snapshot().Where(p=>!p.Key.StartsWith(work+"/",StringComparison.Ordinal))
            .ToDictionary());
    }

    [Given("a review movie, checksum and record from the rehearsal")]
    public void Record()
    {
        Film();
        Copy();
        string movie=Files.Inside(copy.Out,"candidate_19.mp4");
        Files.Write(movie,"new private review");
        Files.Write(Files.Inside(copy.Out,"candidate.sha256"),Files.Sha(movie)+"  candidate.mp4");
        Files.Write(Files.Inside(copy.Out,"checks/evidence-index.json"),"{}");
        before=Cycle.Output(copy);
        verify=Data.Object(new { result="ok",sha=Files.Sha(movie),passed=11,reused=9,skipped=0,total=11 });
    }

    [When("verification reuses all except the two checks that must run")]
    public void Repeated() => Cycle.Same(before,Cycle.Output(copy),verify);

    [Then("touching any output, changing the movie or losing a reusable check fails the rehearsal")]
    public void Changed()
    {
        for (int i=0;i<3;i++)
        {
            var changed=Cycle.Output(copy);
            changed[i]=changed[i] with { Modified=changed[i].Modified+1 };
            Assert.Throws<Failure>(()=>Cycle.Same(before,changed,verify));
        }
        foreach (var (key,value) in new Dictionary<string,JsonNode> { ["reused"]=8,["sha"]="different",["skipped"]=1,["result"]="incomplete" })
        {
            var broken=verify.DeepClone().AsObject();
            broken[key]=value;
            Assert.Throws<Failure>(()=>Cycle.Same(before,Cycle.Output(copy),broken));
        }
        Files.Write(Files.Inside(copy.Out,"candidate_19.mp4"),"the wrong picture");
        Assert.Throws<Failure>(()=>Cycle.Same(before,Cycle.Output(copy),verify));
        File.Delete(Files.Inside(copy.Out,"candidate.sha256"));
        Assert.Throws<Failure>(()=>Cycle.Output(copy));
    }

    internal void CompareTrims()
    {
        Film();
        File.Delete(original.PathTo(take));
        Wave.WriteMono(original.PathTo(take),Enumerable.Range(0,48000).Select(i=>
            (float)(Math.Sin(2*Math.PI*i/120)*(i/480 is >=30 and <70 ? .56 : i/480 is >=24 and <30 ? .008 : 0))).ToArray());
        string hash=Files.Sha(original.PathTo(take));
        Files.Save(project.FileAt("out/approved.json"),new { greeting=new[]{"first",take,hash}});
        var line=Data.Object(new { id="greeting",path=take,sha256=hash });
        var saved=Cycle.Project(original,Work(),19,null,false);
        var current=Cycle.Project(original,Work(),19,null,true);
        var old=Voicebank.Samples(saved,line);
        var revised=Voicebank.Samples(current,line);
        Assert.True(old.Length<revised.Length);
        Assert.Equal(Sound.Wav(original.PathTo(take),SpeechTrim.Core),old);
        Assert.Equal(Sound.Wav(original.PathTo(take)),revised);
        Assert.Equal(hash,Files.Sha(original.PathTo(take)));
        Assert.Equal("{}",Files.Load(project.FileAt("out/take-decisions.json")).Obj().O("choices").ToJsonString());
    }

    internal void DefaultLeavesTheSavedTrimAndRefusesUnsafeOrBrokenInputs()
    {
        Film();
        var saved=Cycle.Project(original,Work(),19,null,false);
        Assert.Equal(File.ReadAllText(project.FileAt("out/take-decisions.json")),
            File.ReadAllText(Files.Inside(saved.Out,"take-decisions.json")));
        Assert.Throws<Failure>(()=>Cycle.Project(original,saved.Root,19,null,false));
        Assert.Throws<Failure>(()=>Cycle.Project(original,Work(),19,"../elsewhere",false));
        Files.Write(original.PathTo("another/gia.toml"),"[series]\nname = \"forged\"");
        Assert.Throws<Failure>(()=>Cycle.Project(original,Work(),19,"another",false));
        File.Delete(original.PathTo("another/gia.toml"));
        File.CreateSymbolicLink(original.PathTo("another/linked.lua"),project.FileAt("scene.lua"));
        Assert.Throws<Failure>(()=>Cycle.Project(original,Work(),19,"another",false));
        Files.Write(original.PathTo(take),"other speech");
        Assert.Throws<Failure>(()=>Cycle.Project(original,Work(),19,null,false));
        Assert.Equal("previous review",File.ReadAllText(project.FileAt("out/candidate_19.mp4")));
        Assert.Equal("old receipt",File.ReadAllText(project.FileAt("out/checks/release/approval.json")));
    }

    internal void BadArgumentsAndMissingSourcesStartNoBuild()
    {
        Film();
        foreach (string[] args in new string[][] { [],["19","--with"],["19","--unknown"],["a"],["19","--with","missing"] })
            Assert.Equal(2,project.Run(["workshop","cycle",..args]).Code);
        Assert.Equal(3,project.Run("workshop","cycle","20").Code);
        File.Delete(project.FileAt("scene.lua"));
        Assert.Equal(3,project.Run("workshop","cycle","19").Code);
        Assert.Empty(Directory.EnumerateDirectories(original.PathTo(".build/cycles")));
        Assert.False(Directory.Exists(original.PathTo("shared")));
    }
}

public sealed class CycleTests
{
    [Fact]
    public void TheSoundOptionKeepsAQuietLeadInWithoutChangingTheRecording()
    {
        using var scenario=new CycleSteps();
        scenario.CompareTrims();
    }

    [Fact]
    public void DefaultLeavesTheSavedTrimAndRefusesUnsafeOrBrokenInputs()
    {
        using var scenario=new CycleSteps();
        scenario.DefaultLeavesTheSavedTrimAndRefusesUnsafeOrBrokenInputs();
    }

    [Fact]
    public void BadArgumentsAndMissingSourcesStartNoBuild()
    {
        using var scenario=new CycleSteps();
        scenario.BadArgumentsAndMissingSourcesStartNoBuild();
    }
}
