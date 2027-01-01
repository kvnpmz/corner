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
        string path=released ? "masters/part53.mp4" : "films/53/out/candidate_53.mp4";
        w.Set(path,"cut");
        string sha=Files.Sha(w.At(path));
        var movie=Data.Object(new {path,sha256=sha});
        string check=released ? "verified" : "sidecar_ok";
        movie[check]=true;
        var answer=Data.Object(new {stage});
        answer[released ? "master" : "candidate"]=movie;
        void Report()=>w.Set("fake-status-53","A new human heading\n"+answer.ToJsonString());
        Report();
        Assert.Equal(ready,w.Runner.Ready(53)!=null);
        movie.Remove(check);
        Report();
        Assert.Null(w.Runner.Ready(53));
        movie[check]=false;
        Report();
        Assert.Null(w.Runner.Ready(53));
        movie[check]=true;
        movie["path"]="";
        Report();
        Assert.Null(w.Runner.Ready(53));
        movie["path"]=path;
        movie["sha256"]=new string('c',64);
        Report();
        Assert.Null(w.Runner.Ready(53));
    }

    [Theory]
    [InlineData("deleted")]
    [InlineData("replaced")]
    [InlineData("new checksum")]
    [InlineData("no checksum")]
    [InlineData("invalid checksum")]
    [InlineData("wrong path")]
    [InlineData("unverified")]
    [InlineData("releasing")]
    [InlineData("released")]
    public void ReportsUseCurrentMoviesWithoutChangingHistory(string change)
    {
        using var w=new BatchWorld();
        var batch=w.Ready();
        batch["state"]="finished";
        string Complete(int n)
        {
            string path=$"films/{n}/out/candidate_{n}.mp4";
            w.Set(path,"cut "+n);
            string sha=Files.Sha(w.At(path));
            w.Set($"films/{n}/out/candidate.sha256",sha+"  "+path);
            w.Set($"films/{n}/out/checks/review-packet.json",Data.Object(new {candidate=new {sha256=sha,frames=1650}}).ToJsonString());
            w.Set($"films/{n}/out/audio/sources.json","""["library/props/marv_pistol/sync.wav"]""");
            w.Set($"films/{n}/notes.md",$"## Candidate {sha}\nRule 13 • gunshot • 310 • The pop sends only the rubber duck flying.");
            batch.O("episodes").O(n.ToString())["finished"]=w.Runner.Ready(n);
            Assert.NotNull(batch.O("episodes").O(n.ToString())["finished"]);
            return sha;
        }
        string first=Complete(54),other=Complete(55);
        w.Plans.Save(batch);
        string history=File.ReadAllText(w.InBatch(BatchPlans.State));
        int setupRequests=w.Rows("requests").Length;
        var summary=new BatchSummary(w.Store);
        Assert.Contains("2 of 2 review movies are ready",summary.Build(Name));
        const string movie="films/54/out/candidate_54.mp4",checksum="films/54/out/candidate.sha256";
        string expected="unavailable or unverified";
        switch (change)
        {
            case "deleted": w.Clear(movie); break;
            case "replaced": w.Set(movie,"different"); break;
            case "new checksum":
                w.Set(movie,"different");
                w.Set(checksum,Files.Sha(w.At(movie))+"  "+movie);
                expected="changed after this batch finished";
                break;
            case "no checksum": w.Clear(checksum); break;
            case "invalid checksum": w.Set(checksum,first+"  films/55/out/candidate_55.mp4"); break;
            case "released":
                w.Set("masters/part54.mp4","cut 54");
                w.Set("masters/part54.md",first);
                w.Set("masters/part54.checks.json",Data.Object(new {episode=54,approval=new {approved_sha256=first},
                    verified=new {master_sha256=first}}).ToJsonString());
                expected="released, verified master";
                break;
            default:
                string stage=change=="releasing" ? "releasing" : "candidate-ready";
                if (stage=="releasing") expected="release in progress";
                string path=change=="wrong path" ? "films/55/out/candidate_55.mp4" : movie;
                w.Set("fake-status-54",Data.Object(new {stage,candidate=new {path,sha256=first,sidecar_ok=change!="unverified"}}).ToJsonString());
                break;
        }
        int requests=w.Rows("requests").Length;
        string report=summary.Build(Name);
        Assert.Equal(2,w.Rows("requests").Skip(requests).Count(r=>r.StartsWith("status ")));
        Assert.Contains("1 of 2 review movies are ready",report);
        Assert.Contains(other,report);
        Assert.Contains("I approve Part N",report);
        Assert.DoesNotContain(first,report);
        Assert.DoesNotContain("### Part 54",report);
        var rows=w.Runner.Rows(batch).ToArray();
        Assert.Contains(expected,rows[0]);
        Assert.Contains(rows[0],report);
        Assert.Contains("Part 55: review movie ready",rows[1]);
        Assert.DoesNotContain("review movie ready",rows[0]);
        w.Clear("films/55/out/candidate_55.mp4");
        report=summary.Build(Name);
        Assert.Contains("0 of 2 review movies are ready",report);
        Assert.DoesNotContain("I approve",report);
        Assert.DoesNotContain(other,report);
        Assert.Equal(history,File.ReadAllText(w.InBatch(BatchPlans.State)));
        Assert.Empty(w.Calls());
        Assert.All(w.Rows("requests").Skip(setupRequests),r=>Assert.True(r.StartsWith("status ") || r.StartsWith("look ") && r.Contains("--tell")));
    }

    [Fact]
    public void OppositePlansSeparateTheEvidenceFromTheOwnersDecision()
    {
        using var w=new BatchWorld();
        w.Ready(plan:Plan.Replace("test = \"\"\nside = \"\"","test = \"early-goon\"\nside = \"no\""));
        w.Finished(Name,54);
        foreach (int n in new[]{54,55})
        {
            Assert.Empty(w.Records.Refresh([n]).Missing);
            w.Records.Describe(n,Told(),"test");
        }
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
            "does something else, so it does not count as a test","called out instead of contest","### Part 54 • Film 54",
            "* Story: Two men argue about something small."})
            Assert.Contains(expected,report);
    }

    [Fact]
    public void OnlyGuideChangesWhileRunningAreReported()
    {
        using var w=new BatchWorld();
        w.Ready();
        var batch=w.Finished();
        batch["guides"]=w.Plans.Guides();
        w.Set("guides/WRITING.md","new rules");
        batch["guides_after"]=w.Plans.Guides();
        w.Plans.Save(batch);
        w.Set("guides/DIRECTING.md","changed later");
        string result=w.Ok("report",Name);
        Assert.Contains("guides/WRITING.md was changed while the batch was running",result);
        Assert.DoesNotContain("guides/DIRECTING.md was changed",result);
    }

    [Fact]
    public async Task DroppingWhileAReportIsWrittenCannotRecreateTheBatch()
    {
        using var w=new BatchWorld();
        w.Ready();
        w.Finished();
        w.Set("delay_report",".8");
        using var reporting=System.Diagnostics.Process.Start(w.Client("report",Name))!;
        reporting.StandardInput.Close();
        var output=reporting.StandardOutput.ReadToEndAsync();
        w.Until(()=>w.Rows("reporting").Length>0);
        bool holding=w.Store.Held("prepare");
        w.Ok("drop",Name);
        using var limit=new CancellationTokenSource(TimeSpan.FromSeconds(7));
        await reporting.WaitForExitAsync(limit.Token);
        Assert.Equal(0,reporting.ExitCode);
        Assert.Contains("2 of 2 review movies",await output);
        Assert.True(holding);
        Assert.False(Directory.Exists(w.Plans.Home(Name)));
        var old=Assert.Single(Directory.EnumerateDirectories(w.Store.PathAt("batches"),Name+".dropped-*"));
        Assert.True(File.Exists(Path.Join(old,BatchSummary.FileName)));
    }
}
