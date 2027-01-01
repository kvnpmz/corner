using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia.Tests;

public sealed partial class GuideCommands
{
    [Theory]
    [InlineData("lights","evening")]
    [InlineData("acting","moods")]
    [InlineData("business","grips")]
    [InlineData("footwork","gaits")]
    [InlineData("gestures","almost")]
    public void ShowTheDirectorTheActualHouseChoices(string name,string example)
    {
        var ctx=new Context(Root,["help",name]);
        string file="house/"+name+".lua";
        string[] lines=Catalog.LookUp(ctx,file);
        Assert.Equal(name+" is "+file,lines[0]);
        Assert.DoesNotContain("It has no description.",lines);
        Assert.Contains(lines,line=>line.Contains(example,StringComparison.Ordinal));
        Assert.Equal(Read(file).ReplaceLineEndings("\n").TrimEnd(),"--- "+string.Join('\n',lines.Skip(1)));
    }

    [Fact]
    public void ThePrintedWheelAndRadioPositionsReachTheInstalledCar()
    {
        string paragraph=Read("guides/Directing-Cast.md").Split("**Reaching for the wheel or radio.**")[1].Split('\n')[0];
        string[] terms=Regex.Matches(paragraph,@"\x60([^\x60]+)\x60").Select(m=>m.Groups[1].Value).ToArray();
        Assert.Equal(8,terms.Length);
        using var film=new ReviewProject();
        var ctx=film.Ctx;
        Files.Write(Files.Inside(ctx.Film,"scene.lua"),"return {"+string.Join(",",terms)+"}");
        using var lua=new FilmLua(ctx.Film,ctx.House);
        var points=lua.Read("scene").Arr();
        var hub=Vec.From(points[0]);
        Assert.Equal(Cabin.Hub,hub);
        Assert.Equal(Cabin.Radius,points[1].Num());
        Assert.Equal(Cabin.Tilt,PinkCoupe.SteeringTilt);
        var turn=Model.Rx(Cabin.Tilt);
        var top=hub+turn*new Vec(0,Cabin.Radius,0);
        Assert.True((top-Vec.From(points[4])).Length<1e-12);
        static Vec[] Corners(Tri t) => [t.A,t.B,t.C];
        bool OnRim(Vec v)
        {
            var p=turn.T*(v-hub);
            double dr=Math.Sqrt(p.X*p.X+p.Y*p.Y)-Cabin.Radius;
            return Math.Abs(Math.Sqrt(dr*dr+p.Z*p.Z)-points[3].Num())<.00015;
        }
        var rim=CarClearance.Triangles("steering").Where(t=>Corners(t).All(OnRim)).ToArray();
        Assert.Equal(512,rim.Length);
        Assert.InRange(rim.SelectMany(Corners).Min(p=>(p-top).Length),.0158,.0161);
        var left=Vec.From(points[5]);
        var right=Vec.From(points[6]);
        var radii=Vec.From(points[7]);
        Assert.True(left.X<0 && right.X>0);
        var dash=CarClearance.Triangles("dash");
        foreach (Vec centre in new[] {left,right})
        {
            bool OnKnob(Vec v) => Math.Abs(((v-centre)/radii).Length-1)<.0001;
            Assert.Equal(64,dash.Count(t=>Corners(t).All(OnKnob)));
        }
        string[] answer=Catalog.LookUp(new Context(Root,["help","--no-films","Model.Cabin.Radius"]),"Model.Cabin.Radius",false);
        Assert.Contains("Model.Cabin.Radius is app/Model/Cabin.cs:",answer[0]);
        Assert.Contains(answer,line=>line.Contains("Radius = "+terms[1]));
    }

    [Theory]
    [InlineData(1.138,4.5,4.6,577,125,526,79)]
    [InlineData(1.05,21,21.3,581,127,527,101)]
    public void TheSeatBeltStaysJoinedWhenACameraSeesItEdgeOn(double height,double low,double high,int x0,int y0,int x1,int y1)
    {
        string guide=Read("guides/Directing-Cast.md").Split("**Seat belt.**")[1].Split("**Reaching for the wheel")[0];
        string call=Regex.Match(guide,@"\x60(m:belt.+?)\x60").Groups[1].Value;
        string command=Regex.Match(guide,@"\x60(\./gia direct .+?)\x60").Groups[1].Value;
        var ctx=new Context(Root,Split(command.Replace(" N "," 42 "))[1..]);
        var args=ctx.Parse(values:"at");
        Assert.Equal(2,args.All("at").Length);
        using var film=new WorkshopGuestFilm();
        film.Write("scene",$$"""
            return {version=1,["end"]=44,actors={G={stand={0,0,0} } },
                cameras={inside={.151,{{height.ToString(System.Globalization.CultureInfo.InvariantCulture)}},.422,.333,.758,-.062,57} },
                shots={ {id="drive",at=0,camera="inside",visible={"G"} } },actions=array{} }
            """);
        film.Write("checks","return {}");
        film.Write("set",$$"""
            local d=require("house.drawing")
            local pos,rot=vec(0,0,0),identity()
            local function pose(k,f) return d.ride(f,true,{},pos,rot) end
            local function details(k,m,p) {{call}} end
            return {pose=pose,details=details}
            """);
        using var play=film.Open();
        var (pose,mesh)=play.Person("G",42);
        Assert.Equal(21,pose.Strap.Length);
        var p=pose.Strap[18];
        var q=pose.Strap[19];
        var rows=Positions.Where(play,args[2],at:args.All("at")).Select(Data.Obj).Where(r=>r["point"]!=null).ToArray();
        Assert.Equal(2,rows.Length);
        Assert.Equal(new[]{x0,y0},rows[0].A("px").Select(Data.Int).ToArray());
        Assert.Equal(new[]{x1,y1},rows[1].A("px").Select(Data.Int).ToArray());
        var lens=play.Show.Cameras[42];
        Assert.Equal(new[]{x0,y0},Eyes.Project(lens,p));
        Assert.Equal(new[]{x1,y1},Eyes.Project(lens,q));
        var view=Look.View(lens,9d/16);
        Vec Screen(Vec point)
        {
            var (x,y,_,w)=view.Project(point);
            return new((1+x/w)*360,(1-y/w)*640,0);
        }
        var half=new Vec(.026*.83,-.026*.57,0);
        var faces=MeshChecks.Triangles(mesh.Batches["cloth"]);
        var corners=faces.SelectMany(t=>new[] { t.A,t.B,t.C }).ToArray();
        foreach (Vec end in new[]{p,q})
        foreach (Vec side in new[]{end-half,end+half})
            Assert.True(corners.Count(c=>(c-side).Length<1e-6)>=2);
        double width=(Screen(p+half)-Screen(p-half)).Cross((Screen(q)-Screen(p)).Unit).Length;
        Assert.InRange(width,low,high);
    }

    static Dictionary<string,string> LateBus()
    {
        string guide=string.Join("\n",new[]{"Script","Set","Sound","Review"}
            .Select(chapter=>Read($"guides/Directing-{chapter}.md"))).ReplaceLineEndings("\n");
        return Regex.Matches(guide,@"(?m)^\*\*Sample file\*\* \x60([a-z]+\.[a-z]+)\x60\n\n\x60{3}(lua|markdown)\n([\s\S]*?)^\x60{3}$")
            .ToDictionary(m=>m.Groups[1].Value,m=>m.Groups[3].Value);
    }

    static string[] Snippets(string name,string heading)
    {
        string body=Read("guides/"+name+".md").ReplaceLineEndings("\n").Split("\n## "+heading+"\n")[1].Split("\n## ")[0];
        return Regex.Matches(body,@"(?m)^\x60{3}lua\n([\s\S]*?)^\x60{3}$").Select(m=>m.Groups[1].Value).ToArray();
    }

    [Fact]
    public void ThePrintedGuestBringsHerOwnPaintingAndActing()
    {
        string[] shown=Snippets("Directing-Cast","Adding a character");
        Assert.Equal(2,shown.Length);
        using var film=new WorkshopGuestFilm();
        film.Write("checks",shown[0]);
        film.Write("usher",shown[1]);
        using var play=film.Open();
        Assert.Equal(4204,play.Actor("V").Design.Seed);
        Assert.Equal(.6,play.Pose("V",12).Smile,10);
        Assert.Equal(0,play.Pose("V",0).Smile,10);
        Assert.Contains("guest.V.ribbon",play.Person("V",12).Mesh.Pack().Keys);
        Assert.Equal([0,12,23],PoseChecks.Samples(play)["V"].ToArray());
    }

    [Fact]
    public void ThePrintedCueListMovesTheDishAndTheWalker()
    {
        string snippet=Assert.Single(Snippets("Directing-Movement","Looks, hands, props and walks"));
        using var p=new ReviewProject();
        var ctx=p.Ctx;
        Files.Write(Files.Inside(ctx.Film,"scene.lua"),"local scene="+snippet+"""
            scene.version=1
            scene["end"]=240
            scene.cameras={both={0,1.6,4,0,1,0,40}}
            scene.shots={{id="exchange",at=0,camera="both",visible={"G","C"}}}
            return scene
            """);
        Files.Write(Files.Inside(ctx.Film,"voices.lua"),"return {silent=true,lines={}}");
        using var lua=new FilmLua(ctx.Film,ctx.House);
        var show=Directed.Play(ctx,lua,[],checkLength:false);
        var crew=Performance.Playback(show.Plan,show.Animation);
        Assert.Equal(.1,crew.Prop("dish",0).At.Z,9);
        Assert.Equal(-.2,crew.Prop("dish",52).At.Z,9);
        Assert.Equal(.9,show.Animation.Actors["G"][130][show.Animation.Slots["x"]],9);
        Assert.True((crew.Prop("phone",185).At-crew.Prop("phone",230).At).Length>.01);
        Assert.NotEmpty(Footsteps.Contacts(show.Animation.Actors.ToDictionary(x=>x.Key,
            x=>x.Value.Select(r=>r[show.Animation.Slots["walk"]]).ToArray())));
    }

    [Fact]
    public void AHandCanBeClearWhileThePrintedBodyCheckFindsAnOverlap()
    {
        string snippet=Snippets("Directing-Checks","Extra checks").Single(sample=>sample.Contains("function checks.crossings"));
        string checks="local checks={}\n"+snippet+"\nreturn checks";
        using var film=new ClearanceFilm();
        JsonObject scene=BusinessFilm.Scene("{}");
        scene.O("actors")["G"]=JsonNode.Parse("""{"stand":[-0.3,0,0]}""");
        scene.A("shots")[0].Obj().A("visible").Add("G");
        scene.A("shots").Add(JsonNode.Parse("""{"id":"alone","at":74,"visible":["M"],"camera":"one"}"""));
        scene.A("shots").Add(JsonNode.Parse("""{"id":"again","at":79,"visible":["G","M"],"camera":"one"}"""));
        int[] frames=[47,48,64,74,79,80];
        using (var play=film.Open(scene,checks:checks))
        {
            var (report,warnings)=Clearance.Survey(play,frames);
            Assert.Empty(warnings);
            Assert.Equal(48,report.I("pairs"));
            Assert.Equal([48,64,79],report.A("problems").Select(r=>r.Obj().I("frame")).ToArray());
            Assert.All(report.A("problems"),r=>
            {
                Assert.Equal("crossing",r.Obj().S("kind"));
                Assert.Equal("Marv",r.Obj().S("first"));
                Assert.Equal("Gus",r.Obj().S("second"));
            });
            var pairs=report.A("declared").Select(Data.Obj).Where(row=>row.S("second")=="Gus").ToArray();
            Assert.Equal(["Marv's left hand","Marv"],pairs.Select(p=>p.S("first")));
            Assert.All(pairs,p=>Assert.True(JsonNode.DeepEquals(p["on"],JsonNode.Parse("[[48,48],[64,64],[79,79]]"))));
            var contacts=Clearance.Contacts(play,64);
            Assert.Equal(10,contacts.Count);
            var rows=contacts.Where(r=>r.Obj().S("pair").StartsWith("Marv",StringComparison.Ordinal)).ToArray();
            Assert.Equal(2,rows.Length);
            Assert.Equal("Marv's left hand / Gus",rows[0].Obj().S("pair"));
            Assert.Equal(0,rows[0].Obj().N("mm"));
            Assert.Equal("Marv / Gus",rows[1].Obj().S("pair"));
            Assert.True(rows[1].Obj().N("mm")>3);
            Assert.All(rows,r=>Assert.Equal(3,r.Obj().N("give")));
        }
        scene.O("actors").O("G").A("stand")[0]=-1;
        using var fixedPlay=film.Open(scene,checks:checks);
        var (apart,_)=Clearance.Survey(fixedPlay,frames);
        Assert.Equal(48,apart.I("pairs"));
        Assert.Empty(apart.A("problems"));
    }

    [Fact]
    public void APhoneIsAlreadyInThePocketWhenTheMovePeaks()
    {
        string condition="if f<when(\"cue.away.peak\") then";
        Assert.Contains(condition,Read("guides/Directing-Checks.md"));
        using var film=new ClearanceFilm();
        var scene=BusinessFilm.Scene("""{"phone":{"at":[0.18,1.37,0.36]}}""");
        scene["actions"]=JsonNode.Parse("""
            [["away","phone","move",60,{"to":"M.pocket.L","over":7}]]
            """);
        string set="""
            return {props={phone=function(m,f) m:box(O,{.08,.15,.018},"ffffff") end}}
            """;
        string checks=$$"""
            local d=require("house.drawing")
            local checks={}
            function checks.crossings(f,people)
                {{condition}}
                    local wall=d.shape(function(m) m:box({2,0,0},{.1,1,1},"ffffff") end)
                    return { {"wall",wall,"phone",d.prop_shape("phone",f),0} }
                end
                return {}
            end
            return checks
            """;
        int[] frames=[52,53,59,60,61];
        using (var play=film.Open(scene,set,checks))
        {
            Assert.Equal([true,true,true,false,false],frames.Select(f=>play.Crew.Shown("phone",f)));
            var (report,_)=Clearance.Survey(play,frames);
            Assert.Empty(MeshChecks.Findings(report));
            var pair=Assert.Single(report.A("declared").Select(Data.Obj),p=>p.S("first")=="wall");
            Assert.True(JsonNode.DeepEquals(pair["on"],JsonNode.Parse("[[52,53],[59,59]]")));
        }
        using var late=film.Open(scene,set,checks.Replace("f<when","f<=when"));
        var (wrong,_)=Clearance.Survey(late,frames);
        var failure=Assert.Single(MeshChecks.Findings(wrong));
        Assert.Contains("frame 60",failure);
        Assert.Contains("declared mesh phone is empty",failure);
    }

    [Theory]
    [InlineData(.024,14,0)]
    [InlineData(.024,-21,0)]
    [InlineData(.034,14,70)]
    [InlineData(.034,-21,70)]
    [InlineData(.024,14,79)]
    public void TheThumbCanMissWhileTheOtherFingersHoldOn(double x,int roll,int miss)
    {
        string example=Snippets("Directing-Checks","Extra checks").Single(s=>s.Contains("function checks.test_thumb"));
        string checks="local checks={}\n"+example+"\nreturn checks";
        using var film=new ClearanceFilm();
        var scene=BusinessFilm.Scene("""{"phone":{"at":[0.18,1.37,0.36]}}""");
        scene["grips"]=JsonNode.Parse("""
            {"reading":{"shape":"slab","wrist":[0.034,-0.141,0.046],"fwd":[-0.39,0.92,0],"palm":[0,0,-1],"flip":[-1,1,1],"elbow":[0.35,-1,0.41],"sink":0.0045}}
            """);
        scene.O("grips").O("reading").A("wrist")[0]=x;
        scene["actions"]=JsonNode.Parse("""
            [["read","M","hand",70,{"side":"L","to":"phone","grip":"reading","lean":false,"rise":24}],
             ["turn","phone","move",79,{"to":[0.17,1.39,0.35],"turn":[2,7,0],"over":9}]]
            """);
        scene.A("actions")[1].Arr()[4].Obj().A("turn")[2]=roll;
        if (miss==79)
            scene.A("actions").Add(JsonNode.Parse("""
                ["shift","M","hand",79,{"side":"L","to":"phone","grip":"reading","wrist":[0.034,-0.141,0.046],"lean":false,"rise":1}]
                """));
        using var play=film.Open(scene,"""
            return {props={phone=function(m,f) m:box(O,{.084,.172,.013},"ffffff") end}}
            """,checks);
        var gaps=new List<double>();
        for (int frame=70;frame<=79;frame++)
        {
            bool near=miss==0 || frame<miss;
            var (at,r)=play.Crew.Prop("phone",frame);
            var (p,body)=play.Person("M",frame);
            var phone=new Mesh();
            play.Staging.DrawProps(phone,frame,new HashSet<string>{"phone"});
            var box=MeshChecks.Triangles(phone);
            var hand=MeshChecks.Triangles(MeshChecks.Hands(body,play.Actor("M"))[0].AsSpan());
            var (weights,faces)=Hands.HandData("L");
            bool Thumb(int i)=>weights[faces[i][0]]>=.5 && weights[faces[i][1]]>=.5 && weights[faces[i][2]]>=.5;
            Assert.Equal(12,box.Length);
            Assert.Equal(faces.Length,hand.Length);
            Assert.True(MeshChecks.Hits(hand.Where((_,i)=>!Thumb(i)).ToArray(),box)>0);
            Assert.Equal(near,MeshChecks.Hits(hand.Where((_,i)=>Thumb(i)).ToArray(),box)>0);
            var wrist=p.P["wrist.L"];
            Vec Tip(int number)=>r.T*(wrist+.84*(Hands.Rig.Tip(p.R,p.P,$"finger{number}-3.L")-wrist)-at);
            Vec t=Tip(1);
            Vec average=(t+Tip(2)+Tip(3))/3;
            Assert.True(average.Length<.012,$"Frame {frame} average {average}");
            var edge=new Vec(.042,Math.Clamp(t.Y,-.086,.086),Math.Clamp(t.Z,-.0065,.0065));
            gaps.Add((t-edge).Length*1000);
            Assert.Equal(near,gaps[^1]<=12);
        }
        Assert.True((play.Crew.Prop("phone",70).Turn.Col(0)-play.Crew.Prop("phone",79).Turn.Col(0)).Length>.2);
        if (miss==0)
            Assert.Equal(FormattableString.Invariant($"PASS thumb within {gaps.Max():F1} mm of edge"),play.Staging.Test("test_thumb"));
        else
            Assert.Contains(FormattableString.Invariant($"Thumb {gaps[miss-70]:F1} mm from edge at {miss}"),
                Assert.Throws<Failure>(()=>play.Staging.Test("test_thumb")).Message);
    }

    [Theory]
    [InlineData(30,-20,122.6,61)]
    [InlineData(30,20,73.0,70)]
    [InlineData(50,20,68.9,70)]
    [InlineData(70,90,23.4,51)]
    public void ThePrintedWristCheckSpotsTheWorstFrame(int turn,int roll,double degrees,int frame)
    {
        string snippet=Snippets("Directing-Checks","Extra checks").Single(sample=>sample.Contains("function checks.test_wrist"));
        string checks="local checks={}\n"+snippet+"\nreturn checks";
        using var film=new ClearanceFilm();
        var scene=BusinessFilm.Scene("""{"phone":{"at":[0.18,1.37,0.36]}}""");
        scene.O("props").O("phone")["turn"]=new JsonArray(turn,0,roll);
        scene["actions"]=JsonNode.Parse("""
            [["read","M","hand",70,{"side":"L","to":"phone","grip":"handset","lean":false,"rise":24}]]
            """);
        using var play=film.Open(scene,checks:checks);
        var bends=Enumerable.Range(48,32).Select(f=>
        {
            var p=play.Pose("M",f).P;
            var a=p["wrist.L"]-p["lowerarm01.L"];
            var b=p["finger3-1.L"]-p["wrist.L"];
            return (frame:f,angle:Model.Deg(Math.Atan2(a.Cross(b).Length,a.Dot(b))));
        });
        var worst=bends.MaxBy(row=>row.angle);
        Assert.Equal(frame,worst.frame);
        Assert.Equal(degrees,worst.angle,1);
        string message=FormattableString.Invariant($"Marv's left wrist bends {degrees:F1} degrees at frame {frame}");
        if (degrees<=70) Assert.Equal("PASS "+message,play.Staging.Test("test_wrist"));
        else Assert.Contains(message,Assert.Throws<Failure>(()=>play.Staging.Test("test_wrist")).Message);
    }

    [Fact]
    public void OnlyWrittenNamesGetSeparateResultsButTheStoryChecksAlsoRunNamesMadeInLoops()
    {
        string checks="""
            local checks={}
            local seen=false
            function checks.test_cut(play)
                error("cut reached")
            end
            for _,side in ipairs({"left","right"}) do
                checks["test_"..side]=function(play)
                    if side=="left" then
                        seen=true
                        return "PASS left"
                    end
                    assert(seen,"missed left")
                    error("both hands reached")
                end
            end
            return checks
            """;
        using var film=new ClearanceFilm();
        using var play=film.Open(BusinessFilm.Scene("{}"),checks:checks);
        string[] names=Verification.Own(film.Context).A("tests").Strings();
        Assert.Equal(["test_cut"],names);
        var grouped=Assert.Throws<Failure>(()=>Production.Story(play,names.ToHashSet()));
        Assert.Contains("checks.test_right",grouped.Message);
        Assert.Contains("both hands reached",grouped.Message);
        var trial=Assert.Throws<Failure>(()=>Production.Story(play));
        Assert.Contains("checks.test_cut",trial.Message);
        Assert.Contains("cut reached",trial.Message);
    }

    [Fact]
    public void ThePrintedHandChecksShareTheWorkAcrossSeparateCalls()
    {
        string snippet=Snippets("Directing-Checks","Extra checks").Single(sample=>sample.Contains("function checks.test_first_half"));
        string checks="local checks={}\n"+snippet+"""
            function checks.test_limit(play)
                return hands(play,0,1024)
            end
            function checks.test_again(play)
                hands(play,0,1024)
                play.pose("M",1024)
                return "unexpected extra pose"
            end
            return checks
            """;
        using var film=new ClearanceFilm();
        var scene=BusinessFilm.Scene("{}");
        scene["end"]=1799;
        scene.O("actors")["G"]=JsonNode.Parse("""{"stand":[-1,0,0]}""");
        scene.A("shots")[0].Obj().A("visible").Add("G");
        using var play=film.Open(scene,checks:checks);
        Assert.Equal("PASS both hands in 2048 poses",play.Staging.Test("test_limit"));
        Assert.Contains("Use fewer poses in one call",Assert.Throws<Failure>(()=>play.Staging.Test("test_again")).Message);
        Assert.Equal("PASS both hands in 1798 poses",play.Staging.Test("test_first_half"));
        Assert.Equal("PASS both hands in 1800 poses",play.Staging.Test("test_second_half"));
    }

    [Fact]
    public void TheSecondHalfFindsTheLastHandBelowTheFloor()
    {
        string snippet=Snippets("Directing-Checks","Extra checks").Single(sample=>sample.Contains("function checks.test_first_half"));
        string checks="local checks={}\n"+snippet+"\nreturn checks";
        string set="""
            local d=require("house.drawing")
            return {pose=function(key,f)
                if f==150 then return d.ride(f,true,nil,{0,-3,0}) end
                return d.crew(key,f)
            end}
            """;
        using var film=new ClearanceFilm();
        var scene=BusinessFilm.Scene("{}");
        scene["end"]=151;
        using var play=film.Open(scene,set,checks);
        Assert.Equal("PASS both hands in 75 poses",play.Staging.Test("test_first_half"));
        Assert.Contains("M below floor at 150",Assert.Throws<Failure>(()=>play.Staging.Test("test_second_half")).Message);
    }

    [Fact]
    public void SevenPrintedFilesMakeTheBusStopScene()
    {
        using var p=new ReviewProject();
        var ctx=p.Ctx;
        var sample=LateBus();
        Assert.Equal(["card.md","checks.lua","scene.lua","script.md","set.lua","sound.lua","voices.lua"],sample.Keys.Order());
        foreach (var (name,body) in sample) File.WriteAllText(Files.Inside(ctx.Film,name),body);
        using var lua=new FilmLua(ctx.Film,ctx.House);
        var scene=lua.Read("scene").Obj();
        var config=lua.Read("voices").Obj();
        var readings=Voicebank.Lines(ctx,scene,config,sample["script.md"],["Delia"]);
        Assert.Equal(["minutes","adopted","moved"],readings.Keys);
        Assert.Equal("It said four minutes.",readings["minutes"].Variants[0].S("delivery"));
        JsonArray events=[];
        int at=0;
        foreach (var (key,choice) in readings)
        {
            var row=choice.Row;
            int start=row.I("at",at+row.I("gap"));
            at=start+45;
            var pick=choice.Variants[row.I("pick")];
            events.Add(Data.Object(new {id=key,speaker=pick.S("speaker"),text=pick.S("text"),delivery=pick.S("delivery"),
                start,end=at,startSample=start*1600,endSample=at*1600,samples=45*1600}));
        }
        Assert.Equal("It said... four minutes.",events[0].Obj().S("delivery"));
        var plan=Directions.Resolve(scene,events,SceneSetup.ReadHouse(ctx.House));
        Assert.Equal(1565,plan.Frames);
        Assert.InRange(plan.Frames,1500,1800);
        var hooks=new FilmHooks(lua,plan);
        var art=Animation.Silence(plan);
        var anim=Directions.Animate(plan,art,hooks);
        var cameras=Directions.CameraFrames(plan,hooks);
        var show=new Performance(plan,anim,art,cameras,config);
        using var play=new Play(ctx,show);
        Assert.Equal(["wait","reply","home"],play.Shots.Select(s=>s.S("id")));
        Assert.Equal([0,61,1402],play.Shots.Select(s=>s.I("start")));
        Assert.Equal(["D","G","M"],play.Cast.Keys.Order());
        Assert.Equal(plan.Frames,anim.Actors["M"].Length);
        var plain=Directions.Animate(plan,art);
        int sway=anim.Slots["bz"];
        Assert.Equal(1.2,anim.Actors["G"][24][sway]-plain.Actors["G"][24][sway],9);
        Assert.Equal(plan.Frames,cameras.Length);
        Assert.NotEmpty(play.Build("stop"));
        foreach (int frame in new[] {0,24,61,1402,1564}) Assert.NotEmpty(play.Prepare(frame).Layers);
        float[] ReadTone(JsonObject line)=>MixFixture.Tone(line.I("samples"));
        var captions=Subtitles.Compose(events,plan.Board.A("shots"),plan.Frames,new(),ReadTone);
        Assert.Equal(["It said 4 minutes.","We live here now.","Stop's moved, gentlemen."],
            captions.Select(row=>row.Obj().S("text").Replace('\n',' ')));
        var mixed=Mixer.Render(plan,lua,ReadTone,_=>throw new InvalidOperationException("Unexpected recording"));
        var stems=mixed.Session.Stems;
        Assert.True(Dsp.Std(stems["atmosphere"])>.00001);
        var dialogue=stems["dialogue"];
        var pans=new Dictionary<string,double> { ["M"]=-.075, ["G"]=.075, ["D"]=0 };
        foreach (var e in events.Select(Data.Obj))
        {
            double left=0,right=0;
            for (int i=e.I("startSample");i<e.I("endSample");i++)
            {
                left+=Math.Abs(dialogue[2*i]);
                right+=Math.Abs(dialogue[2*i+1]);
            }
            Assert.True(left>0 && right>0);
            Assert.Equal(pans[e.S("speaker")],(right-left)/(right+left),7);
        }
        var creak=stems["foley"];
        int hit=2*(1410-9)*1600;
        Assert.Equal(-1,creak.AsSpan(0,hit).IndexOfAnyExcept(0f));
        Assert.InRange(creak.AsSpan(hit).IndexOfAnyExcept(0f),0,2);
        Assert.True(Dsp.Std(creak.AsSpan(hit,24000))>.0001);
        Assert.Equal(-1,creak.AsSpan(hit+24000).IndexOfAnyExcept(0f));
        var (title,facts,wrong)=Card.Read(ctx,sample["card.md"],26);
        Assert.Equal("Late Bus",title);
        Assert.Empty(wrong);
        Assert.Empty(Worth.Missing(ctx,26,facts[Worth.Label]));
        string final=Card.Final(ctx,sample["card.md"],26,Card.Generated.ToDictionary(k=>k,k=>"a fact"));
        Assert.Contains(Card.Heading(ctx,26,"Late Bus"),final);
        string wait=Snippets("Directing-Checks","Extra checks").Single(block=>block.Contains("function checks.test_wait"));
        Files.Write(Files.Inside(ctx.Film,"checks.lua"),sample["checks.lua"].Replace("return checks",wait+"\nreturn checks",StringComparison.Ordinal));
        using (var paused=new Play(ctx,show))
        {
            Assert.Equal("PASS Gus answers after 1345 frames, with both men in the shot",paused.Staging.Test("test_wait"));
            var earlier=show.Plan.Events[0].Obj();
            var answer=show.Plan.Events[1].Obj();
            int atFirst=answer.I("start");
            answer["start"]=earlier.I("end")+29;
            Assert.Contains("Leave at least a second",Assert.Throws<Failure>(()=>paused.Staging.Test("test_wait")).Message);
            answer["start"]=earlier.I("end")+30;
            Assert.Contains("Come back to both men",Assert.Throws<Failure>(()=>paused.Staging.Test("test_wait")).Message);
            answer["start"]=atFirst;
            var visible=show.Plan.Board.A("shots")[2].Obj().A("visible");
            visible.RemoveAt(0);
            using var solo=new Play(ctx,show);
            Assert.Contains("Come back to both men",Assert.Throws<Failure>(()=>solo.Staging.Test("test_wait")).Message);
            visible.Insert(0,JsonValue.Create("M"));
        }
        Directory.CreateDirectory(p.Local("audio"));
        Wave.WriteFloat(p.Local("audio/foley.wav"),creak);
        Files.Write(Files.Inside(ctx.Film,"checks.lua"),Snippets("Scenes","Rules of your own")[0]);
        using var checkedPlay=new Play(ctx,show);
        var probes=new ProbeCases(p.Local("failures.json"));
        var rules=new VideoRules(checkedPlay);
        Assert.Equal(3,rules.Register(probes,changed=>Directions.Resolve(scene,changed,plan.Setup.House).Board));
        Assert.Equal(4,probes.Ran.Count);
        Assert.Equal([20,1410],rules.Frames());
        byte[] pixels=new byte[12*12*3];
        pixels[(10*12+10)*3]=91;
        rules.Picture(20,12,12,pixels);
        pixels[(10*12+10)*3+2]=180;
        Assert.Contains("warm colour",Assert.Throws<InvalidDataException>(()=>rules.Picture(20,12,12,pixels)).Message);
    }
}
