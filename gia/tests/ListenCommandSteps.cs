using System.Collections.Concurrent;
using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

internal sealed class HearingDouble : IHearingJudge
{
    public double? Week=>12;
    public string? Prefer,Error;
    public bool First;
    public readonly ConcurrentBag<HearingQuestion> Heard=[];
    public int Started;
    public IHearingJudge Open(Context ctx,CancellationToken cancel)
    {
        Interlocked.Increment(ref Started);
        return this;
    }

    public JsonObject Ask(HearingQuestion q,CancellationToken cancel)
    {
        Heard.Add(q);
        if (Error!=null) throw Failure.Missing(Error);
        var answer=Data.Object(new {arrived=true,heard="It sinks at the end."});
        if (q.Schema.O("properties")["choice"] is JsonObject choices)
        {
            string[] values=choices.A("enum").Strings();
            int which=Array.FindIndex(q.Clips,c=>c.Sha256==Prefer);
            string choice=First ? values[0] : which>=0 ? values[which] : values.Contains("no") ? "no" : values[0];
            answer["choice"]=choice;
            if (q.Clips.Length>1) answer["heard"]=choice+" is louder.";
        }
        return Data.Object(new {answer,seconds=.1,waits=0,input_tokens=7,output_tokens=3});
    }
    public void Dispose() {}
}

[Binding]
[Scope(Feature="Inspect a film and make the limits of review visible")]
public sealed class ListenCommandSteps : IDisposable
{
    readonly ReviewProject p=new();
    readonly HearingDouble judge=new();
    readonly StringWriter sent=new();
    string quiet="",loud="",firstLine="";
    JsonObject report=[];
    public void Dispose()=>p.Dispose();

    JsonObject Ask(params string[] args)=>Data.Object(Listen.Run(p.Command(["listen",..args]),judge.Open,sent).Data);
    Result Review(params string[] args)=>ReviewCommand.Run(p.Command(["review","26",..args]),judge.Open,sent);

    [Given("the filmmaker has not explicitly requested remote listening")]
    public void Local()=>p.MovieFile(width:72,frames:30,sound:true);

    [When("a film is built, checked or reviewed locally")]
    public void Inspect()
    {
        var plan=Review("--speech","--dry-run");
        string file=p.Ctx.PathTo((string)plan.Artifacts["listening_page"]!);
        Assert.False(File.Exists(file));
        var result=Review("--speech");
        Assert.Equal(0,result.Code);
        Assert.Contains("What &lt;drop&gt;?",File.ReadAllText(file));
        var rows=Data.Object(result.Data).A("speech");
        Assert.Equal(["what","daddy"],rows.Select(r=>r.Obj().S("id")).ToArray());
        Assert.Equal(44+12000*4,new FileInfo(p.Ctx.PathTo(rows[0].Obj().S("line_clip"))).Length);
        Assert.Equal(44+36000*4,new FileInfo(p.Ctx.PathTo(rows[0].Obj().S("context_clip"))).Length);
        Review("--line","song","--ask","How does it sound?","--dry-run");
    }

    [Then("no remote opinion is requested")]
    public void NoRequests()
    {
        Assert.Equal(0,judge.Started);
        Assert.Empty(sent.ToString());
        string[] callers=Directory.EnumerateFiles(Path.Combine(Program.Home,"app"),"*.cs",SearchOption.AllDirectories)
            .Where(file=>File.ReadAllText(file).Contains("ears.Ask(",StringComparison.Ordinal))
            .Select(Path.GetFileName).Order().ToArray()!;
        Assert.Equal(["DialoguePage.cs","Listen.cs"],callers);
    }

    [Then("an explicit request for a clip from a known reference directory is refused even with an ownership assertion")]
    public void Refuse()
    {
        foreach (string folder in new[] {"ref","reference","downloads/other","Silent_Hill_Reference"})
        {
            string file=p.Tone(folder+"/song.wav");
            foreach (var flags in new string[][] {[],["--ours"]})
            {
                var error=Assert.Throws<Failure>(()=>Ask([file,"--ask","What?",..flags]));
                Assert.Equal(3,error.Code);
                Assert.Contains("stays on this computer",error.Message);
            }
        }
        foreach (string name in new[] {"line.wav","films/26/media/source.wav","films/26/out/ref-cut.wav"})
        {
            string file=p.Tone(name);
            Assert.Contains("Add --ours",Assert.Throws<Failure>(()=>Ask(file,"--ask","What?")).Message);
        }
        Assert.Equal(0,judge.Started);
        Assert.Empty(sent.ToString());
        Assert.Equal(1,Ask(p.Ctx.PathTo("line.wav"),"--ours","--ask","What?").O("usage").I("asked"));
    }

    [Given("the caller explicitly asks about eligible recordings")]
    public void Asked()
    {
        quiet=p.Tone("library/vo/cache/quiet.wav",.12);
        loud=p.Tone("library/vo/cache/loud.wav",.6);
        judge.Prefer=new Recording(loud).Sha256;
        var original=Ask(quiet,loud,"--ask","Which is louder?");
        Assert.Equal("B",original.S("verdict"));
        Assert.Equal(2,original.O("usage").I("asked"));
        Assert.Equal(20,original.O("usage").I("tokens"));
        Assert.Equal(2,judge.Heard.Count);
        firstLine=sent.ToString();
        sent.GetStringBuilder().Clear();
    }

    [When("only the names or order change for an equivalent cached question")]
    public void Renamed()
    {
        string alias=Path.ChangeExtension(loud,"renamed.wav");
        File.Copy(loud,alias);
        report=Ask(alias,quiet,"--ask"," Which  is louder? ");
    }

    [Then("the answers correspond to the right recordings without sending them again")]
    public void Reused()
    {
        Assert.Equal("A",report.S("verdict"));
        Assert.Equal(2,report.O("usage").I("reused"));
        Assert.Equal(0,report.O("usage").I("asked"));
        Assert.All(report.A("answers").Select(Data.Obj),r=>
        {
            Assert.True(r.B("reused"));
            Assert.Equal("A is louder.",r.S("heard"));
        });
        Assert.Equal(1,judge.Started);
        Assert.Empty(sent.ToString());
    }

    [Then("identical samples need no comparison request")]
    public void Same()
    {
        var equal=Ask(loud,loud,"--ask","Which is louder?");
        Assert.Equal("identical samples",equal.S("verdict"));
        Assert.Empty(equal.A("answers"));
        Assert.Empty(sent.ToString());
        Assert.Equal(1,judge.Started);
    }

    [Then("a new transmission is announced")]
    public void Announced()
    {
        Assert.Equal($"Sending 2.0 s of sound and 2 questions to OpenAI ({HearingQuestion.Model})\n",firstLine);
        Ask(loud,"--ask","What?");
        Assert.Contains("Sending 1.0 s of sound and 1 question to OpenAI",sent.ToString());
    }

    [Given("a question with fixed choices about one recording")]
    public void Choices()
    {
        loud=p.Tone("library/vo/cache/louder.wav");
        judge.First=true;
    }

    [When("reversing the choices changes the preferred answer")]
    public void Positional()
    {
        report=Ask(loud,"--ask","Which word?","--choices","mayday,maybe");
        Assert.Contains(judge.Heard,q=>q.Prompt.Contains("\"mayday\" or \"maybe\""));
        Assert.Contains(judge.Heard,q=>q.Prompt.Contains("\"maybe\" or \"mayday\""));
    }

    [Then("there is no stable verdict")]
    public void Unsettled()
    {
        Assert.Null(report["verdict"]);
        Assert.Equal(1,report.O("tally").I("mayday"));
        Assert.Equal(1,report.O("tally").I("maybe"));
        Assert.Equal("unsure",HearingState());
        string HearingState()
        {
            Assert.True(Hearing.Note(p.Ctx,[new Recording(loud)],[report]));
            return Assert.Single(Hearing.About(p.Ctx,Files.Sha(loud),[]).Rows).S("state");
        }
    }

    [Then("unavailable service cannot be recorded as a successful answer")]
    public void Unavailable()
    {
        judge.Error="the usage limit is reached";
        int count=Directory.GetFiles(p.Ctx.PathTo(".build","listening","answers")).Length;
        var failed=Assert.Throws<Failure>(()=>Ask(loud,"--ask","Which syllable is unclear?"));
        Assert.Equal(4,failed.Code);
        Assert.Equal(count,Directory.GetFiles(p.Ctx.PathTo(".build","listening","answers")).Length);
        judge.Error=null;
        var retry=Ask(loud,"--ask","Which syllable is unclear?");
        Assert.Equal(1,retry.O("usage").I("asked"));
    }

    [Given("a packet exists for the current movie")]
    public void PacketExists()
    {
        p.MovieFile(width:72,frames:30,sound:true);
        p.PacketData();
        Assert.Contains("Nobody asked it about this movie.",File.ReadAllText(p.Check(Packet.Page)));
    }

    [When("the filmmaker explicitly asks about an unflagged line")]
    public void AskUnflagged()
    {
        judge.Error="the ChatGPT usage limit is reached";
        Assert.Equal(0,Review("--line","song","--listen").Code);
        var unavailable=Hearing.About(p.Ctx,p.Sha,["song"]);
        Assert.Equal("unavailable",Assert.Single(unavailable.Rows).S("state"));
        Assert.Equal(["song"],unavailable.Never);
        judge.Error=null;
        var result=Review("--line","song,what","--ask","Does it drift?");
        Assert.Equal(0,result.Code);
        Assert.Contains(result.Summary,s=>s.Contains("requested • It sinks at the end."));
        Assert.Single(judge.Heard,q=>q.Prompt=="Does it drift?");
    }

    [Then("the answer is associated with that recording and available for review")]
    public void Described()
    {
        var (rows,never)=Hearing.About(p.Ctx,p.Sha,["what","daddy","song"]);
        Assert.Equal(["daddy"],never);
        Assert.Equal(["what","song"],rows.Select(r=>r.S("line")).ToArray());
        Assert.Contains("song: \"Does it drift?\" It sinks at the end (new answer).",File.ReadAllText(p.Check(Packet.Page)));
        Assert.NotNull(Packet.Saved(p.Ctx,26,p.Sha));
        Assert.Empty(Hearing.About(p.Ctx,new string('a',64),["song"]).Rows);
        string altered=p.Local("other-picture.mp4");
        ProcessTool.Run("ffmpeg",["-v","error","-f","lavfi","-i","color=c=blue:s=72x128:r=30:d=1","-i",p.Movie,
            "-map","0:v","-map","1:a","-c:a","copy","-threads","1","-y",altered]).Require("changed picture fixture");
        string hash=Files.Sha(altered);
        var again=Hearing.About(p.Ctx,hash,["song"],Hearing.Sound(altered));
        Assert.Empty(again.Never);
        Assert.All(again.Rows,r=>Assert.Contains("about an earlier cut with exactly this sound",Hearing.Describe(r,hash)));
    }

    [Then("a release already in progress keeps its original packet")]
    public void Frozen()
    {
        string page=Files.Sha(p.Check(Packet.Page)),record=Files.Sha(p.Check(Hearing.Name));
        Files.Write(p.Check("release/state.json"),"{}");
        Assert.False(Hearing.Note(p.Ctx,[new Recording(p.Movie)],line:"song",error:"changed"));
        Packet.Refresh(p.Ctx);
        Assert.Equal(page,Files.Sha(p.Check(Packet.Page)));
        Assert.Equal(record,Files.Sha(p.Check(Hearing.Name)));
    }
}
