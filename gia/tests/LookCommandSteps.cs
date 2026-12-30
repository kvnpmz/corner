using System.Diagnostics;
using System.Text.Json.Nodes;
using Reqnroll;
using SkiaSharp;

namespace Gia.Tests;

internal sealed class ViewerDouble
{
    public sealed record Call(string Service,string Question,string[] Arguments,string[] Env,string[] Files,byte[][] Pictures);
    public readonly List<Call> Calls=[];
    public readonly StringWriter Notices=new();
    public string First="answers",Second="answers";
    public int[] Arm=[];
    public bool Rough,Swapped=false,Ended;
    public int Closer=4;
    public string? Movie;

    static object Fault(int[] pictures,bool rough=false)=>new
    {
        pictures,who="Gus",part=rough ? "left cuff" : "right sleeve and hand",
        wrong=rough ? "A narrow gap." : "The sleeve ends in a hollow ring.",
        should="The hand comes out of the sleeve.",level=rough ? "rough" : "broken"
    };

    ToolOutput Send(ProcessStartInfo info,string sent,CancellationToken cancel)
    {
        bool first=info.FileName=="claude";
        var args=info.ArgumentList.ToArray();
        string text;
        byte[][] images;
        if (first)
        {
            var blocks=JsonNode.Parse(sent)!["message"]!["content"].Arr();
            text=blocks[0].Obj().S("text");
            images=blocks.Skip(1).Select(b=>Convert.FromBase64String(b!["source"]!["data"].Str())).ToArray();
        }
        else
        {
            text=sent;
            images=Enumerable.Range(1,args.Length-1).Where(i=>args[i-1]=="-i").Select(i=>File.ReadAllBytes(args[i])).ToArray();
        }
        var files=Directory.EnumerateFiles(info.WorkingDirectory).Select(path=>Path.GetFileName(path)).Order().ToArray();
        Assert.Contains($"Sending {images.Length} small pictures to {(first?"Claude":"GPT")}",Notices.ToString());
        Calls.Add(new(info.FileName,text,args,info.Environment.Keys.ToArray(),files,images));
        if (Swapped && Movie!=null) File.WriteAllText(Movie,"another movie");
        string response=first ? First : Second;
        if (response=="is never asked") throw new Exception("second viewer must stay idle");
        if (response=="takes too long")
        {
            Ended=cancel.WaitHandle.WaitOne(TimeSpan.FromSeconds(3));
            cancel.ThrowIfCancellationRequested();
        }
        bool closer=text.Contains("a tenth of a second apart");
        string? error=(response,closer) switch
        {
            ("is signed out",_) => "Please run /login",
            ("has used up its allowance",_) => "usage limit reached",
            (_,true) when Closer<0 => "signed out",
            _ => null
        };
        if (error!=null) return first
            ? new(0,Data.Object(new {type="result",is_error=true,result=error}).ToJsonString(),"")
            : new(1,Data.Object(new {type="error",message=error}).ToJsonString(),"");
        int count=response=="skips pictures" ? images.Length/2 : images.Length;
        List<object> faults=[];
        if (Rough) faults.Add(Fault([4],true));
        if (response=="names pictures it never got") faults.Add(Fault([9]));
        else if (Arm.Length>0) faults.Add(Fault(Arm));
        var answer=closer ? Data.Object(new {pictures=Enumerable.Range(1,count).Select(i=>new {picture=i,seen="A sleeve.",fault=i<=Closer})}) :
            Data.Object(new {pictures=Enumerable.Range(1,count).Select(i=>new {picture=i,seen="Two hands."}),faults});
        if (!first)
        {
            Files.Save(args[Array.IndexOf(args,"-o")+1],answer);
            return new(0,Data.Object(new {type="turn.completed",usage=new {input_tokens=80,output_tokens=5}}).ToJsonString(),"");
        }
        return new(0,Data.Object(new {type="result",is_error=false,structured_output=answer,
            usage=new {input_tokens=2,cache_creation_input_tokens=90,output_tokens=7}}).ToJsonString(),"");
    }

    public Result Run(ReviewProject p,params string[] args)
    {
        Movie=p.Movie;
        return LookCommand.Run(p.Command(["look",p.Ctx.Episode.ToString()!,..args]),new ViewingServices(Send,Notices,1));
    }
}

[Binding]
[Scope(Feature="Inspect a film and make the limits of review visible")]
public sealed class LookCommandSteps : IDisposable
{
    readonly ReviewProject p=new();
    readonly ViewerDouble viewer=new();
    Result result=new();
    string previous="",before="",reason="It is an empty glove on the table.";
    string[] options=[];
    Failure? rejected;
    string Record=>p.Check(Viewing.Name);
    JsonObject Answer=>new ViewedFilm(p.Ctx,54).Standing().Look!;
    string Text=>string.Join('\n',result.Summary);
    public void Dispose()=>p.Dispose();

    public LookCommandSteps()
    {
        p.Ctx.Episode=54;
        Directory.CreateDirectory(p.Check("."));
    }

    void Run()=>result=viewer.Run(p,options);

    [Given("a finished review movie in which a sleeve ends in a hollow ring")]
    public void Broken()
    {
        p.MovieFile();
        viewer.Arm=[2,3];
        viewer.Rough=true;
    }

    [When("the filmmaker runs \"corner look 54\"")]
    public void Look()=>Run();

    [Then("a fresh viewer gets one small picture for every started second of every shot")]
    public void Shots()
    {
        var call=Assert.Single(viewer.Calls);
        Assert.Equal(4,call.Pictures.Length);
        Assert.Equal([("wall",10),("charge",31),("charge",53),("desk",72)],Viewing.Picks(new ViewedFilm(p.Ctx,54).Shots()));
        foreach (var bytes in call.Pictures)
        {
            using var image=SKBitmap.Decode(bytes);
            Assert.Equal((360,684),(image.Width,image.Height));
            Assert.True(image.GetPixel(300,600).Red>200);
            Assert.True(image.GetPixel(3,3).Green>240);
        }
        var many=Enumerable.Range(0,45).Select(i=>Data.Object(new {id=i.ToString(),start=i*40,end=i*40+40})).ToArray();
        Assert.Equal(many.Length,Viewing.Picks(many).Select(t=>t.Shot).Distinct().Count());
        Assert.True(Viewing.Picks(many).Length<=Viewing.Most);
        Assert.Equal(200,Viewing.Picks(Enumerable.Range(0,200).Select(i=>Data.Object(new {id=i.ToString(),start=i*9,end=i*9+9})).ToArray()).Length);
    }

    [Then("the finding names the person, the part, the time, the shot and its frames")]
    public void Finding()
    {
        Assert.Equal(1,result.Code);
        Assert.Contains("calls 1 thing in Part 54 broken",Text);
        Assert.Contains("1. Gus, right sleeve and hand.",Text);
        Assert.Contains("The sleeve ends in a hollow ring.",Text);
        Assert.Contains("0:01, shot charge, frames 31 and 53, at full size:",Text);
        Assert.Contains("gia look 54 --fine 1 ",Text);
        Assert.Equal(99,result.Extra["tokens"]);
        Assert.Equal(4,result.Extra["sent"]);
        Assert.Equal(Viewing.By[0],Answer.S("by"));
    }

    [Then("the filmmaker gets a picture of that place at full size")]
    public void FullSize()
    {
        string file=p.Local(Answer.A("faults")[0]!["places"]![0]!["picture"].Str());
        using var image=SKBitmap.Decode(file);
        Assert.Equal((720,1280),(image.Width,image.Height));
        Assert.True(image.GetPixel(300,600).Red>200);
    }

    [Then("a flaw the viewer calls rough is only counted")]
    public void Counted()
    {
        Assert.Contains("It also saw 1 rough place",Text);
        Assert.DoesNotContain("narrow gap",Text);
        Assert.Equal(["broken","rough"],Answer.A("faults").Select(r=>r.Obj().S("level")).ToArray());
        var again=viewer.Run(p);
        Assert.Equal(result.Summary,again.Summary);
        Assert.Equal(0,again.Extra["tokens"]);
        Assert.Single(viewer.Calls);
    }

    [When("a viewer is asked to look at a movie")]
    public void Both()
    {
        p.MovieFile();
        viewer.First="is signed out";
        Run();
    }

    [Then("it gets one page of instructions and the numbered pictures")]
    public void Page()
    {
        Assert.Equal(2,viewer.Calls.Count);
        Assert.All(viewer.Calls,r=>
        {
            Assert.Equal(File.ReadAllText(Path.Combine(Program.Home,"guides","viewer.md")),r.Question);
            Assert.Equal(4,r.Pictures.Length);
        });
        Assert.Equal(viewer.Calls[0].Pictures.Select(Directed.Digest),viewer.Calls[1].Pictures.Select(Directed.Digest));
    }

    [Then("it gets no tools, no memory and no film number")]
    public void Isolated()
    {
        var claude=viewer.Calls[0];
        var codex=viewer.Calls[1];
        Assert.Empty(claude.Files);
        Assert.Equal("",claude.Arguments[Array.IndexOf(claude.Arguments,"--tools")+1]);
        Assert.Contains("--safe-mode",claude.Arguments);
        Assert.Contains("--no-session-persistence",claude.Arguments);
        Assert.Contains("--strict-mcp-config",claude.Arguments);
        Assert.Equal(["001.jpg","002.jpg","003.jpg","004.jpg","schema.json"],codex.Files);
        Assert.Contains("--ephemeral",codex.Arguments);
        Assert.Contains("--ignore-user-config",codex.Arguments);
        Assert.Contains("read-only",codex.Arguments);
        foreach (var row in viewer.Calls)
        {
            Assert.Empty(row.Env.Except(["PATH","HOME","LANG","CLAUDE_CODE_DISABLE_AUTO_MEMORY","CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC"]));
            Assert.DoesNotContain("Part 54",row.Question);
            Assert.DoesNotContain(row.Arguments,arg=>arg.Contains("films/54"));
        }
    }

    [Given("somebody has looked at the review movie")]
    public void Seen()
    {
        Broken();
        Run();
        before=Files.Sha(Record);
        previous=p.Sha;
        viewer.Notices.GetStringBuilder().Clear();
    }

    [When(@"^(nothing has changed|the movie was made again|the owner has approved) and the filmmaker asks for a look again$")]
    public void Repeat(string change)
    {
        if (change=="the movie was made again") p.MovieFile("blue");
        else if (change=="the owner has approved") Files.Write(p.Check("release/approval.json"),"{}");
        Run();
    }

    [Then("the kept answer returns and nothing is sent")]
    public void Reuse()
    {
        Assert.Equal(previous,p.Sha);
        Assert.Equal(before,Files.Sha(Record));
        Assert.Equal(1,result.Code);
        Assert.Equal(0,result.Extra["sent"]);
        Assert.Empty(viewer.Notices.ToString());
        Assert.Single(viewer.Calls);
    }

    [Then("the new movie is looked at")]
    public void New()
    {
        Assert.NotEqual(previous,p.Sha);
        Assert.Equal(2,viewer.Calls.Count);
        Assert.Equal(p.Sha,Answer.S("sha256"));
        Assert.Equal(2,File.ReadLines(Record).Count());
    }

    [Then("nothing is sent and the record stays")]
    public void Frozen()
    {
        Assert.Contains("approved or released",Text);
        Assert.Single(viewer.Calls);
        Assert.Empty(viewer.Notices.ToString());
        Assert.Equal(3,Assert.Throws<Failure>(()=>viewer.Run(p,"--fine","1",reason)).Code);
        Assert.Equal(before,Files.Sha(Record));
        string master=p.Ctx.PathTo("masters","part54.mp4");
        Directory.CreateDirectory(Path.GetDirectoryName(master)!);
        File.Move(p.Movie,master);
        Assert.Contains(viewer.Run(p,"--tell").Summary,s=>s.Contains("Still broken"));
    }

    [Given("a finding that the picture at full size does not bear out")]
    public void BeforeReason()
    {
        Broken();
        Assert.Contains(viewer.Run(p,"--tell").Summary,s=>s.Contains("Nobody has checked this version"));
        Run();
        var notes=viewer.Run(p,"--repair");
        string text=Assert.IsType<string>(notes.Data["notes"]);
        Assert.Contains("not in this chat",text);
        Assert.Contains("shot charge, frames 31 and 53",text);
        Assert.Contains("This is not an approval. Do not release.",text);
        Assert.Contains("gia look 54 --fine 1",text);
    }

    [When("the filmmaker says in a sentence what the picture shows instead")]
    public void Explain()=>result=viewer.Run(p,"--fine","1",reason);

    [Then("the finding needs no repair in this exact movie")]
    public void Settled()
    {
        Assert.Equal(0,result.Code);
        Assert.Contains("Nothing is left to repair",Text);
        Assert.Empty(viewer.Run(p,"--repair").Summary);
        Assert.Single(viewer.Calls);
    }

    [Then("the owner hears where to look and what both sides say")]
    public void BothSides()
    {
        string text=Assert.Single(viewer.Run(p,"--tell").Summary);
        Assert.Contains("Look at 0:01 yourself",text);
        Assert.Contains("Gus, right sleeve and hand",text);
        Assert.Contains(reason,text);
    }

    [Then("\"looks fine\" is refused as a reason")]
    public void Insufficient()
    {
        Assert.Equal(2,Assert.Throws<Failure>(()=>viewer.Run(p,"--fine","1","looks fine")).Code);
        Assert.Equal(2,Assert.Throws<Failure>(()=>viewer.Run(p,"--fine","2",reason)).Code);
        p.MovieFile("blue");
        Assert.Equal(1,viewer.Run(p).Code);
        Assert.Equal(2,viewer.Calls.Count);
    }

    [Given(@"^the first viewer (answers|is signed out|skips pictures|takes too long)$")]
    public void First(string reply)
    {
        p.MovieFile();
        viewer.First=reply;
    }

    [Given(@"^the second viewer (is never asked|gets the same page and pictures|names pictures it never got|has used up its allowance)$")]
    public void Second(string reply)=>viewer.Second=reply;

    [When("a review movie needs a look")]
    public void Study()=>Run();

    [Then("the first answer counts")]
    public void Primary()
    {
        Assert.Equal(0,result.Code);
        Assert.Equal(Viewing.By[0],Answer.S("by"));
        Assert.Single(viewer.Calls);
    }

    [Then("the second answer counts and the failure is on record")]
    public void Fallback()
    {
        Page();
        Assert.Equal(0,result.Code);
        Assert.Equal(Viewing.By[1],Answer.S("by"));
        Assert.Equal("Claude: Please run /login",Assert.Single(Answer.A("missed")).Str());
    }

    [Then("neither answer counts")]
    public void Neither()
    {
        Assert.Equal(4,result.Code);
        Assert.Contains("it only looked at 2 of 4 pictures",Text);
        Assert.Contains("it named pictures that were never sent",Text);
        Assert.Null(Answer["by"]);
    }

    [Then("the film goes on and the owner hears that nobody looked")]
    public void Missed()
    {
        Assert.Equal(4,result.Code);
        Assert.Contains("Nobody could look at Part 54",Text);
        Assert.Contains("GPT: usage limit reached",Text);
        Assert.Contains("Nobody could check this version",Assert.Single(viewer.Run(p,"--tell").Summary));
        viewer.First="answers";
        Assert.Equal(0,viewer.Run(p).Code);
        Assert.Equal(Viewing.By[0],Answer.S("by"));
    }

    [Then("the first one is ended and the second answer counts")]
    public void Late()
    {
        Assert.True(viewer.Ended);
        Page();
        Assert.Equal(Viewing.By[1],Answer.S("by"));
        Assert.Equal("Claude: no answer within 1 seconds",Assert.Single(Answer.A("missed")).Str());
    }
[Given(@"^the viewer calls something broken in (two pictures of the same shot|a single picture)$")]
    public void Span(string where)
    {
        p.MovieFile();
        viewer.Arm=where=="a single picture" ? [1] : [2,3];
    }

    [When("no closer look is needed")]
    public void NoCloser()
    {
        Run();
        Assert.Single(viewer.Calls);
    }

    [When(@"^a closer look finds it in (12|3) frames in a row$")]
    public void Closer(int frames)
    {
        viewer.Closer=frames/3;
        Run();
        Assert.Equal(2,viewer.Calls.Count);
        Assert.Contains("Pictures 1 to 7: Gus, right sleeve and hand.",viewer.Calls[1].Question);
        Assert.Equal(frames,Assert.Single(Answer.A("faults")).Obj().I("lasts"));
        Assert.Equal(198,result.Extra["tokens"]);
    }

    [When("the viewer cannot take a closer look")]
    public void FailedCloser()
    {
        viewer.Closer=-1;
        Run();
        Assert.Equal(2,viewer.Calls.Count);
        Assert.Null(Assert.Single(Answer.A("faults"))!["lasts"]);
    }

    [Then("it stays broken")]
    public void Remains()
    {
        Assert.Equal(1,result.Code);
        Assert.Single(Viewing.Broken(Answer));
    }

    [Then("it is only written down")]
    public void Rough()
    {
        Assert.Equal(0,result.Code);
        Assert.Empty(Viewing.Broken(Answer));
        Assert.Equal("rough",Assert.Single(Answer.A("faults")).Obj().S("level"));
    }

    [Then("the line between the two is a third of a second")]
    public void Blink()=>Assert.Equal(1/3d,(double)Viewing.Blink/Viewing.Fps);

    [Given(@"^a review movie (nobody|somebody) has looked at$")]
    public void AskedBefore(string who)
    {
        p.MovieFile();
        if (who=="somebody")
        {
            Run();
            viewer.Notices.GetStringBuilder().Clear();
        }
    }

    [Given("another cut of the film, named by its path")]
    public void Alternate()
    {
        p.MovieFile();
        string alternate=p.Local("alternative.mp4");
        p.MovieFile("blue",target:alternate);
        options=["--movie",alternate,"--by",Viewing.By[1]];
        viewer.Arm=[2,3];
    }

    [Given("reference footage, or a file from anywhere")]
    public void ThirdParty()
    {
        p.MovieFile();
        string path=p.Ctx.PathTo("reference","other.mp4");
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        File.Copy(p.Movie,path);
        options=["--movie",path];
    }

    [When("the filmmaker asks for a look at it")]
    public void Ask()
    {
        try { Run(); }
        catch (Failure e) { rejected=e; }
    }

    [Then("a line says how many pictures go to whom before they leave")]
    public void Notice()
    {
        Assert.Null(rejected);
        Assert.Single(viewer.Calls);
        Assert.Equal("Sending 4 small pictures to Claude (claude-opus-5-6)\n",viewer.Notices.ToString());
    }

    [Then("the kept answer returns without such a line")]
    public void Reused()
    {
        Assert.Null(rejected);
        Assert.Empty(viewer.Notices.ToString());
        Assert.Single(viewer.Calls);
        Assert.Equal(0,result.Extra["sent"]);
        Assert.Contains("Nothing is broken in Part 54",Text);
    }

    [Then("its pictures are looked at and nothing is kept")]
    public void Named()
    {
        Assert.Null(rejected);
        Assert.Equal("codex",Assert.Single(viewer.Calls).Service);
        Assert.Contains("broken 0:01 in charge: Gus, right sleeve and hand",Text);
        Assert.False(File.Exists(Record));
        Assert.Equal(1,result.Code);
        Assert.Equal(2,Assert.Throws<Failure>(()=>viewer.Run(p,"--movie",p.Movie,"--by","unknown")).Code);
        Assert.Equal(2,Assert.Throws<Failure>(()=>viewer.Run(p,"--by",Viewing.By[0])).Code);
    }

    [Then("it is refused because nothing shows that Corner made it")]
    public void Unknown()
    {
        Assert.NotNull(rejected);
        Assert.Equal(3,rejected.Code);
        foreach (string name in new[] {"films/54/media/clip.mp4","downloads/movie.mp4","line.mp4"})
        {
            string path=p.Ctx.PathTo(name);
            Directory.CreateDirectory(Path.GetDirectoryName(path)!);
            File.Copy(p.Movie,path);
            Assert.Equal(3,Assert.Throws<Failure>(()=>viewer.Run(p,"--movie",path)).Code);
        }
        Assert.Empty(viewer.Calls);
        Assert.Empty(viewer.Notices.ToString());
    }

    [Then("no other command of Corner ever sends a picture")]
    public void OnlyLook()
    {
        var callers=Directory.EnumerateFiles(Path.Combine(Program.Home,"app"),"*.cs",SearchOption.AllDirectories)
            .Where(path=>new[] {"Viewing.Look(","Viewing.Elsewhere("}.Any(s=>File.ReadAllText(path).Contains(s,StringComparison.Ordinal)))
            .Select(path=>Path.GetFileName(path)!).ToArray();
        Assert.Equal(["LookCommand.cs"],callers);
    }
}
