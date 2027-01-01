using Reqnroll;
using System.Text.Json.Nodes;
using static Gia.Tests.BatchWorld;

namespace Gia.Tests;

[Binding]
public sealed class BatchControlTests : IDisposable
{
    static bool Available => Files.Regular(Path.Combine(Program.Home,"masters/part66.mp4"));
    BatchWorld w=null!;
    readonly List<ToolOutput> answers=[];
    string message="";
    int nested;
    public void Dispose() => w?.Dispose();

    static bool Gone(int id)
    {
        try { return File.ReadAllText($"/proc/{id}/stat").Split(") ")[1][0]=='Z'; }
        catch (IOException) { return true; }
    }

    [Given("finished films up to Part 6 and a batch that holds Parts 54 and 55")]
    public void Taken()
    {
        w=new();
        w.Ready();
        w.Set("guides/Prompts.md",File.ReadAllText(Files.Inside(Program.Home,"guides","Prompts.md")));
    }

    [When("the owner asks for the message that starts the next batch")]
    public void Ask() => message=w.Ok("prompt");

    [Then("the message names Parts 56 to 65 and the producing guide")]
    public void Named()
    {
        Assert.StartsWith($"Produce GIA Parts 56 to 65, following {w.Root}/guides/PRODUCING.md.\n",message);
        Assert.StartsWith("Produce GIA Parts 70 to 74 and 80 to 84, following ",w.Ok("prompt","70-74","and","80","to","84"));
        Assert.Equal(2,w.Run("prompt","70","to","78").Code);
    }

    [Then("nothing is reserved and no chat has started")]
    public void Untouched()
    {
        Assert.Equal(Name,Assert.Single(w.Plans.Everything()).S("name"));
        Assert.Empty(w.Rows("starts"));
        Assert.Empty(w.Calls());
    }

    void Begin(string flag,string value)
    {
        w=new(false);
        if (!Available) return;
        w.StandIns();
        w.Set(flag,value);
        w.TenClient("ten",Ten);
    }

    [Given("a ten-film batch at work with one chat in a session of its own")]
    public void Nested()
    {
        Begin("detach9102","yes");
        if (!Available) return;
        w.Until(()=>w.Rows("nested").Length==1,25,Ten);
        nested=int.Parse(w.Text("nested").Trim());
        Assert.False(Gone(nested));
    }

    [When("the owner stops the batch at once")]
    public void StopNow()
    {
        if (!Available) return;
        Assert.Contains("Stopping the chats now.",w.TenClient("stop",Ten,"--now"));
        w.Until(()=>!w.Runner.Running(Ten),25,Ten);
    }

    [Then("every chat has ended, including the one in its own session")]
    public void Ended()
    {
        if (!Available) return;
        w.Until(()=>Gone(nested),25,Ten);
        Assert.Equal("interrupted",w.Runner.Standing(Ten).Word);
        Assert.Null(w.Plans.Load(Ten)!.O("episodes").O("9102")["finished"]);
        Assert.All(w.Plans.Load(Ten)!.O("episodes"),k=>Assert.False(w.Store.Held("produce"+k.Key)));
    }

    [Then("a later run brings all ten films to review")]
    public void Resume()
    {
        if (!Available) return;
        w.Clear("detach9102");
        w.TenClient("run",Ten);
        var batch=w.Finish(Ten,90);
        Assert.All(batch.O("episodes"),k=>Assert.NotNull(k.Value!["finished"]));
        Assert.Equal(2,batch.O("episodes").O("9102").A("sessions").Count);
        Assert.Contains("10 of 10 review movies are ready",w.Report(Ten));
    }

    [Given("a ten-film batch at work with one slow chat")]
    public void Slow()
    {
        Begin("delay9101","5");
        if (!Available) return;
        w.Until(()=>w.Rows("sessions").Contains("9101"),25,Ten);
    }

    [When("the owner pauses the batch and starts it again before the chats finish")]
    public void Pause()
    {
        if (!Available) return;
        message=Assert.Throws<Failure>(()=>w.Runner.Drop(Ten)).Message;
        Assert.Contains("No new chat will start.",w.TenClient("stop",Ten));
        Assert.Contains("was already running",w.TenClient("run",Ten));
    }

    [Then("the batch goes on to ten review movies")]
    public void GoesOn()
    {
        if (!Available) return;
        var batch=w.Finish(Ten,90);
        Assert.All(batch.O("episodes"),k=>Assert.NotNull(k.Value!["finished"]));
        Assert.Equal(11,w.Rows("sessions").Length);
        Assert.Contains("has nothing left to do",w.TenClient("run",Ten));
    }

    [Then("it could not be dropped while it was running")]
    public void Kept()
    {
        if (!Available) return;
        Assert.Contains("is running",message);
        Assert.Empty(w.Runner.Drop(Ten));
        Assert.Empty(w.Plans.Everything());
    }

    [Given("a batch of two films planned with the earlier routine")]
    public void Earlier()
    {
        w=new();
        w.Ready();
    }

    [When("someone tries its commands and tries to run that batch")]
    public void Try()
    {
        w.Set("notes.txt","Put the lamp back on the desk.");
        foreach (var command in new string[][]{["prepare","56-57"],["check",Name],["produce","54"],["produce","54","write"],
            ["revise","54",w.At("notes.txt")],["run",Name]})
            answers.Add(w.Run(command));
    }

    [Then("each one is refused and no chat has started")]
    public void Refused()
    {
        Assert.Equal([2,2,2,2,1,3],answers.Select(a=>a.Code));
        Assert.All(answers.Take(4),a=>Assert.Contains("gia batch ten PARTS",a.Stdout));
        Assert.Contains("gia prompt iterate N --notes",answers[4].Stdout);
        Assert.Contains("earlier routine, which is retired",answers[5].Stdout);
        Assert.Empty(w.Rows("starts"));
        Assert.Equal("planned",w.Plans.Load(Name)!.S("state"));
    }

    [Then("the report of a batch finished that way can still be read")]
    public void Readable()
    {
        w.Finished();
        Assert.Contains("2 of 2 review movies are ready",w.Ok("report",Name));
        Assert.Contains("has nothing left to do",w.Ok("run",Name));
        Assert.Contains(Name+": finished",w.Ok("status"));
        Assert.Empty(w.Rows("starts"));
    }
}
