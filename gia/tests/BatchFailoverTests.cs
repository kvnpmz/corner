using System.Text.Json.Nodes;
using Reqnroll;
using static Gia.Tests.BatchWorld;

namespace Gia.Tests;

internal sealed partial class BatchWorld
{
    public void Interruptions()
    {
        StandIns();
        Tool("revision",Text("bin/goose"));
        Tool("complete",Text("bin/goose").Replace("cp -R ","cp -R --update=none "));
        Tool("goose",$$"""
            [ "$GIA_BATCH_REVIEW_ONLY" = 1 ] || exit 83
            if [ "$3" = claude-acp ]; then [ "$CLAUDE_CODE_DISABLE_AUTO_MEMORY" = 1 ] || exit 84; fi
            case "$7" in
              Plan*) n=plan ;;
              *) n=$(printf '%s' "$7" | cut -d- -f2) ;;
            esac
            echo "$n $3 $5" >> routing
            printf '%s\n' "${10}" > "$n-$5.prompt"
            signal="limit-$n-$5"
            if [ -f "$signal" ]; then
              action=$(cat "$signal")
              mv "$signal" "$signal.used"
              case "$action" in
                workprint)
                  mkdir -p "films/$n"
                  cp -R "source/$n/." "films/$n/"
                  for step in script workprint; do
                    "{{Path.Combine(Environment.GetEnvironmentVariable("DOTNET_ROOT") ?? "/opt/dotnet","dotnet")}}" "{{typeof(Program).Assembly.Location}}" --project "$PWD" batch story "$n" "$step"
                  done ;;
                complete) ./bin/complete "$@" ;;
                error) echo 'failed to parse line 429, context limit reached' >&2; exit 1 ;;
                unknown) echo "You've hit your usage limit" >&2; exit 1 ;;
                short) echo 'HTTP 429. Retry-After: 4' >&2; exit 1 ;;
                down) echo 'Service unavailable' >&2; exit 1 ;;
              esac
              echo "HTTP 429 Too Many Requests. Reset at $(date -u -d '+1 day' +%FT%TZ)" >&2
              exit 1
            fi
            if [ -f "wait-$n-$5" ]; then sleep 3; fi
            case "${10}" in *"Revise this film"*) exec ./bin/revision "$@" ;; esac
            exec ./bin/complete "$@"
            """);
    }
}

[Binding]
public sealed class BatchFailoverSteps : IDisposable
{
    const string Astra="gpt-6.3-astra",Opus="opus";
    static bool Available=>Files.Regular(Path.Combine(Program.Home,"masters/part66.mp4"));
    readonly BatchWorld w=new(false);
    public void Dispose() => w.Dispose();
    JsonObject result=null!;
    string direction="",plan="";
    readonly Dictionary<string,(string Sha,DateTime Time)> before=[];
    void Remember(string file) => before[file]=(Files.Sha(file),File.GetLastWriteTimeUtc(file));

    [Given("a simulated batch where Astra runs out of quota after a workprint")]
    public void Workprint()
    {
        if (!Available) return;
        w.Interruptions();
        w.Set("gia.toml",w.Text("gia.toml")+"capacity = 1");
        Directory.CreateDirectory(w.At("films/9101"));
        File.Copy(w.At("source/9101/script.md"),w.Plans.Script(9101));
        Remember(w.Plans.Script(9101));
        w.Set("fixture.toml",w.Text("fixture.toml").Replace("[part9101]\nlane = \"proven\"","[part9101]\nlane = \"owner\""));
        w.Set("limit-9102-"+Astra,"workprint");
        w.Set("wait-9102-"+Opus);
        w.TenClient("ten",Ten);
        w.Until(()=>w.Rows("routing").Contains("9102 claude-acp opus"),40,Ten);
        var batch=w.Plans.Load(Ten)!;
        Assert.NotNull(batch.O("episodes").O("9101")["finished"]);
        plan=batch.S("plan_sha");
        direction=batch.O("episodes").O("9102").S("page_sha");
        Remember(w.At("films/9101/out/candidate.mp4"));
        Remember(w.Hands(9101,"review.json"));
        Remember(w.Plans.Script(9102));
        Remember(w.Plans.Brief(9102));
        Remember(w.Hands(9102,"workprint.json"));
        Remember(w.At("films/9102/out/work/early/night/workprint.mp4"));
        Remember(w.At("films/9102/out/candidate.mp4"));
    }

    [When("the supervisor restarts during the Opus attempt")]
    public void Restart()
    {
        if (!Available) return;
        w.Interrupt(Ten);
        w.Set("gia.toml",w.Text("gia.toml")+"production_failover = false\nproduction_model = \"changed\"");
        w.TenClient("run",Ten);
        result=w.Finish(Ten,90);
        w.TenClient("run",Ten);
    }

    [Then("each film reaches review once with its original direction and evidence")]
    public void Preserved()
    {
        if (!Available) return;
        Assert.Equal(plan,Files.Sha(w.InBatch(BatchPlans.Plan,Ten)));
        Assert.Equal(direction,Files.Sha(w.InBatch("part9102.md",Ten)));
        foreach (var (path,stamp) in before) Assert.Equal(stamp,(Files.Sha(path),File.GetLastWriteTimeUtc(path)));
        Assert.Contains("next unchecked step is review",w.Text("9102-opus.prompt"));
        Assert.Contains("gia status 9102 --resume --brief",w.Text("9102-opus.prompt"));
        Assert.DoesNotContain("Write a fresh script",w.Text("9102-opus.prompt"));
        Assert.Equal(11,w.Rows("sessions").Distinct().Count());
        Assert.Equal(11,w.Rows("sessions").Length);
        Assert.All(result.O("episodes"),pair=>
        {
            Assert.NotNull(pair.Value!["finished"]);
            new BatchStory(w.Store,int.Parse(pair.Key)).Check("review");
        });
        Assert.False(Directory.Exists(w.At("masters")));
    }

    [Then("the batch records both attempts against the same film budget")]
    public void Attempts()
    {
        if (!Available) return;
        Assert.Equal(12,result.I("calls"));
        Assert.Equal(12,w.Rows("routing").Length);
        Assert.All(w.Rows("routing").Skip(3),line=>Assert.EndsWith(" claude-acp opus",line));
        var mine=result.O("episodes").O("9102");
        var first=mine.A("sessions")[0].Obj();
        var second=mine.A("sessions")[1].Obj();
        Assert.Equal("quota",first.S("failure"));
        Assert.Equal(Astra,first.S("model"));
        Assert.Equal(Opus,second.S("model"));
        Assert.Equal(first.N("until"),second.N("until"));
        Assert.Equal(0,mine.I("failures"));
        Assert.Equal(0,result.N("pause"));
        var audit=Files.Load(w.InBatch("production.json",Ten)).Obj();
        Assert.Equal(Astra,audit.O("producer").S("model"));
        Assert.Equal(12,audit.I("calls"));
        Assert.Contains("codex-acp gpt-6.3-astra (quota) → claude-acp opus",w.Report(Ten));
        Assert.Equal(11,audit.A("sessions").Count);
        foreach (var item in audit.A("sessions").Select(Data.Obj))
        {
            Assert.Equal(plan,item.S("plan"));
            Assert.Contains(item.S("model"),new[]{Astra,Opus});
            var outcome=Files.Load(w.Hands(int.Parse(item.S("id").Split('-')[1]),item.S("id")+".json")).Obj();
            Assert.Equal(item.S("provider"),outcome.S("provider"));
            Assert.Equal(item.S("model"),outcome.S("model"));
        }
    }

}

public sealed class BatchFailoverTests
{
    const string Astra="gpt-6.3-astra",Opus="opus";
    static bool Available=>Files.Regular(Path.Combine(Program.Home,"masters/part66.mp4"));

    [Fact]
    public void SplitJobsShareTheConfiguredFallbackAndLeaveDescriptionsAlone()
    {
        using var w=new BatchWorld();
        w.Set("gia.toml",w.Text("gia.toml")+"production_failover = true");
        w.Change("films_at_once=2","films_at_once=1");
        w.Ready();
        w.Set("fail-Write-54","1");
        w.Ok("run",Name);
        var batch=w.Finish();
        Assert.All(batch.O("episodes"),item=>Assert.NotNull(item.Value!["finished"]));
        var log=Files.Load(w.InBatch("model-attempts.json")).Obj();
        var attempts=log.O("attempts").Select(k=>k.Value.Obj()).ToArray();
        Assert.Equal(7,attempts.Length);
        Assert.Equal(Astra,attempts[0].S("model"));
        Assert.Equal("quota",attempts[0].S("failure"));
        Assert.All(attempts.Skip(1),item=>Assert.Equal(Opus,item.S("model")));
        Assert.Equal(2,w.Rows("starts").Count(row=>row.StartsWith("Describe ") && row.Contains("codex-acp "+Astra)));
        Assert.Equal(2,w.Calls("Make ").Length);
    }

    [Fact]
    public void ChangedDraftStopsOnlyItsFilmAfterBothProvidersReachQuota()
    {
        if (!Available) return;
        using var w=new BatchWorld(false);
        w.Interruptions();
        w.Set("gia.toml",w.Text("gia.toml")+"""
            capacity = 1
            production_fallback_provider = "standby"
            production_fallback_model = "alternate"
            """);
        w.Set("limit-plan-"+Astra,"error");
        w.Set("limit-9101-"+Astra,"workprint");
        w.Set("limit-9101-alternate");
        w.TenClient("ten",Ten);
        var held=w.Finish(Ten);
        Assert.Equal(["plan codex-acp "+Astra,"plan codex-acp "+Astra,"9101 codex-acp "+Astra,"9101 standby alternate"],w.Rows("routing"));
        var film=held.O("episodes").O("9101");
        Assert.Equal(0,film.I("failures"));
        Assert.Equal(2,film.A("sessions").Count);
        Assert.All(film.A("sessions").Select(Data.Obj),s=>
        {
            Assert.Equal("quota",s.S("failure"));
            Assert.Equal(Files.Sha(w.Plans.Script(9101)),s.O("handoff").S("script.md"));
        });
        w.Set("films/9101/script.md","Owner edited during the pause.");
        held["pause"]=0;
        held.O("quota_until")["standby"]=0;
        held.O("budget")["batch_calls"]=5;
        w.Plans.Save(held);
        w.TenClient("run",Ten);
        var resumed=w.Finish(Ten);
        Assert.Contains("script.md changed",resumed.O("episodes").O("9101").S("stopped"));
        Assert.Equal("Owner edited during the pause.",w.Text("films/9101/script.md").Trim());
        Assert.NotNull(resumed.O("episodes").O("9102")["finished"]);
        Assert.Equal("9102 standby alternate",w.Rows("routing").Last());
        Assert.Equal(5,w.Rows("routing").Length);
    }

    [Fact]
    public void FirstResetReopensAstraAndTheRevisionRetainsNotesAndCaps()
    {
        if (!Available) return;
        using var w=new BatchWorld(false);
        w.Interruptions();
        w.Set("limit-plan-"+Astra,"short");
        w.Set("limit-plan-"+Opus,"down");
        w.TenClient("ten",Ten);
        var done=w.Finish(Ten,90);
        var previous=done.A("previous_plans");
        Assert.Equal(2,previous.Count);
        Assert.Equal("unavailable",previous[1].Obj().S("failure"));
        Assert.True(BatchStore.When(done.O("producer").S("at")).ToUnixTimeSeconds()>=previous[0].Obj().N("retry_at"));
        Assert.Equal(Astra,done.O("producer").S("model"));
        Assert.Equal(13,done.I("calls"));
        // Expire the simulated secondary outage before the owner requests a revision.
        done.O("quota_until")["claude-acp"]=0;
        done.O("budget")["film_calls"]=3;
        w.Plans.Save(done);
        w.Set("limit-9102-"+Astra,"unknown");
        w.Set("notes","Keep the same joke. Change only the door sound.");
        w.TenClient("revise","9102",w.At("notes"));
        var revised=w.Finish(Ten,50);
        var second=revised.O("episodes").O("9102");
        Assert.Equal(15,revised.I("calls"));
        Assert.Equal(3,second.A("sessions").Count);
        Assert.Equal("revision",second.A("sessions")[2].Obj().S("role"));
        Assert.Equal(Opus,second.A("sessions")[2].Obj().S("model"));
        Assert.True(second.A("sessions")[1].Obj().B("reset_unknown"));
        Assert.Contains(w.Text("notes").Trim(),w.Text("9102-opus.prompt"));
        Assert.NotEqual(done.O("episodes").O("9102").O("finished").S("sha256"),second.O("finished").S("sha256"));
        w.TenClient("revise","9102",w.At("notes"));
        Assert.Equal(15,w.Rows("routing").Length);
        w.Set("another","One more change to the same sound.");
        w.TenClient("revise","9102",w.At("another"));
        var held=w.Finish(Ten);
        Assert.Contains("Budget reached",held.O("episodes").O("9102").S("stopped"));
        Assert.Equal(15,w.Rows("routing").Length);
    }

    [Fact]
    public void ProducerFailoverAndQuotaAfterReviewKeepTheCompletedFilm()
    {
        if (!Available) return;
        using var w=new BatchWorld(false);
        w.Interruptions();
        w.Set("gia.toml",w.Text("gia.toml")+"capacity = 1");
        w.Set("limit-plan-"+Astra);
        w.Set("limit-9101-"+Opus,"complete");
        w.TenClient("ten",Ten,"--request","Preserve the owner's request.");
        var held=w.Finish(Ten,50);
        Assert.Equal(["plan codex-acp "+Astra,"plan claude-acp opus","9101 claude-acp opus"],w.Rows("routing"));
        Assert.Contains("Preserve the owner",w.Text("plan-opus.prompt"));
        Assert.Equal("quota",Assert.Single(held.A("previous_plans")).Obj().S("failure"));
        Assert.Equal(Opus,held.O("producer").S("model"));
        Assert.Equal(0,held.I("plan_errors"));
        Assert.Equal(3,held.I("calls"));
        Assert.True(held.N("pause")>held.N("deadline"));
        var done=held.O("episodes").O("9101");
        Assert.Equal(done.O("finished").S("sha256"),Assert.Single(done.A("sessions")).Obj().S("sha256"));
        Assert.All(held.O("episodes").Skip(1),p=>Assert.Contains("Quota reset outside",p.Value.Obj().S("stopped")));
        Assert.Equal("incomplete",w.Runner.Standing(Ten).Word);
        w.TenClient("run",Ten);
        w.Finish(Ten);
        Assert.Equal(3,w.Rows("routing").Length);
    }

    [Fact]
    public void InvalidOrDisabledFallbackAndOrdinaryErrorsDoNotRouteToOpus()
    {
        using var w=new BatchWorld(false);
        string config=w.Text("gia.toml");
        w.Set("gia.toml",config+"production_fallback_provider = \"claude-acp\"");
        Assert.Throws<Failure>(()=>new BatchTen(w.Place()).Budget());
        w.Set("gia.toml",config+"production_fallback_model = \"--bad\"\nproduction_fallback_provider = \"claude-acp\"");
        Assert.Throws<Failure>(()=>new BatchTen(w.Place()).Budget());
        w.Set("gia.toml",config+"production_failover = false");
        Assert.Null(new BatchTen(w.Place()).Budget()["fallback"]);
        if (!Available) return;
        w.Interruptions();
        w.Set("limit-plan-"+Astra,"error");
        w.Set("limit-9101-"+Astra);
        w.Set("gia.toml",config+"capacity = 1\nproduction_failover = false");
        w.TenClient("ten",Ten);
        var held=w.Finish(Ten);
        Assert.False(Assert.Single(held.A("previous_plans")).Obj().B("quota"));
        Assert.Equal(3,held.I("calls"));
        Assert.All(w.Rows("routing"),line=>Assert.EndsWith(" codex-acp "+Astra,line));
    }

    [Fact]
    public void BothProducersLimitedLeaveAResumablePlanAndDoNotSpendMoreCalls()
    {
        if (!Available) return;
        using var w=new BatchWorld(false);
        w.Interruptions();
        w.Set("limit-plan-"+Astra);
        w.Set("limit-plan-"+Opus);
        w.TenClient("ten",Ten);
        w.Until(()=>!w.Runner.Running(Ten),30,Ten);
        var held=w.Plans.Load(Ten)!;
        Assert.Equal("planning",held.S("state"));
        Assert.Contains("quota reset outside",held.S("producer_hold"));
        Assert.Equal(2,held.I("calls"));
        Assert.All(held.O("episodes"),p=>Assert.Empty(p.Value.Obj().A("sessions")));
        held.O("budget")["batch_calls"]=2;
        held["pause"]=0;
        held.Remove("quota_until");
        w.Plans.Save(held);
        w.TenClient("run",Ten);
        w.Until(()=>!w.Runner.Running(Ten),30,Ten);
        Assert.Contains("budget reached",w.Plans.Load(Ten)!.S("producer_hold"));
        Assert.Equal(["plan codex-acp "+Astra,"plan claude-acp opus"],w.Rows("routing"));
    }
}
