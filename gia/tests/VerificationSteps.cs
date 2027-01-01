using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Demonstrate that checks belong to this episode and this movie")]
public sealed class VerificationSteps : IDisposable
{
    readonly JobProject p=new();
    Context Ctx=>p.Context();
    string CheckFile=>p.FileAt(33,"checks.lua");
    string Candidate=>p.FileAt(33,"out/candidate_33.mp4");
    JsonObject plan=[],report=[],prior=[],previous=[],full=[],again=[],answer=[];
    string[] seen=[];
    readonly List<string> failed=[];
    int passes,preflights;
    public void Dispose()=>p.Dispose();

    static JsonObject[] Steps(JsonObject result)=>result.A("steps").Select(Data.Obj).ToArray();
    static JsonObject Step(JsonObject result,string name)=>Steps(result).Single(s=>s.S("name")==name);

    [Given("a production with episode tests")]
    public void Local()
    {
        Files.Write(CheckFile,"""
            local c={}
            function c.test_glass(play) error("must not be called") end
            function c.test_actor(play) error("must not be called") end
            local text="function c.test_lie() end"
            error("no guard may call this file on a preview")
            return c
            """);
    }

    [When("a caller previews selected groups as JSON")]
    public void Preview()=>answer=p.Run(0,"verify","33","--only","episode,standard","--dry-run");

    [Then("the planned checks and arguments are visible in execution order without running them")]
    public void Ordered()
    {
        var rows=answer.A("plan").Select(Data.Obj).ToArray();
        Assert.Equal(new[]{"standard","episode"},answer.A("groups").Strings());
        Assert.Equal(Enumerable.Range(1,8),rows.Select(s=>s.I("index")));
        Assert.Equal(new[]{"direction-ready","review-direction-verify","video-normal","video-deep","test_actor","test_glass",
            "review-production-gates","review-production-models"},rows.Select(s=>s.S("name")));
        Assert.Equal(new[]{"gia","build","33","test","test_actor"},rows[4].A("argv").Strings());
        Assert.Contains("--deep",rows[3].A("argv").Strings());
        Assert.Contains("--force",rows[3].A("argv").Strings());
        Assert.DoesNotContain(rows,s=>s.S("group")=="release");
        Assert.False(File.Exists(Jobs.PathFor(Ctx,33)));
        Assert.False(Directory.Exists(p.FileAt(33,"out/checks")));
    }

    [Then("an unknown group is rejected")]
    public void Unknown()=>Assert.Contains("turnips",p.Run(2,"verify","33","--only","episode,turnips","--dry-run").A("errors")[0].Str());

    [Given("a production with the required reviews and a required local review")]
    public void Extra()
    {
        Files.Write(Candidate,"earlier cut");
        Files.Write(CheckFile,"local c={reviews={glass=true}} function c.review_glass(play,film) assert(film) end return c");
        var all=Verification.Plan(Ctx,Verification.Groups);
        Assert.All(Contracts.Reviews,name=>Assert.Null(Step(all,"review-"+name)["blocked"]));
        Assert.True(Step(all,"review-glass").B("movie_review"));
        Assert.DoesNotContain(Steps(Verification.Plan(Ctx,Verification.Before)),s=>s.S("name")=="review-glass");
    }

    [When("the local script is missing or a forced review is weakened")]
    public void Missing()
    {
        Files.Write(CheckFile,"return {reviews={glass=true}}");
        plan=p.Run(0,"verify","33","--changed","--dry-run");
        report=p.Run(1,"verify","33","--changed").O("verify");
        string path=Contracts.Installation(Ctx,33);
        var original=Files.Load(path).Obj();
        foreach (string key in new[]{"force","deep"}.Concat(Contracts.Reviews))
        {
            var altered=original.DeepClone().AsObject();
            if (key is "force" or "deep") altered[key]=false;
            else altered.A("reviews").Select(Data.Obj).Single(s=>s.S("name")==key)["required"]=false;
            Files.Save(path,altered);
            failed.Add(p.Run(3,"verify","33","--dry-run").A("errors")[0].Str());
        }
        Files.Save(path,original);
        Files.Write(CheckFile,"return {reviews={production_models=false}}");
    }

    [Then("verification cannot succeed even with a previous movie")]
    public void StillRequired()
    {
        Assert.Equal("review-missing",plan.A("plan")[0].Obj().O("blocked").S("key"));
        Assert.Equal("review-glass",report.O("failed").S("name"));
        Assert.Equal(0,report.I("passed"));
        Assert.Equal(2+Contracts.Reviews.Length,failed.Count);
        Assert.All(failed,text=>Assert.Contains("six required reviews",text));
        Assert.Contains("six required reviews",p.Run(3,"verify","33","--dry-run").A("errors")[0].Str());
        Assert.Equal("earlier cut",File.ReadAllText(Candidate));
    }

    [Given("an ordered plan and a scene checker that exits zero without the required pass line")]
    public void Entry()
    {
        Files.Write(CheckFile,"return {test_zero=function() end}");
        plan=Verification.Plan(Ctx,Verification.Before);
        var items=plan.A("steps");
        var row=Step(plan,"test_zero");
        items.Remove(row);
        items.Insert(1,row);
        for (int i=0;i<items.Count;i++) items[i].Obj()["index"]=i+1;
    }

    JsonObject Round(JsonObject agenda,Action<CheckStep> runner,bool changed=false,JsonObject? proof=null,
        JsonObject? allowed=null,bool whole=false)
    {
        var round=new CheckRound(Ctx,agenda,changed,false);
        var reuse=proof==null ? new HashSet<string>() : Verification.Reusable(proof,allowed!,whole);
        round.Evaluate(proof,reuse,new(),runner,()=>
        {
            preflights++;
            return Data.Object(new {sha=new string('d',64),findings=new JsonArray()});
        });
        round.Finish();
        var stored=Files.Load(round.PathToReport).Obj();
        Assert.True(JsonNode.DeepEquals(stored,round.Report));
        return stored;
    }

    [When("verification runs")]
    public void Run()
    {
        var names=new List<string>();
        report=Round(plan,step=>
        {
            names.Add(step.Step.S("name"));
            if (step.Step.S("name")=="video-normal") step.Log("FAIL checks.lua:37 frame 12 to 14, inspection needed");
        });
        seen=names.ToArray();
        Assert.NotNull(Attempts.Record(Ctx,report));
        previous=Round(plan,step=>
        {
            if (step.Step.S("name")=="video-normal") step.Log(new string('a',4100)+"\nPASS films/33 shots=8");
        });
        Assert.NotNull(Attempts.Record(Ctx,previous));
    }

    [Then("it stops at the failed step and reports the cause and how to investigate")]
    public void Diagnose()
    {
        var record=Step(report,"video-normal");
        Assert.Equal("fail",report.S("result"));
        Assert.Equal("video-normal",seen[^1]);
        Assert.Equal(0,record.I("exit"));
        Assert.Contains("without the PASS line",record.S("reason"));
        Assert.Equal("checks.lua:37",record.S("at"));
        Assert.Contains("12,14",record.S("look"));
        Assert.Contains("inspection needed",record.A("excerpt")[0].Str());
        Assert.Contains("pass-line",record.A("keys").Strings());
        Assert.Equal("pending",Step(report,"video-deep").S("status"));
        Assert.Equal("fail",Step(previous,"video-normal").S("status"));
        Assert.Equal(2,Attempts.Rounds(Ctx).Count);
        Assert.True(File.Exists(record.S("log")));
        var message=Verify.Describe(Ctx,report);
        Assert.Equal(1,message.Code);
        Assert.Contains("gia verify 33",message.Next);
        Assert.Contains(message.Summary,s=>s.Contains("checks.lua:37"));
    }

    [Then("ordinary tests that pass silently are distinguished from a missing required pass line")]
    public void Mute()
    {
        var row=Step(report,"test_zero");
        Assert.Equal("pass",row.S("status"));
        var warning=Assert.Single(row.A("findings")).Obj();
        Assert.Equal("warn",warning.S("level"));
        Assert.Contains("test_zero passed without a word",warning.S("message"));
    }

    [Given("a development check with declared inputs and outputs")]
    public void Declared()
    {
        Files.Write(CheckFile,"""
            local checks={
              verify={test_cut={inputs={"data.txt"},outputs={"out/frame.txt"},gpu=false}}
            }
            function checks.test_cut() return true end
            function checks.test_extra() return true end
            return checks
            """);
        Files.Write(p.FileAt(33,"data.txt"),"frames");
        Files.Write(p.FileAt(33,"out/frame.txt"),"initial");
        plan=Verification.Plan(Ctx,["episode"]);
    }

    void Pass(CheckStep step)
    {
        passes++;
        step.Log(step.Step.S("prefix")+"PASS check "+step.Step.S("name"));
    }

    [When("verification runs in changed-only mode")]
    public void Changed()
    {
        previous=Round(plan,Pass,true);
        report=Round(plan,Pass,true);
        Assert.Equal(Steps(previous).Length*2-1,passes);
    }

    [Then("eligible unchanged work may be reused")]
    public void Eligible()
    {
        Assert.Equal(0,previous.I("reused"));
        Assert.Equal(1,report.I("reused"));
        Assert.True(Step(report,"test_cut").B("reused"));
        Assert.False(Step(report,"test_extra").B("reused"));
        Assert.False(File.Exists(Verification.Receipt(Ctx)));
        var preview=p.Run(0,"verify","33","--changed","--only","episode","--dry-run");
        Assert.Equal("reuse",preview.A("plan").Select(Data.Obj).Single(s=>s.S("name")=="test_cut").S("action"));
        Files.Write(p.FileAt(33,"data.txt"),"new timing");
        Assert.Equal(0,Round(plan,Pass,true).I("reused"));
        Files.Write(p.FileAt(33,"out/frame.txt"),"other output");
        Assert.Equal(0,Round(plan,Pass,true).I("reused"));
        Assert.Equal(1,Round(plan,Pass,true).I("reused"));
    }

    [Then("a failed rerun invalidates the earlier pass")]
    public void Invalidate()
    {
        Assert.Equal("fail",Round(plan,step=>
        {
            if (step.Step.S("name")=="test_cut") throw new Failure("bad frame");
            Pass(step);
        }).S("result"));
        Assert.Equal(0,Round(plan,Pass,true).I("reused"));
    }

    [Then("the development job cannot satisfy a fresh request or run release checks")]
    public void Separate()
    {
        p.Run(2,"verify","33","--changed","--only","release");
        p.Run(2,"verify","33","--changed","--full");
        p.Run(2,"verify","33","--full","--only","standard");
        var ctx=Ctx;
        var job=JobProject.Simulated(ctx,["verify","33","--changed","--only","episode"],"changed:episode",Jobs.Cli(ctx,33,"verify-busy.log"));
        Assert.False(Jobs.Matches(job,ctx,"verify",33,"episode",["verify","33","--only","episode"]));
        using (Locks.Film(ctx,33)) p.Run(3,"verify","33","--only","episode");
        Files.Save(p.FileAt(33,"out/checks/release/state.json"),new {});
        p.Run(3,"verify","33","--changed","--dry-run");
    }

    static JsonObject Proof(JsonObject report)=>Data.Object(new {verified="2026-12-22",passed=Steps(report)
        .Where(s=>s.S("status")=="pass").Select(s=>s.S("name")).ToArray()});

    [Given("valid checks before drawing and then valid full movie checks")]
    public void First()
    {
        Files.Write(Candidate,"movie");
        plan=Verification.Plan(Ctx,Verification.Before);
        previous=Round(plan,Pass);
        Assert.Equal("ok",previous.S("result"));
        prior=Proof(previous);
        full=Verification.Plan(Ctx,Verification.Groups);
    }

    [When("verification runs again with matching evidence")]
    public void Repeat()
    {
        report=Round(plan,Pass,proof:prior,allowed:plan);
        var candidate=Round(full,Pass,proof:prior,allowed:plan);
        Assert.Equal(report.I("reused"),candidate.I("reused"));
        Assert.DoesNotContain(Steps(candidate),s=>s.B("reused") && s.A("argv").Strings().Any(a=>a.EndsWith(".mp4")));
        again=Round(full,Pass,proof:Proof(candidate),allowed:full,whole:true);
    }

    [Then("matching checks may be reused but release preflight runs again")]
    public void Preflight()
    {
        Assert.Equal(previous.I("passed")-1,report.I("reused"));
        Assert.Equal(2,preflights);
        Assert.Equal(new[]{"direction-ready","preflight"},Steps(again).Where(s=>!s.B("reused")).Select(s=>s.S("name")));
        Assert.True(Step(again,"review-production-screen").B("reused"));
    }

    [Then("an explicit full verification runs the checks afresh")]
    public void Explicit()
    {
        using (Kept.RequireFresh(true))
        {
            int ran=passes;
            var forced=Round(full,Pass,proof:Proof(again),allowed:full,whole:true);
            Assert.Equal(0,forced.I("reused"));
            Assert.Equal(forced.I("total"),forced.I("passed"));
            Assert.Equal(forced.I("total")-1,passes-ran);
            Assert.Equal(3,preflights);
        }
        var guarded=p.Run(1,"verify","33","--full");
        Assert.Equal(0,guarded.O("verify").I("reused"));
        Assert.Equal(0,guarded.O("verify").I("passed"));
        Assert.False(File.Exists(Verification.Receipt(Ctx)));
        var preview=p.Run(0,"verify","33","--full","--dry-run");
        Assert.Equal(Verification.Groups,preview.A("groups").Strings());
        Assert.Contains(preview.A("plan").Select(Data.Obj),s=>s.S("name")=="video-deep" && s.A("argv").Strings().Contains("--force"));
    }

    [Given("the ordinary six checks before drawing")]
    public void Six()=>plan=Verification.Plan(Ctx,Verification.Before);

    [When("a build verifies the prepared direction")]
    public void Standard()
    {
        var calls=new List<string>();
        report=Round(plan,step=>{ calls.Add(step.Step.S("name")); Pass(step); });
        seen=calls.ToArray();
    }

    [Then("clearance and model checks precede both video probes")]
    public void Earlier()=>Assert.Equal(Verification.Standard,seen);

    [Then("a passing build still needs all six checks")]
    public void Each()
    {
        Assert.Equal(6,report.I("passed"));
        foreach (string name in seen)
        {
            var broken=Round(plan,step=>
            {
                if (step.Step.S("name")==name) throw new Failure("broken "+name);
                Pass(step);
            });
            Assert.Equal("fail",broken.S("result"));
            Assert.Equal(name,broken.O("failed").S("name"));
            Assert.True(broken.I("passed")<6);
        }
    }
}
