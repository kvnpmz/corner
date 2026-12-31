using System.Text.Json.Nodes;
using static Gia.Tests.BatchWorld;

namespace Gia.Tests;

public class BatchRunnerTests
{
    [Theory]
    [InlineData("candidate-ready",true)]
    [InlineData("in-production",false)]
    [InlineData("releasing",true)]
    [InlineData("released",true)]
    public void BothReadersCheckTheStructuredMovieIdentity(string stage,bool ready)
    {
        using var w=new BatchWorld(false);
        bool released=stage=="released";
        string path=released ? "masters/part53.mp4" : "films/53/out/candidate.mp4";
        w.Set(path,"cut");
        string sha=Files.Sha(w.At(path));
        var movie=Data.Object(new {path,sha256=sha});
        var answer=Data.Object(new {stage});
        answer[released ? "master" : "candidate"]=movie;
        void Report()=>w.Set("fake-status-53","A new human heading\n"+answer.ToJsonString());
        Report();
        Assert.Equal(ready,w.Runner.Ready(53)!=null);
        if (stage=="candidate-ready")
        {
            w.Ok("produce","53","build");
            Assert.Empty(w.Calls("Make "));
        }
        movie["path"]="";
        Report();
        Assert.Null(w.Runner.Ready(53));
        movie["path"]=path;
        movie["sha256"]=new string('c',64);
        Report();
        Assert.Null(w.Runner.Ready(53));
        if (stage=="candidate-ready") Assert.NotEqual(0,w.Run("produce","53","build").Code);
    }

    [Fact]
    public void CompleteFilmsRunSideBySide()
    {
        using var world=new BatchWorld();
        var plan=world.Ready();
        Assert.Equal("planned",plan.S("state"));
        Assert.Contains("background",world.Ok("run",Name));
        var batch=world.Finish();
        Assert.Equal(8,world.Calls().Length);
        string page=batch.O("episodes").O("54").S("page");
        foreach (var text in new[]{world.Text("Write-54.prompts"),world.Text("Plan-54.prompts")})
            Assert.EndsWith($"Its direction is in {page}.\n",text);
        var make=world.Text("Make-54.prompts");
        Assert.DoesNotContain(page,make);
        Assert.StartsWith("Make Studio Sample Part 54 ",make);
        var starts=world.Rows("starts");
        Assert.All(starts,s=>Assert.Contains(" codex-acp gpt-6.3-astra ",s));
        foreach (var step in new[]{"Write","Plan","Make","Describe"})
            Assert.Contains(starts,s=>s.EndsWith($"{step} Studio Sample Part 54"));
        const string fixedLine="Goon or gooning is said within the first 10 seconds.";
        Assert.Contains(fixedLine,world.Text("films/54/script.md"));
        Assert.Contains("Experiment: "+fixedLine,world.Text("films/54/brief.md"));
        Assert.DoesNotContain("Fixed: "+fixedLine,world.Text("films/54/brief.md"));
        Assert.Contains("Marv wears a bow tie.",world.Text("films/54/brief.md"));
        var report=world.Report();
        foreach (var required in new[]{"2 of 2 review movies are ready","films/54/out/candidate.mp4",
            batch.O("episodes").O("54").O("finished").S("sha256"),"the finished film does it","I approve Part N for release"})
            Assert.Contains(required,report);
        Assert.False(Directory.Exists(world.At("masters")));
        foreach (int n in new[]{54,55})
        {
            Assert.True(batch.O("episodes").O(n.ToString()).B("described"));
            Assert.Equal(new[]{"Write","Plan","Make","Describe"},world.Calls().Where(l=>l.Split(' ')[1]==n.ToString()).Select(s=>s.Split(' ')[0]));
            Assert.Equal("finished",File.ReadAllText(world.Hands(n,"done")).Trim());
            Assert.Equal("current",world.Records.State(world.Records.Load(n)));
        }
    }

    [Fact]
    public void CheckedOwnerScriptGetsNoWriterAndCheckedOwnerBriefGetsNoPlanner()
    {
        using var w=new BatchWorld();
        w.Set("films/54/script.md","# The owner wrote this");
        w.Set("films/55/brief.md","# The owner planned this one");
        w.Plans.Prepare([54,55,56],"0/1/0");
        var plan=w.Plans.ReadPlan("54-56");
        foreach (var key in new[]{"part54","part55"}) Assert.Equal("owner",plan.O(key).S("lane"));
        Files.Write(w.InBatch(BatchPlans.Plan,"54-56"),"[part54]\nlane = \"owner\"\n[part55]\nlane = \"owner\"\n"+
            Plan[Plan.IndexOf("[part55]",StringComparison.Ordinal)..].Replace("[part55]","[part56]"));
        w.Plans.Check("54-56");
        w.Ok("run","54-56");
        w.Finish("54-56");
        Assert.Equal("# The owner wrote this\n",w.Text("films/54/script.md"));
        Assert.Equal("# The owner planned this one\n",w.Text("films/55/brief.md"));
        Assert.Empty(w.Calls("Write 54 "));
        Assert.Empty(w.Calls("Write 55 "));
        Assert.Empty(w.Calls("Plan 55 "));
        Assert.Single(w.Calls("Plan 54 "));
        Assert.Single(w.Calls("Write 56 "));
        Assert.Equal(3,w.Calls("Make ").Length);
    }

    [Fact]
    public void OppositePlansSeparateTheEvidenceFromTheOwnersDecision()
    {
        using var w=new BatchWorld();
        w.Set("late54");
        w.Ready(plan:Plan.Replace("test = \"\"\nside = \"\"","test = \"early-goon\"\nside = \"no\""));
        w.Ok("run",Name);
        w.Finish();
        var record=w.Records.Load(54)!;
        Assert.Equal("contest",record.O("intended").S("family"));
        Assert.Equal("called out",record.O("described").S("family"));
        Assert.True(record.O("measured").N("goon_first")>10);
        var file=w.InBatch(BatchLearn.Findings);
        var found=Files.Load(file).Obj();
        var q=found.O("questions").O("gunshot");
        Assert.Equal("",q.S("guide"));
        q["guide"]="yes";
        q["guide_says"]="The owner specifically requested this test in this fixture.";
        q["strength"]="hint";
        q["side"]="no";
        q["platforms"]=Data.Array(new[]{new {platform="tiktok",label="watched the full video",unit="%",grade="likely",
            luck=.01,won=1,pairs=10,days=2,yes_median=15.2,no_median=18.1,yes=new[]{1},no=new[]{2}}});
        Files.Save(file,found);
        var report=w.Ok("report",Name);
        foreach (string expected in new[]{"Parts 54 and 55 try out both sides of one question","## What only you can decide",
            "Films without a gunshot did better. TikTok, watched the full video: 18.1% against 15.2%, won 9 of 10",
            "does something else, so it does not count as a test","called out instead of contest"})
            Assert.Contains(expected,report);
    }

    [Theory]
    [InlineData(2,2)]
    [InlineData(5,4)]
    public void RespectTheConfiguredNumberOfParallelChats(int limit,int peak)
    {
        using var w=new BatchWorld();
        w.Change("films_at_once=2","films_at_once="+limit);
        w.Set("delay",limit==5 ? "1.2" : ".4");
        var kinds=new[]{"contest","romance","small job","enemy loses"};
        var places=new[]{"home","street","agency","coupe"};
        var words=new[]{"zebra crossing lollipop warden refuses payment","submarine captain knits scarves nightly",
            "violin teacher demands silence forever","beekeeper loses favourite queen downtown"};
        string plan=string.Join('\n',Enumerable.Range(0,4).Select(i=>$"""
            [part{53+i}]
            lane = "variation"
            builds_on = [{5+i%2}]
            family = "{kinds[i]}"
            place = "{places[i]}"
            direction = "{words[i]} while something completely unlike anything else goes on around {words[i].Split(' ')[0]} people."
            """));
        w.Ready("53-56",plan,"0/4/0");
        w.Ok("run","53-56");
        w.Finish("53-56");
        var calls=w.Calls().Select(s=>s.Split(' ')).Select(s=>(Kind:s[0],Start:long.Parse(s[3]),End:long.Parse(s[4]))).ToArray();
        Assert.Equal(16,calls.Length);
        Assert.Equal(peak,calls.Max(c=>calls.Count(o=>o.Start<=c.Start && c.Start<o.End)));
        if (limit==5)
            foreach (var group in calls.Where(c=>c.Kind!="Describe").GroupBy(c=>c.Kind))
                Assert.True(group.Max(c=>c.Start)<group.Min(c=>c.End),group.Key);
    }

    [Fact]
    public void StartedBatchFreezesItsPagesAndRepeatingRunDoesNotRepeatChats()
    {
        using var w=new BatchWorld();
        var before=w.Ready();
        w.Ok("run",Name);
        w.Finish();
        var pages=Directory.GetFiles(w.Plans.Home(Name),"*.md").ToDictionary(path=>path,File.ReadAllText);
        w.Capture(w.Now.AddMinutes(-5),replacements:new(){[5]=Data.Object(new {stayed=99,views=90000})});
        var (again,info)=w.Plans.Prepare([54,55]);
        Assert.Null(info);
        Assert.Equal(before.S("brief"),again.S("brief"));
        Assert.All(pages,k=>Assert.Equal(k.Value,File.ReadAllText(k.Key)));
        Assert.Throws<Failure>(()=>w.Plans.Check(Name));
        for(int i=0;i<2;i++) Assert.Contains("has nothing left",w.Ok("run",Name));
        Assert.Equal(8,w.Calls().Length);
    }

    [Fact]
    public void OnlyGuideChangesWhileRunningAreReported()
    {
        using var w=new BatchWorld();
        w.Ready();
        w.Ok("run",Name);
        w.Set("guides/WRITING.md","new rules");
        w.Finish();
        w.Set("guides/DIRECTING.md","changed later");
        string result=w.Ok("report",Name);
        Assert.Contains("guides/WRITING.md was changed while the batch was running",result);
        Assert.DoesNotContain("guides/DIRECTING.md was changed",result);
    }

    [Fact]
    public void WorkspaceOwnerCanReadNewLogsDirectionsAndDrafts()
    {
        using var w=new BatchWorld();
        if (OperatingSystem.IsLinux() && ProcessTool.Run("id",["-u"],w.Root).Require("id")=="0")
        {
            Assert.StartsWith(Files.Inside(Gia.Program.Home,".build","batch-tests")+"/",w.Root);
            ProcessTool.Run("chown",["1000:1000",w.Root],w.Root).Require("chown");
        }
        w.Ready();
        w.Ok("run",Name);
        w.Finish();
        string Id(string path) => ProcessTool.Run("stat",["-c","%u:%g",path],w.Root).Require("stat");
        var target=Id(w.Root);
        var folder=w.Plans.Home(Name);
        var files=new[]{w.Plans.Script(54),w.Plans.Brief(55),w.Hands(54,"log.txt"),w.Hands(55,"3_build.err"),folder};
        Assert.All(files.Concat(Directory.EnumerateFileSystemEntries(folder)),p=>Assert.Equal(target,Id(p)));
    }
}
