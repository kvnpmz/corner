using Reqnroll;
using System.Text.Json.Nodes;

namespace Gia.Tests;

[Binding]
public sealed partial class BatchStoryTests
{
    const string Setup="Gus needs the prison transport back before roll call.";
    const string Payoff="Marv paid bail with lotion so Gus is stuck driving.";
    const string Brief=Setup+"\n"+Payoff+"\n### Fixed\n“Goon before noon?”";
    const string Script=Setup+"\n"+Payoff+"\n**G / van** Goon before noon?\n**M / cash** Lotion posts bail.\n**G / bill** You paid with 4 bottles?\n**M / close** You drive the van. I have a plan.";
    static JsonObject Proof() => Data.Object(new {
        setup=Setup,payoff=Payoff,problem="Goon before noon?",rule="Lotion posts bail.",turn="You paid with 4 bottles?",rhyme="You drive the van. I have a plan.",
        stakes="Roll call gives the empty van a deadline.",causes="Lotion is the only legal tender at the jail.",
        referents="Gus addresses Marv directly over the receipt.",numbers="The receipt and the line agree on 4 bottles.",
        deadpan="Marv barely looks up when Gus objects.",laugh="The mastermind has outsourced driving to his hostage."
    });

    [Then("the spoken cause and closing rhyme must survive the brief and timed cut")]
    [Fact]
    public void Protected()
    {
        void Check(string script,string brief=Brief) => BatchStory.Script(script,brief,Proof());
        foreach (var replacement in new[]{("Goon","Sleep"),("4","four"),("4","4-"),("**M / close","**G / close"),
            ("Lotion posts bail.","He does it."),("I have a plan.","No plan."),("4 bottles","5 bottles")})
            Assert.Throws<Failure>(()=>Check(Script.Replace(replacement.Item1,replacement.Item2)));
        Assert.Throws<Failure>(()=>Check(Script,Brief.Replace("bail","rent")));
        Check(Script);
        Check(Script.Replace(" / close"," / close-1"));
        Assert.Throws<Failure>(()=>Check(Script.Replace(" / close"," / close.1")));
        var cues=Data.Array(Script.Split('\n').Skip(2).Select((s,i)=>new {end=100+i*100,text=s.Split("**")[2].Trim()}));
        BatchStory.Script(Script,Brief,Proof(),cues);
        cues[0]!["end"]=450;
        Assert.Throws<Failure>(()=>BatchStory.Script(Script,Brief,Proof(),cues));
    }

    [Fact]
    public void CheckpointBindsScriptAndLimitsRepairs()
    {
        using var w=new BatchWorld();
        var story=new BatchStory(w.Store,912);
        w.Store.Save(story.Marker,new {});
        w.Set("films/912/brief.md",Brief);
        w.Set("films/912/out/story.json",Proof().ToJsonString());
        w.Set("films/912/script.md",Script.Replace("Goon","Rest"));
        Assert.Throws<Failure>(()=>story.Record("script"));
        w.Set("films/912/script.md",Script);
        story.Record("script");
        story.Check("script");
        w.Set("films/912/script.md",Script.Replace("4","7"));
        Assert.Throws<Failure>(()=>story.Check("script"));
        Assert.Throws<Failure>(()=>story.Record("script"));
        w.Set("films/912/script.md",Script+"\nEarlier.");
        Assert.Contains("Held",Assert.Throws<Failure>(()=>story.Record("script")).Message);
    }

    [Fact]
    public void BlindTrialHasNoBrief()
    {
        Assert.Equal("After one listen, what is the problem, why does it happen, what changes at the end and what did you have to guess?",BatchStory.Blind);
        Assert.False(Routine(5,0,10));
        Assert.False(Routine(8,1,10));
        Assert.False(Routine(6,0,9));
        Assert.True(Routine(6,0,10));
    }

    static bool Routine(int catches,int alarms,int heard) => catches>=6 && alarms==0 && heard==10;

    [Fact]
    public void OriginalCutsHaveIndependentKeys()
    {
        string home=Program.Home,root=Path.GetFullPath(Path.Combine(home,"../backups"));
        if (!Directory.Exists(Path.Combine(root,"gia-salvage-61-66-20261230-1028"))) return;
        string[] causes=["Marv pretends for lotion in his regular voice","control","Marv locked himself out and needs his own code","control",
            "wrong chat sends the map to town","form has no photo","time proves Keith is the spy","Gus needs a wanted poster",
            "a shooter cannot aim while looking away","Marv serves Gus’s sentence because Gus freed him from the prison van"];
        List<string> lines=[];
        int catches=0,misses=0,alarms=0,heard=0;
        foreach (int n in Enumerable.Range(57,10))
        {
            string folder=n switch {
                57=>"gia-overnight-20261230/57",58 or 60=>$"gia-astra-20261230-0842/{n}",
                59=>"gia-part59-20261230-0942/59",_=>$"gia-salvage-61-66-20261230-1028/films/{n}" };
            string movie=Path.Combine(root,folder,"out/candidate.mp4"),sha=Files.Sha(movie);
            Assert.Contains(sha,File.ReadAllText(Path.ChangeExtension(movie,"sha256")));
            Assert.Equal(sha,Files.Load(Path.Combine(root,folder,"out/checks/review-packet.json")).Obj().O("candidate").S("sha256"));
            var released=Files.Sha(Path.Combine(home,$"masters/part{n}.mp4"));
            bool control=causes[n-57]=="control";
            Assert.Equal(control,sha==released);
            string answer=Path.Combine(home,".build","listener-"+sha+".json");
            if (File.Exists(answer))
            {
                var row=Files.Load(answer).Obj();
                Assert.Equal(BlindQuestion,row.S("question"));
                Assert.NotEmpty(row.S("response"));
                Assert.NotEmpty(row.S("comparison"));
                Assert.Equal(1,row.I("listens"));
                bool flagged=row["flagged"].Bool();
                if (control) alarms+=flagged ? 1 : 0;
                else if (flagged) catches++;
                else misses++;
                heard++;
            }
            lines.Add($"{n} {sha} {released} {causes[n-57]} {movie}");
        }
        lines.Insert(0,$"Catches {catches}, misses {misses}, alarms {alarms}, missing {10-heard}. Routine {Routine(catches,alarms,heard)}");
        Files.Write(Path.Combine(home,".build","listener-pilot.txt"),string.Join("\n",lines));
    }

    const string BlindQuestion=BatchStory.Blind;
}
