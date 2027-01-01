using Reqnroll;
using System.Text.Json.Nodes;

namespace Gia.Tests;

internal sealed partial class BatchWorld
{
    public const string Ten="9101-9110";
    public string TenClient(params string[] args)
    {
        var info=Client(args);
        info.Environment["GIA_ROOT"]=Program.Home;
        info.Environment.Remove("SHOWRUNNER_NOW");
        var output=Call(info);
        Assert.True(output.Code==0,string.Join('\n',output.Stdout.Split('\n').TakeLast(7))+"\n"+output.Stderr);
        return output.Stdout;
    }

    public void StandIns()
    {
        ProcessTool.Run("git",["init","--template=","-q"],Root).Require("private test repository");
        Repository.Git(Store.Context,"-c","user.name=Fixture","-c","user.email=fixture@localhost","commit","--allow-empty","-qm","Fixture");
        foreach (int n in Enumerable.Range(17,3)) Film(n,"Earlier "+n,"An earlier situation "+n);
        var families=Store.Words.O("family").O("values").Keys().ToArray();
        var places=Store.Words.O("place").O("values").Keys().ToArray();
        string[] ideas=[
            "Gus wants a refund when Marv buys insurance against being seen at the opera",
            "Marv needs to goon quietly while smuggling an alarm clock through customs",
            "Gus tries to sell a haunted fridge but the ghost knows his PIN",
            "Marv takes over a yoga class to hide the hostage among sleeping students",
            "A bakery hires Gus to fingerprint donuts after Marv swallows a missing ring",
            "Marv joins a monastery because the vow of silence covers his parking tickets",
            "Gus needs a blood sample from a vampire during the annual charity drive",
            "Marv claims the zoo owes him a pension for raising a double agent penguin",
            "Gus wants to defuse a wedding cake without offending the groom who baked it",
            "Marv books a submarine to dodge rent but his landlord learns scuba diving"];
        var lines=new List<string>();
        for (int i=0;i<10;i++)
        {
            int n=9101+i;
            string lane=i<7 ? "proven" : i==9 ? "experiment" : "variation";
            lines.AddRange([$"[part{n}]",$"lane = \"{lane}\"",$"builds_on = [{17+i%3}]",
                i%2==1 ? "recurring = \"gunshot\"" : "recurring = \"music\"",
                $"family = \"{families[i%families.Length]}\"",$"place = \"{places[i%places.Length]}\"",
                $"direction = \"{ideas[i]}\"",$"opening = \"{string.Join(' ',ideas[i].Split(' ').Take(7))}\"",
                $"payoff = \"{string.Join(' ',ideas[i].Split(' ').TakeLast(6))}\"",
                "why = \"Use a new obstacle for this example.\"",""]);
            BatchStoryTests.Sample(this,n,false);
            BatchStoryTests.Sample(this,n,true);
        }
        Set("fixture.toml",string.Join('\n',lines));
        Tool("gateway",Gateway.Replace("case \"$1\" in","""
            case "$1" in
              listen) printf '{"local":true,"seconds":55,"source":"%s"}\n' "$2"; exit 0 ;;
              gate) printf '{"packet":{"candidate":{"sha256":"%s"}}}\n' "$4"; exit 0 ;;
              look) if [ "$3" = --json ]; then printf '{"look":{"by":"fixture","sha256":"%s"}}\n' "$(sha256sum "films/$2/out/candidate_$2.mp4" | cut -d' ' -f1)"; exit 0; fi ;;
            esac
            case "$1" in
            """));
        Tool("goose",$$"""
            case "$7" in
              Describe*)
                n=$(printf '%s' "$7" | sed 's/^.*Part \([0-9]*\).*/\1/')
                place="$SHOWRUNNER_LEARNING/describe/part$n"
                [ -s "$place/film.md" ] && [ -s "$place/opening.jpg" ] && [ -s "$place/story.jpg" ] || exit 88
                echo "$n" >> described
                if [ -e "undescribed$n" ]; then exit 1; fi
                cp told.json "$place/description.json"
                exit 0 ;;
            esac
            printf '%s %s %s\n' "$3" "$5" "$GIA_BATCH_REVIEW_ONLY" >> profiles
            case "$7" in
              Plan*)
                echo plan >> sessions
                printf '%s\n' "${10}" > producer.prompt
                target=$GIA_PRODUCER_SUBMISSION
                echo "Reading tools and checking the brief"
                echo '[part9101]'
                if [ -f invalid-plan ]; then
                  mv invalid-plan detected
                  sed '/^\[part9101\]/a idea = "unknown"' fixture.toml > "$target.tmp"
                else
                  cp fixture.toml "$target.tmp"
                fi
                mv "$target.tmp" "$target"
                echo "Saved the plan"; exit 0 ;;
            esac
            n=$(printf '%s' "$7" | cut -d- -f2)
            if [ -e serial ]; then
              echo "start $n" >> activity
              trap 'echo "end $n" >> activity' EXIT
            fi
            echo "$n" >> sessions
            if [ -e "quota$n" ]; then
              mv "quota$n" "handled$n"
              echo "usage limit reset at $(date -u -d '+3 seconds' +%FT%TZ)" >&2
              exit 1
            fi
            if [ -f "detach$n" ]; then
              setsid /bin/sh -c 'echo $$ > nested; exec sleep 60' &
              wait
            fi
            if [ -e "delay$n" ]; then
              pause=$(cat "delay$n")
              case "$pause" in yes) pause=2 ;; esac
              sleep "$pause"
            fi
            draft=source
            case "${10}" in *"Revise this film"*) draft=second ;; esac
            mkdir -p "films/$n"
            cp -R "$draft/$n/." "films/$n/"
            for step in script workprint review; do
              "{{Path.Combine(Environment.GetEnvironmentVariable("DOTNET_ROOT") ?? "/opt/dotnet","dotnet")}}" "{{typeof(Program).Assembly.Location}}" --project "$PWD" batch story "$n" "$step"
            done
            """);
    }
}

public sealed partial class BatchStoryTests
{
    internal static void Sample(BatchWorld w,int n,bool revision)
    {
        string folder=(revision ? "second/" : "source/")+n+"/";
        string movie="candidate "+n+(revision ? " revised" : "");
        string first="Goon before noon? "+n;
        w.Set(folder+"script.md",Script.Replace("Goon before noon?",first));
        w.Set(folder+"brief.md",Brief);
        var proof=Proof();
        proof["problem"]=first;
        w.Set(folder+"out/story.json",proof.ToJsonString());
        w.Set(folder+"out/prepared.json","{}");
        w.Set(folder+"out/work/early/night/workprint.mp4","early "+n);
        w.Set(folder+$"out/candidate_{n}.mp4",movie);
        w.Set(folder+"out/candidate.sha256",Files.Digest(movie+"\n")+$"  films/{n}/out/candidate_{n}.mp4");
        w.Set(folder+"out/candidate.srt",Subtitles.Write(Data.Array(new[]{first,proof.S("rule"),proof.S("turn"),proof.S("rhyme")}
            .Select((text,i)=>new {start=30*i,end=30*(i+1),text}))).Trim());
        w.Set(folder+"out/clarity.json",Data.Object(new {sha256=Files.Digest($"early {n}\n"),
            opening="Gus shows the parking ticket to Marv.",ending="The last line shifts the work to Gus.",
            picture="A close up shows the lotion receipt.",humor="The bail costs less than the transport."}).ToJsonString());
        var sheet=Data.Object(new {sha256=Files.Digest(movie+"\n"),watched="From the first frame through the last gesture.",
            heard="The van door clicks under the last line.",limits="This is only a synthetic film example."});
        foreach (string d in BatchStory.Dimensions) sheet[d]=Data.Object(new {part=66,at="0:05",result="parity",why="Test evidence for the opening shot of "+d});
        w.Set(folder+"out/parity.json",sheet.ToJsonString());
        string sha=Files.Digest(movie+"\n");
        bool fired=revision || n%2==0;
        w.Set(folder+"out/audio/sources.json",fired ? """["library/props/marv_pistol/sync.wav"]""" : """["library/music/neon_drive.wav"]""");
        w.Set(folder+"notes.md",Packet.Heading+sha+"\nReview "+movie+"\n"+(fired ?
            "Rule 13 • gunshot • 777 • The visible starting pistol pops and the empty cart rolls." :
            "Rule 13 • music • 360 • Neon Drive fades out as the van stops."));
        w.Set(folder+"card.md","# Fixture "+n);
        w.Set(folder+"out/checks/review-packet.json",Data.Object(new {candidate=new {sha256=sha,frames=1650}}).ToJsonString());
        w.Set(folder+"out/checks/viewing.jsonl",Data.Object(new {sha256=Files.Digest(movie+"\n"),by="fixture"}).ToJsonString());
    }
}

[Binding]
public sealed class BatchTenTests
{
    [Fact]
    public void DirtySharedInputsBlockBeforeReservation()
    {
        using var w=new BatchWorld(false);
        w.StandIns();
        Repository.RequireSharedBaseline(w.Store.Context);
        w.Set("app/Ensemble/Cast.cs","work in progress");
        var issue=Assert.Throws<Failure>(()=>new BatchTen(w.Store).Begin(BatchWorld.Ten,null,[],()=>{}));
        Assert.Contains("app/Ensemble/Cast.cs",issue.Message);
        Assert.Empty(w.Plans.Everything());
        Assert.Empty(w.Rows("sessions"));
    }

    [Fact]
    public void Recover()
    {
        if (!Files.Regular(Path.Combine(Program.Home,"masters/part66.mp4"))) return;
        using var w=new BatchWorld(false);
        w.StandIns();
        string config=w.Text("gia.toml");
        w.Set("gia.toml",config+"capacity = 2\nproduction_provider = \"provider-a\"\nproduction_model = \"model-a\"");
        w.Set("invalid-plan");
        w.Set("delay9101");
        w.Set("quota9102");
        const string name=BatchWorld.Ten;
        w.TenClient("ten",name);
        string direction=w.InBatch("part9110.md",name);
        w.Until(()=>File.Exists(direction),20,name);
        var original=File.ReadAllText(direction);
        Files.Write(direction,"corrupt");
        w.Until(()=>w.Plans.Load(name)!.N("pause")>0,20,name);
        w.Interrupt(name);
        w.Set("gia.toml",config+"production_provider = \"provider-b\"\nproduction_model = \"model-b\"");
        var next=new BatchTen(w.Place()).Budget();
        Assert.Equal("provider-b",next.S("provider"));
        Assert.Equal("model-b",next.S("model"));
        var stopped=w.Plans.Load(name)!;
        var broken=stopped.DeepClone().Obj();
        broken.O("budget").Remove("provider");
        w.Plans.Save(broken);
        var problem=Assert.Throws<Failure>(()=>new BatchTen(w.Place()).Begin(name,null,[],()=>{}));
        Assert.Contains("Incomplete saved production provider",problem.Message);
        Assert.Throws<Failure>(()=>new BatchRunner(w.Place()).Start(name));
        w.Plans.Save(stopped);
        Assert.Equal(2,stopped.O("budget").I("parallel"));
        w.Set("gia.toml",config+"capacity = 1\nproduction_model = \"invalid model\"");
        var calls=w.Rows("sessions");
        var rejected=Assert.Throws<Failure>(()=>new BatchTen(w.Place()).Begin("9201-9210",null,[],()=>{}));
        Assert.Contains("Invalid production provider or model",rejected.Message);
        Assert.Null(w.Plans.Load("9201-9210"));
        Assert.Equal(calls,w.Rows("sessions"));
        w.Set("serial");
        w.TenClient("run",name);
        var partial=w.Finish(name,80);
        Assert.Equal(9,partial.O("episodes").Count(k=>k.Value!["finished"]!=null));
        Assert.Contains("direction",partial.O("episodes").O("9110").S("stopped"));
        var limited=partial.O("episodes").O("9102");
        Assert.Equal(0,limited.I("failures"));
        Assert.Equal("quota",limited.A("sessions")[0].Obj().S("failure"));
        Assert.True(BatchStore.When(limited.A("sessions")[1].Obj().S("started")).ToUnixTimeSeconds()>=partial.N("pause"));
        var activity=w.Rows("activity");
        Assert.True(activity.Length>=4);
        foreach (var pair in activity.Chunk(2))
        {
            Assert.StartsWith("start ",pair[0]);
            Assert.Equal("end "+pair[0][6..],pair[1]);
        }
        w.Set("gia.toml",config+"production_provider = \"provider-b\"\nproduction_model = \"model-b\"");
        Files.Write(direction,original);
        var unclaimed=partial.O("episodes").O("9110");
        unclaimed["until"]=partial.N("deadline");
        unclaimed["sessions"]=Data.Array(new[]{new {id="primary-9110-undelivered",role="primary",started=BatchStore.Iso(w.Store.Now),
            until=partial.N("deadline"),direction=unclaimed.S("page_sha"),plan=partial.S("plan_sha")}});
        partial["calls"]=partial.I("calls")+1;
        w.Store.Save(w.InBatch(BatchPlans.State,name),partial);
        w.TenClient("run",name);
        var all=w.Finish(name,80);
        Assert.All(all.O("episodes"),row=>Assert.NotNull(row.Value!["finished"]));
        Assert.Equal(2,w.Rows("sessions").Count(s=>s=="plan"));
        Assert.Equal(1,all.I("plan_errors"));
        var invalid=Assert.Single(all.A("previous_plans")).Obj();
        Assert.Equal("validation",invalid.S("issue_kind"));
        Assert.Contains("unknown or reserved idea",invalid.S("issue"));
        Assert.Equal("producer-1.toml",invalid.S("submission"));
        Assert.Equal("producer-2.toml",all.O("producer").S("submission"));
        Assert.Equal("primary-9110-undelivered",Assert.Single(all.O("episodes").O("9110").A("sessions")).Obj().S("id"));
        Assert.Equal(w.Rows("sessions").Length,all.I("calls"));
        Assert.Equal(w.Rows("sessions").Length,w.Rows("profiles").Length);
        Assert.All(w.Rows("profiles"),row=>Assert.Equal("provider-a model-a 1",row));
        Assert.Equal(1,w.Rows("sessions").Count(s=>s=="9101"));
        Assert.Equal(1,w.Rows("sessions").Count(s=>s=="9110"));
        var path=w.InBatch(BatchPlans.State,name);
        var first=all.O("episodes").O("9101");
        first.A("sessions")[0].Obj().Remove("ended");
        w.Store.Save(path,all);
        w.TenClient("run",name);
        all=w.Plans.Load(name)!;
        Assert.NotNull(all.O("episodes").O("9101").A("sessions")[0]!["ended"]);
        Assert.Equal(1,w.Rows("sessions").Count(s=>s=="9101"));
        all["deadline"]=1;
        all.O("episodes").O("9110").Remove("finished");
        all.O("episodes").O("9110")["stopped"]="held";
        w.Store.Save(path,all);
        w.TenClient("run",name);
        Assert.Contains("Budget reached",w.Finish(name).O("episodes").O("9110").S("stopped"));
        Assert.Equal(1,w.Rows("sessions").Count(s=>s=="9110"));
    }

    [Fact]
    public void Normal()
    {
        if (!Files.Regular(Path.Combine(Program.Home,"masters/part66.mp4"))) return;
        using var w=new BatchWorld(false);
        w.StandIns();
        w.History(days:8);
        w.Capture(BatchStore.Local(DateTimeOffset.UtcNow).AddHours(-1),sites:["youtube","instagram"]);
        w.Inspiration();
        w.Set(".gitignore",BatchWorld.Overlays);
        string id=Files.Digest("instagram:signal");
        w.Set("fixture.toml",w.Text("fixture.toml").Replace("[part9101]",$"[part9101]\nidea = \"{id}\""));
        w.TenClient("ten",BatchWorld.Ten);
        var batch=w.Finish(BatchWorld.Ten,80);
        Assert.Equal(["tiktok"],batch.O("numbers").A("stale").Strings());
        var lesson=batch.A("lessons").Select(Data.Obj).Single(k=>k.S("key")=="early-goon");
        Assert.Equal(["youtube"],lesson.A("platforms").Strings());
        string prompt=w.Text("producer.prompt");
        string file=w.InBatch("producer-1.toml",BatchWorld.Ten);
        Assert.Contains(file,prompt);
        Assert.Contains("Reading tools",File.ReadAllText(w.InBatch("producer-1.txt",BatchWorld.Ten)));
        Assert.Equal(w.Text("fixture.toml"),File.ReadAllText(file));
        Assert.Equal(Files.Sha(file),batch.O("producer").S("submission_sha"));
        Assert.Equal(batch.O("producer").S("id"),batch.S("plan_producer"));
        Assert.Equal(Files.Sha(file),batch.S("plan_sha"));
        Assert.Equal(Files.Sha(file),Files.Sha(w.InBatch(BatchPlans.Plan,BatchWorld.Ten)));
        if (OperatingSystem.IsLinux()) Assert.Equal(UnixFileMode.UserRead|UnixFileMode.UserWrite,File.GetUnixFileMode(file));
        Assert.Contains(lesson.S("change"),prompt);
        Assert.Contains(BatchWorld.Device,prompt);
        Assert.Contains(id,prompt);
        Assert.DoesNotContain("PRIVATE CAPTION",prompt);
        string page=File.ReadAllText(w.InBatch("part9101.md",BatchWorld.Ten));
        Assert.Contains(lesson.S("change"),page);
        Assert.Contains(BatchWorld.Device,page);
        Assert.DoesNotContain(lesson.S("evidence"),page);
        Assert.DoesNotContain(id,page);
        Assert.DoesNotContain(BatchWorld.Device,File.ReadAllText(w.InBatch("part9102.md",BatchWorld.Ten)));
        Assert.Equal(id,w.Records.Load(9101)!.O("intended").S("idea"));
        Assert.Equal(11,w.Rows("sessions").Length);
        Assert.All(w.Rows("profiles"),row=>Assert.Equal("codex-acp gpt-6.3-astra 1",row));
        var audit=Files.Load(w.InBatch("production.json",BatchWorld.Ten)).Obj();
        Assert.Equal([id],audit.A("used").Strings());
        Assert.Equal(10,audit.A("sessions").Count);
        Assert.True(audit.O("operations").N("elapsed_seconds")>=0);
        Assert.Null(audit.O("operations")["credits"]);
        Assert.Null(audit.O("operations")["queue_job_seconds"]);
        Assert.Contains("Production measurements",File.ReadAllText(w.InBatch("REPORT.md",BatchWorld.Ten)));
        Assert.Equal(10,batch.O("episodes").Select(k=>k.Value.Obj().O("finished").S("sha256")).Distinct().Count());
        w.TenClient("ten",BatchWorld.Ten);
        Assert.Equal(11,w.Rows("sessions").Length);
        Assert.False(Directory.Exists(w.At("masters")));
        string folder=w.Store.PathAt("shelf","latest");
        var playlist=File.ReadAllLines(Path.Combine(folder,"review.m3u"));
        Assert.Equal(Enumerable.Range(9101,10).Select(n=>w.At($"films/{n}/out/candidate_{n}.mp4")),
            playlist.Where(l=>!l.StartsWith('#')).Select(l=>Path.GetFullPath(l,folder)));
        Assert.Single(File.ReadAllLines(Path.Combine(folder,"released.m3u")));
        Assert.Contains("Review 10",w.TenClient("open","latest"));
        Assert.Contains("9102",w.TenClient("open","9102"));
        Assert.Contains("Review 10",w.TenClient("open",BatchWorld.Ten));
        // Simulate a legacy budget. A later local preference must not change its repair worker.
        batch.O("budget").Remove("provider");
        batch.O("budget").Remove("model");
        w.Plans.Save(batch);
        w.Set("gia.toml",w.Text("gia.toml")+"production_provider = \"provider-b\"\nproduction_model = \"model-b\"");
        w.Set("note","Change the sound of the door.");
        w.TenClient("revise","9102",w.At("note"));
        var revised=w.Finish(BatchWorld.Ten,60);
        Assert.Equal(1,batch.O("episodes").Count(k=>k.Value.Obj().O("finished").S("sha256")!=revised.O("episodes").O(k.Key).O("finished").S("sha256")));
        w.TenClient("revise","9102",w.At("note"));
        Assert.Equal(12,w.Rows("sessions").Length);
        Assert.Equal("codex-acp gpt-6.3-astra 1",w.Rows("profiles").Last());
        var story=new BatchStory(w.Store,9101);
        story.Check("review");
        string audio=w.Store.PathAt("hands_off","part9101","listen-"+Files.Digest("early 9101\n")+".json");
        File.Delete(audio);
        Assert.Throws<Failure>(()=>story.Check("review"));
        var history=File.ReadAllText(w.InBatch("production.json",BatchWorld.Ten));
        var report=new BatchSummary(w.Store).Build(BatchWorld.Ten);
        Assert.Contains("9 of 10 review movies are ready",report);
        Assert.DoesNotContain(batch.O("episodes").O("9101").O("finished").S("sha256"),report);
        Assert.Equal(history,File.ReadAllText(w.InBatch("production.json",BatchWorld.Ten)));
        Assert.DoesNotContain("films/9101/",File.ReadAllText(Path.Combine(folder,"review.m3u")));
        Assert.Contains("Review 9",w.TenClient("open","latest"));
        story.Record("workprint");
        Assert.Throws<Failure>(()=>story.Check("review"));
        story.Record("review");
        story.Check("review");
        w.Set("films/9101/out/checks/viewing.jsonl","corrupt");
        Assert.Throws<Failure>(()=>story.Check("review"));
    }
}
