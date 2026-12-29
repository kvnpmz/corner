using System.Diagnostics;
using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class ListenCommandTests : IDisposable
{
    readonly ReviewProject p=new();
    public void Dispose()=>p.Dispose();

    [Theory]
    [InlineData("Key card. Under my drink.","Key card. Under my dream.","drink","dream")]
    [InlineData("What drop?","What D R O","drop","D R O")]
    [InlineData("She’s doing a great job.","He's doing a great job.","She's","He's")]
    [InlineData("Never seen him before.","Never seen before.","seen him","seen")]
    [InlineData("Him first.","First.","Him first","First")]
    [InlineData("Same words!","same words",null,null)]
    [InlineData("Ooh!","",null,null)]
    public void DifferingPhrases(string caption,string heard,string? before,string? after)
    {
        var pair=Dialogue.Differing(caption,heard);
        Assert.Equal(before,pair?.Caption);
        Assert.Equal(after,pair?.Heard);
    }

    [Fact]
    public void WindowsAreBoundedAndTheSourceIsStillTheSame()
    {
        string file=p.Tone("library/vo/cache/hidden.wav");
        var clip=new Recording(file+"@0.1:0.3");
        Assert.Equal(.2,clip.Seconds,6);
        Assert.Equal(44+4800*2,clip.Wav().Length);
        Assert.Equal(2,Assert.Throws<Failure>(()=>new Recording(file+"@0.2:0.1")).Code);
        Assert.Equal(2,Assert.Throws<Failure>(()=>new Recording(file+"@0.2:0.21")).Code);
        Assert.Equal(2,Assert.Throws<Failure>(()=>new Recording(file+"@1:2")).Code);
        var room=new Recording(file+"@0.1:0.3",room:.1);
        Assert.Equal(.4,room.Seconds,6);
        Assert.True(Math.Abs(BitConverter.ToInt16(room.Pcm,2))<100);
        Assert.True(Math.Abs(BitConverter.ToInt16(room.Pcm,room.Pcm.Length-2))<100);
        var other=new Recording(p.Tone("library/vo/cache/second.wav",.3));
        Assert.Equal(2,Assert.Throws<Failure>(()=>new Enquiry("Which?",[clip,clip,other])).Code);
        Assert.Equal(2,Assert.Throws<Failure>(()=>new Enquiry("Which?",[clip,clip,clip,clip,clip,clip,clip])).Code);
        Assert.Equal(2,Assert.Throws<Failure>(()=>new Enquiry("Which?",[other],["same","same"])).Code);
        File.AppendAllText(file,"changed");
        var judge=new HearingDouble();
        var ears=new Listening(p.Ctx,open:judge.Open,notice:TextWriter.Null);
        Assert.Equal(3,Assert.Throws<Failure>(()=>ears.Ask(new Enquiry("Which?",[clip,other]))).Code);
        Assert.Empty(judge.Heard);
    }

    [Fact]
    public void PositionReferencesExcludeQuotedSpeechAndEachOrderMustAgree()
    {
        var clips=new[] {.1,.2,.3}.Select((volume,i)=>new Recording(p.Tone($"library/vo/cache/clip{i}.wav",volume))).ToArray();
        var enquiry=new Enquiry("Which has a dropout in the second take or recording #3? \"the first take\"",clips);
        Assert.Equal(3,enquiry.Questions.Count);
        Assert.Equal(3,enquiry.Questions.Select(q=>q.Clips[0]).Distinct().Count());
        foreach (var q in enquiry.Questions)
        {
            Assert.Contains("take B or take C",q.Prompt);
            Assert.Contains("\"the first take\"",q.Prompt);
            Assert.Contains("Audio #1 is take "+q.Order[0],q.Prompt);
        }
        var judge=new HearingDouble {First=true};
        var answers=new Listening(p.Ctx,open:judge.Open,notice:TextWriter.Null).Ask(enquiry);
        Assert.Null(answers[0]["verdict"]);
        Assert.Equal(3,answers[0].O("tally").Count);
    }

    [Fact]
    public void CorruptCachesCostAQuestionAndFreshOverridesAnIntactAnswer()
    {
        var judge=new HearingDouble();
        var clip=new Recording(p.Tone("library/vo/cache/clip.wav"));
        var enquiry=new Enquiry("What happens?",[clip]);
        JsonObject Ask(bool fresh=false)=>new Listening(p.Ctx,fresh,open:judge.Open,notice:TextWriter.Null)
            .Ask(enquiry)[0].A("answers")[0].Obj();
        Assert.False(Ask().B("reused"));
        Assert.True(Ask().B("reused"));
        string path=p.Ctx.PathTo(".build","listening","answers",enquiry.Questions[0].Key+".json");
        Files.Write(path,"{");
        Assert.False(Ask().B("reused"));
        Assert.False(Ask(true).B("reused"));
        Assert.Equal(3,judge.Heard.Count);
    }

    [Theory]
    [InlineData("apiKey","ChatGPT sign-in only")]
    [InlineData("text","does not offer")]
    [InlineData("limit","usage limit")]
    [InlineData("invalid","unreadable answer")]
    [InlineData("absent","did not reach")]
    [InlineData("stop","stopped")]
    [InlineData("late","in time")]
    [InlineData("ok","")]
    public void ServerProtocolUsesAnIsolatedStandIn(string plan,string problem)
    {
        if (OperatingSystem.IsWindows()) return;
        var recording=new Recording(p.Tone("library/vo/cache/audition.wav"));
        var enquiry=new Enquiry("Does the level change?",[recording]);
        string? scratch=null;
        ProcessStartInfo Mock(string folder)
        {
            scratch=folder;
            string script="""
                plan=$1
                while IFS= read -r line
                do
                    case "$line" in
                        *'"method":"initialize"'*) echo '{"id":1,"result":{}}' ;;
                        *'"method":"initialized"'*) ;;
                        *'"method":"account/read"'*)
                            if [ "$plan" = apiKey ]; then echo '{"id":2,"result":{"account":{"type":"apiKey"}}}'; else echo '{"id":2,"result":{"account":{"type":"chatgpt"}}}'; fi ;;
                        *'"method":"model/list"'*)
                            if [ "$plan" = text ]; then echo '{"id":3,"result":{"data":[]}}'; else echo '{"id":3,"result":{"data":[{"model":"gpt-6.3-astra","inputModalities":["audio"]}]}}'; fi ;;
                        *'"method":"thread/start"'*)
                            case "$line" in *'"ephemeral":true'*'"isolatedDynamicTools":true'*'"dynamicTools":[]'*'"environments":[]'*) ;; *) exit 8 ;; esac
                            echo '{"id":4,"result":{"thread":{"id":"sample"}}}' ;;
                        *'"method":"turn/start"'*)
                            case "$line" in *audition.wav*) exit 9 ;; *localAudio*) ;; *) exit 10 ;; esac
                            [ "$plan" != stop ] || exit 12
                            echo '{"id":5,"result":{}}'
                            [ "$plan" != late ] || continue
                            echo '{"method":"account/rateLimits/updated","params":{"rateLimits":{"secondary":{"windowDurationMins":10080,"usedPercent":25}}}}'
                            echo '{"method":"thread/tokenUsage/updated","params":{"threadId":"sample","tokenUsage":{"total":{"inputTokens":12,"outputTokens":6}}}}'
                            echo '{"method":"error","params":{"threadId":"sample","willRetry":true}}'
                            if [ "$plan" = limit ]; then echo '{"method":"turn/completed","params":{"threadId":"sample","turn":{"status":"failed","error":{"codexErrorInfo":"usageLimitExceeded","message":"no hours left"}}}}'; continue; fi
                            case "$plan" in
                                invalid) echo '{"method":"item/completed","params":{"threadId":"sample","item":{"type":"agentMessage","text":"bad"}}}' ;;
                                absent) echo '{"method":"item/completed","params":{"threadId":"sample","item":{"type":"agentMessage","text":"{\"arrived\":false,\"heard\":\"nothing\"}"}}}' ;;
                                *) echo '{"method":"item/completed","params":{"threadId":"sample","item":{"type":"agentMessage","text":"{\"arrived\":true,\"heard\":\"It drops.\"}"}}}' ;;
                            esac
                            echo '{"method":"turn/completed","params":{"threadId":"sample","turn":{"status":"completed"}}}' ;;
                    esac
                done
                """;
            var info=ProcessTool.Info("sh",["-c",script,"fake",plan],folder);
            info.Environment.Clear();
            info.Environment["HOME"]=folder;
            return info;
        }
        var ears=new Listening(p.Ctx,wait:plan=="late" ? 1 : 10,open:(ctx,cancel)=>new CodexJudge(ctx,cancel,Mock),notice:TextWriter.Null);
        if (problem.Length==0)
        {
            var answer=Assert.Single(ears.Ask(enquiry)[0].A("answers")).Obj();
            Assert.Equal("It drops.",answer.S("heard"));
            Assert.Equal(1,answer.I("waits"));
            Assert.Equal(18,ears.Tokens);
            Assert.Equal(25,ears.Week);
        }
        else
        {
            var error=Assert.Throws<Failure>(()=>ears.Ask(enquiry));
            Assert.Equal(4,error.Code);
            Assert.Contains(problem,error.Message);
            Assert.False(Directory.Exists(p.Ctx.PathTo(".build","listening","answers")));
        }
        Assert.NotNull(scratch);
        Assert.False(Directory.Exists(scratch));
    }
}
