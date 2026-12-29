using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Inspect a film and make the limits of review visible")]
public sealed class LookCommandRepairSteps : IDisposable
{
    readonly ReviewProject p=new();
    readonly ViewerDouble viewer=new();
    readonly List<string> chats=[],reports=[],movies=[];
    string Folder=>p.Ctx.PathTo(".build","batch","part54");
    string finished="";

    public void Dispose()=>p.Dispose();

    [Given("a batch finished a film and the viewer calls a sleeve broken")]
    public void Finished()
    {
        p.Ctx.Episode=54;
        Directory.CreateDirectory(p.Check("."));
        p.MovieFile();
        viewer.Arm=[2,3];
        Assert.Null(ViewingRepair.Done(p.Ctx,Folder,()=>p.Sha));
    }

    [When("the batch goes on")]
    public void Continue()
    {
        finished=ViewingRepair.Run(p.Ctx,Folder,
            ()=>{ movies.Add(p.Sha); return viewer.Run(p); },
            ()=>Assert.IsType<string>(viewer.Run(p,"--repair").Data["notes"])+"\nRESULT ok cmd=look",
            note=>$"Continue {p.Ctx.Settings.Text("series.name")} Part 54 with the notes below.\n"+File.ReadAllText(note),
            (name,message)=>
            {
                Assert.Equal("Continue Goon Intelligence Agency Part 54",name);
                chats.Add(message);
                viewer.Arm=[];
                p.MovieFile("blue");
            },
            ()=>p.Sha,reports.Add);
    }

    [Then("a fresh filmmaking chat gets the finding and makes the review movie again")]
    public void Repair()
    {
        string prompt=Assert.Single(chats);
        Assert.StartsWith("Continue Goon Intelligence Agency Part 54 with the notes below.",prompt);
        Assert.Contains("Gus, right sleeve and hand",prompt);
        Assert.Contains("The sleeve ends in a hollow ring",prompt);
        Assert.DoesNotContain("RESULT",prompt);
        Assert.Equal(p.Sha,finished);
        Assert.Equal(finished,ViewingRepair.Done(p.Ctx,Folder,()=>p.Sha));
    }

    [Then("the new movie is looked at too")]
    public void Again()
    {
        Assert.Equal(2,movies.Count);
        Assert.NotEqual(movies[0],movies[1]);
        Assert.Equal(finished,movies[1]);
        Assert.Equal(2,viewer.Calls.Count);
        Assert.Contains("found none",Assert.Single(Viewing.Tell(p.Ctx,54)));
    }

    [Then("whatever is still broken after two repairs goes into the report")]
    public void Twice()
    {
        int tries=0;
        viewer.Arm=[2,3];
        p.MovieFile("yellow");
        string sha=ViewingRepair.Run(p.Ctx,Folder,()=>viewer.Run(p),
            ()=>Assert.IsType<string>(viewer.Run(p,"--repair").Data["notes"]),
            file=>"Continue Part 54.\n"+File.ReadAllText(file),
            (_,message)=>{ Assert.Contains("Gus",message); p.MovieFile(++tries==1 ? "green" : "magenta"); },
            ()=>p.Sha,reports.Add);
        Assert.Equal(2,tries);
        Assert.Equal(5,viewer.Calls.Count);
        Assert.Equal(p.Sha,sha);
        Assert.Contains("after two repairs",reports.Last());
        Assert.Contains("Still broken at 0:01",Assert.Single(Viewing.Tell(p.Ctx,54)));
    }

    [Then("a batch that was interrupted still has every film looked at")]
    public void Restart()
    {
        foreach (int part in new[] {54,55})
        {
            string output=p.Ctx.PathTo(".build","batch","part"+part);
            int looks=0;
            string sha=Files.Digest(part.ToString());
            string Run()=>ViewingRepair.Run(p.Ctx,output,()=>
            {
                if (++looks==1) throw new OperationCanceledException();
                return new Result().Note("A fresh viewer found none.");
            },()=>throw new InvalidOperationException(),_=>throw new InvalidOperationException(),
                (_,_)=>throw new InvalidOperationException(),()=>sha,reports.Add);
            Assert.Throws<OperationCanceledException>(Run);
            Assert.Null(ViewingRepair.Done(p.Ctx,output,()=>sha));
            Assert.Equal(sha,Run());
            Assert.Equal(2,looks);
            Assert.Equal(sha,ViewingRepair.Done(p.Ctx,output,()=>sha));
        }
    }

    [Then("no chat is sent to repair a film without hearing what is broken")]
    public void NoNotes()
    {
        int sent=0;
        string sha=ViewingRepair.Run(p.Ctx,Folder,()=>viewer.Run(p),()=>"RESULT fail cmd=look",_=>"Continue with a repair.",
            (_,_)=>sent++,()=>p.Sha,reports.Add);
        Assert.Equal(0,sent);
        Assert.Equal(p.Sha,sha);
        Assert.Equal("there is no list of what to repair",reports.Last());
    }
}
