using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using Reqnroll;
using static Gia.Tests.AuditProject;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Let an operator or assistant act on reliable local state")]
public sealed class AuditSteps : IDisposable
{
    readonly AuditProject p=new();
    Dictionary<string,(long,string)> before=[];
    string chat="",text="",priorRows="";
    JsonObject data=[];
    JsonObject Facts=>data.O("films").O("26");
    public void Dispose()=>p.Dispose();

    static void Check(JsonObject facts,object values)
    {
        foreach (var (name,value) in Data.Object(values))
        {
            Assert.True(facts.ContainsKey(name),name);
            if (value.IsNumber()) Assert.True(Math.Abs(value.Num()-facts.N(name))<.0005,$"{name} expected {value}, got {facts[name]}");
            else Assert.True(JsonNode.DeepEquals(facts[name],value),$"{name} expected {value}, got {facts[name]}");
        }
    }

    [Given("a batch of released films with their archives and chats")]
    public void Batch()=>before=p.Snapshot();

    [When("the auditor runs \"corner metrics --audit\" for the batch with a draft")]
    public void Write()
    {
        var preview=p.Run(0,"metrics","--audit","26");
        Assert.Contains(preview.A("summary").Strings(),s=>s.Contains("not started, --draft writes it",StringComparison.Ordinal));
        Assert.Equal(before,p.Snapshot());
        data=p.Run(0,"metrics","--audit","26","--draft");
        text=File.ReadAllText(p.Draft);
    }

    [Then("one new report appears in benchmarks with its tables filled in and its open judgments marked")]
    public void Started()
    {
        Assert.Equal("started",data.S("report"));
        Assert.Equal(Regex.Count(text,@"\bWRITE\b"),data.I("open"));
        Assert.True(data.I("open")>=10);
        Assert.DoesNotMatch(@"\{[A-Z]+\}|None|nan\b",text);
        Assert.Contains("Late Bus",text);
        Assert.Contains("**12.7**",text);
        Assert.Equal(text,File.ReadAllText(p.Report));
    }

    [Then("no film, archive, chat database or metrics record changes")]
    public void ReadOnly()
    {
        var after=p.Snapshot();
        Assert.Equal(["benchmarks/AUDIT-26.md"],after.Keys.Except(before.Keys));
        Assert.True(after.Remove("benchmarks/AUDIT-26.md"));
        Assert.Equal(before,after);
    }

    [Then("repeating the command never overwrites a report that somebody has worked on")]
    public void Kept()
    {
        Files.Write(p.Draft,"Finished by hand.\n");
        data=p.Run(0,"metrics","--audit","26","--draft");
        Assert.Equal(("kept",0),(data.S("report"),data.I("open")));
        Assert.Equal("Finished by hand.\n",File.ReadAllText(p.Draft));
    }

    [Then("a batch in which nothing can be measured is an error")]
    public void Empty()
    {
        Assert.Contains("Part 30: not released yet",p.Run(1,"metrics","--audit","30-31").A("errors")[0].Str());
        p.Run(2,"metrics","--draft");
        p.Run(2,"metrics","--audit","26-");
    }

    [Given("a chat that begins by making the film")]
    public void Production()=>chat="production";
    [Given("a fresh chat with notes or the approval")]
    public void Approval()=>chat="approval";
    [Given("a planning chat, or another job on the film")]
    public void Planning()=>chat="planning";
    [Given("the owner's next question after the release")]
    public void Later()=>chat="later";
    [Given("an audit of the film")]
    public void Self()=>chat="audit";

    [When("the auditor measures that film")]
    [When("the auditor measures its active time")]
    [When("the auditor measures its production")]
    public void Measure()
    {
        data=p.Measure();
        text=File.ReadAllText(p.Report);
    }

    [Then("its rounds are measured up to the one that released it")]
    public void Rounds()
    {
        Assert.Equal("production",chat);
        Check(Facts,new {title="Late Bus",goose="`MADE26`",rounds=3,messages=3,notes=1,active=760d/60,first_round=10,notes_min=100d/60,
            release_min=1,waiting=1300d/60,asleep=0});
    }

    [Then("its rounds are measured as part of the same production")]
    public void Multiple()
    {
        Assert.Equal("approval",chat);
        Check(data.O("against").O("25"),new {goose="`MADE25`, `SENT25`",rounds=2,active=400d/60,release_min=100d/60,notes=0,input=5900,code=7,copied=0});
        Assert.Contains("| 26 R2 · Marv should wait / a little longer. |",text);
    }

    [Then("its rounds are left out, with the chat named in the report")]
    public void Extra()
    {
        Assert.Equal("planning",chat);
        Assert.Contains("planning sessions: `PLAN26`",text);
        Assert.Contains("helper sessions: `HELP26`",text);
        Assert.Equal("`MADE26`",Facts.S("goose"));
    }

    [Then("its rounds are left out, with their number in the report")]
    public void Excluded()
    {
        Assert.Equal("later",chat);
        Assert.Contains("1 round after the release left out",text);
        Assert.DoesNotContain("funniest",File.ReadAllText(p.PathTo(".cache/audit-26/part26.txt")));
        Check(Facts,new {rounds=3,messages=3,output=2350});
    }

    [Then("its rounds are ignored")]
    public void Ignored()
    {
        Assert.Equal("audit",chat);
        Assert.DoesNotContain("LOOK26",text);
        Assert.DoesNotContain("LOOK26",data.ToString());
        Assert.Equal(3,Facts.I("rounds"));
    }

    [Given("a film whose voices stood in a queue and whose review movie rendered beside another film")]
    public void Queue()
    {
        var voices=Audit.Logged(p.PathTo("archive/part26")).First();
        Assert.Equal(("voices",60,180),(voices.Kind,voices.Queued,voices.Secs));
        Assert.Equal(200,Assert.Single(Audit.Logged(p.PathTo("archive/part27"))).Queued);
    }

    [Then("every second is either thinking or a wait for one named kind of work, with builds first")]
    public void Active()
    {
        Check(Facts,new {blocked=372d/60,thinking=388d/60,voice_secs=180,speech=6,run_min=7,copies=1,copies_failed=0,
            to_copy=260d/60,handover=100d/60,alone="—",shared="240",together=100d/60});
        foreach (var row in new[]{"| Waiting on full copies that passed | 4.0 |","| Waiting on voices, take lock and prep | 1.3 |",
            "| Waiting on the queue for a free slot | 0.3 |","| Waiting on the release | 0.3 |","| 180 | 6.0 | 30.0 |"})
            Assert.Contains(row,text);
    }

    [Then("queued time is neither work of the job nor a build beside another one")]
    public void Overlap()
    {
        Check(Facts,new {queued=1,building=4});
        Assert.Contains("pass, handed over 1.7 min later | 240 | 60 / 140 / 40 | 100 / 0 | 27 copy |",text);
        Assert.Contains("not part of this batch: Part 27",text);
        (double,double)[] spans=[(1,6),(2,8),(4,7),(12,14)];
        Assert.Equal([9d,5d,2d,0d],Enumerable.Range(0,4).Select(n=>Audit.Clock(spans,n)));
    }

    [Then("a call that only asked about a running job is told apart from one that also did something")]
    public void Looks()
    {
        Check(Facts,new {steps=9,calls=6,waits=1,input=157000,cached=115000,uncached=42000,output=2350,peak=23000,cold=10500,images=2,
            looks=1,looks_running=1,carried_looks=0,look_input=15000});
        var c=new AuditCall(Data.Object(new {a=5,b=6,wait=1,round=1,name="exec"}));
        var s=new AuditShell(Data.Object(new {a=5.1,b=6,round=1,cmd="cat engine/hands.py; date"}));
        Audit.Label(new AuditTrace {Calls=[c],Shells=[s]},[new AuditJob { A=0,B=60,Secs=60 }]);
        Assert.Equal(("read",true),(c.Typ,c.Also));
    }

    [Given("a film with cues, untouched starter files, lines from an earlier film and code of its own")]
    public void Sources()
    {
        Assert.True(File.Exists(p.PathTo("archive/part26/prepare.py")));
        Assert.Contains("def pose",File.ReadAllText(p.PathTo("archive/part25/staging.py")));
        Assert.Contains("def pose",File.ReadAllText(p.PathTo("archive/part26/staging.py")));
    }

    [Then("cues at named moments, reused lines, new lines and programming calls are counted apart")]
    public void Counts()=>Check(Facts,new {shots=3,named_shots=1,fixed_cameras=1,moving_cameras=1,own_cameras=1,cues=2,named_cues=1,tuned_cues=1,
        placed_actors=2,idle_actors=1,lines=2,takes=5,code=10,copied=6,new_code=4,programming_calls=1,programming_output=1000,
        programming_share=1000d/2350,programming_min=10d/60});

    [Then("a small helper that two films named differently shows up as one recurring need")]
    public void Recurring()
    {
        foreach (var (n,name) in new[]{(26,"axis"),(27,"clock")})
            Files.Write(p.PathTo($"archive/part{n}/mix.py"),$"import numpy as np\n\n\ndef {name}(n, rate):\n    return np.arange(n) / rate\n\n\ndef design(at):\n    return {name}(at, 2)\n");
        Files.Write(p.PathTo("corner/engine/sound.py"),"def axis(n):\n    return n\n");
        text=new AuditCode(p.Ctx).Recurring([26,27],[26,27]);
        Assert.Contains("| `axis`, `clock`, `lamp` | 26, 27 | 6 | `np.arange` | `sound.axis` |",text);
        Assert.DoesNotContain("design",text);
    }

    [Then("whether that code belongs in the engine is left open for the auditor")]
    public void Open()=>Assert.EndsWith("| WRITE |",text);

    [Given("an earlier report with baseline rows and ranked advice")]
    public void Earlier()
    {
        string header="| Film | Active min | Round 1 min | Steps | Input M | Output k | Images | CLI min | Failed candidates | Pre-checks | Previews | Your messages |\n";
        string head=header+"|"+string.Concat(Enumerable.Repeat("---|",12))+"\n";
        string Row(int n,string value,string bold="")=>"| "+string.Join(" | ",new[]{$"Part {n}"}.Concat(Enumerable.Repeat(value,11)).Select(x=>bold+x+bold))+" |\n";
        Files.Write(p.PathTo("benchmarks/AUDIT-23.md"),head+Row(23,"old"));
        Files.Write(p.PathTo("benchmarks/AUDIT-23-25.md"),head+Row(23,"new")+Row(25,"x","**")+
            "\n## Ranked savings\n\n| # | Change | Where | Evidence | Effort |\n|---|---|---|---|---|\n| 1 | One voice job at a time | Runner | 3 min per film | Small |\n");
        priorRows=Row(23,"new")+Row(25,"x");
    }

    [When("the auditor starts the next batch")]
    public void StartBatch()
    {
        data=p.Run(0,"metrics","--audit","26");
        text=File.ReadAllText(p.Report);
    }

    [Then("the batch before it is measured again by the same rules")]
    public void Compare()
    {
        Check(data.O("against").O("25"),new {rounds=2,active=400d/60,input=5900});
        Assert.Contains("**Part 23 could not be measured:** not released yet.",text);
    }

    [Then("the older rows travel into the new report, with every piece of advice waiting for a verdict")]
    public void Carry()
    {
        Assert.Contains(priorRows+"| **Part 26** | **12.7** | **10.0** | **9** |",text);
        Assert.Contains("| 1 | One voice job at a time | 3 min per film | WRITE | WRITE |",text);
    }

    [Then("\"corner prompt audit\" offers all films released since, or names those not released yet")]
    public void Prompt()
    {
        File.Move(p.PathTo("benchmarks/AUDIT-23-25.md"),p.PathTo("benchmarks/AUDIT-24.md"));
        var prompt=p.Run(0,"prompt","audit");
        Assert.Equal($"Audit GIA Parts 25 to 26, following {p.Root}/guides/AUDITING.md.",prompt.S("prompt"));
        Assert.Equal([25,26],prompt.A("parts").Select(Data.Int));
        Assert.Null(prompt["open"]);
        Files.Write(p.PathTo("benchmarks/AUDIT-25-26.md"),"WRITE: why\n");
        Assert.Contains(p.Run(0,"prompt","audit","25-26").A("summary").Strings(),s=>s.Contains("1 WRITE marks are open"));
        Assert.Contains("no film has been released since the last audit",p.Run(3,"prompt","audit").A("errors")[0].Str());
        var refused=p.Run(3,"prompt","audit","26-28");
        Assert.Contains("Part 27, Part 28 not released yet",refused.A("errors")[0].Str());
        Assert.Equal("gia prompt audit 26",refused.A("next")[0].Str());
    }
}
