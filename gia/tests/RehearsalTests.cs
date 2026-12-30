using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class RehearsalTests
{
    [Fact]
    public void AlternativesAlwaysBeginAtTheOriginalCueOrProp()
    {
        var source = JsonNode.Parse("""
            {"actions":[["hold","M","hand",0,{"grip":"rim"}]],"props":{"cup":{"turn":0},"box":"lua"}}
            """).Obj();
        var before = source.DeepClone();
        var first = Rehearsal.Variant(source,"hold={\"grip\":\"wrap\"}");
        var second = Rehearsal.Variant(source,"hold={\"rise\":12}");
        Assert.Equal("wrap",first.A("actions")[0].Obj().S("grip"));
        Assert.Equal("rim",second.A("actions")[0].Obj().S("grip"));
        Assert.Equal(25,Rehearsal.Variant(source,"props.cup={\"turn\":25}").O("props").O("cup").I("turn"));
        Assert.Equal([0,1,0],Rehearsal.Variant(source,"props.box={\"at\":[0,1,0]}").O("props").O("box").A("at").Select(Data.Int));
        first.O("props").O("cup")["turn"] = 18;
        foreach (string bad in new[] { "hold={","hold=[]","hold={}","hold={\"id\":\"other\"}","unknown={\"rise\":2}","props.none={\"at\":2}" })
            Assert.Equal(2,Assert.Throws<Failure>(() => Rehearsal.Variant(source,bad)).Code);
        Assert.True(JsonNode.DeepEquals(before,source));
    }

    [Fact]
    public void LensSettingsNeedAPositionAndAim()
    {
        var camera = Rehearsal.Lens("1, 2,3, 4,5,6, 42");
        Assert.Equal(new Vec(1,2,3),camera.Eye);
        Assert.Equal(new Vec(4,5,6),camera.Aim);
        Assert.Equal(42,camera.Fov);
        foreach (string bad in new[] { "1,2,3,4,5,6","0,0,0,1,1,1,NaN","0,0,0,0,1,0,35","1,2,3,4,5,6,199" })
            Assert.Equal(2,Assert.Throws<Failure>(() => Rehearsal.Lens(bad)).Code);
    }

    internal static (Dictionary<int,byte[]> Strip, JsonObject Row) Sample(string key)
    {
        var shots = new[] { Data.Object(new { id="intro",start=0,end=2 }),Data.Object(new { id="move",start=2,end=30 }) };
        byte[] Render(int frame)
        {
            var rgb = new byte[180*320*3];
            if (frame == 14) Array.Fill(rgb,(byte)255);
            else if (frame == 4)
                for (int j = 0; j < 320; j++) Array.Fill(rgb,(byte)255,j*180*3,90*3);
            return rgb;
        }
        bool[] Hidden(int f)
        {
            bool[] mask = new bool[180*320];
            if (f == 4)
                for (int j = 0; j < 320; j++) Array.Fill(mask,true,j*180,90);
            return mask;
        }
        var (a,b) = Rehearsal.MotionRange(key,30,shots);
        return Rehearsal.MotionSample(a,b,Enumerable.Range(a,b-a).Select(f => (f,Render(f))),180,320,Hidden);
    }

    [Fact]
    public void MotionStripKeepsTheWorstPairAndHidesCaptionsOnBothFrames()
    {
        var (strip,row) = Sample("move");
        Assert.Equal([13,14],row.A("pair").Select(Data.Int));
        Assert.True(row.B("inspect"));
        Assert.Contains(13,strip.Keys);
        Assert.Contains(14,strip.Keys);
        Assert.True(strip.Count <= 8);
        Assert.Equal(0,Sample("2:10").Row.N("change"));
        Assert.Throws<Failure>(() => Sample("0:8"));
        Assert.Throws<Failure>(() => Sample("2:3"));
        Assert.Throws<Failure>(() => Sample("2:5:2"));
    }

    [Fact]
    public void TryTheAuditionWithoutIssuingAnApprovalOrReusingMutatedCues()
    {
        using var film = new AuditionFilm();
        Assert.Equal(2,Assert.Throws<Failure>(() => Rehearsal.Draft(film.Context)).Code);
        film.Voices.O("lines").O("greeting").Remove("pick");
        film.Write();
        film.Audition();
        var (draft,assumed) = Rehearsal.Draft(film.Context);
        Assert.Equal(["greeting"],assumed);
        Assert.Equal(28,draft.Plan.Events.Single().Obj().I("end"));
        Assert.False(File.Exists(Path.Combine(film.Context.Out,"approved.json")));
        Assert.False(File.Exists(Path.Combine(film.Context.Out,"direction.json")));
        Assert.Equal(2,film.Calls);
        var file = Voicebank.Recording(film.Context,draft.Plan.Events.Single().Obj());
        File.AppendAllText(file,"changed");
        Assert.Throws<Failure>(() => Rehearsal.Draft(film.Context));
    }

    [Fact]
    public void AStaleSceneGetsOneInMemoryPerformanceWithTheCurrentEdit()
    {
        using var film = new AuditionFilm();
        film.Audition();
        film.Lock();
        string path = Path.Combine(film.Context.Film,"scene.lua");
        File.WriteAllText(path,File.ReadAllText(path).Replace("actions=array{}","actions={{\"greet\",\"M\",\"nod\",20}}"));
        var (live,current) = Rehearsal.Scene(film.Context);
        Assert.False(current);
        Assert.False(File.Exists(Path.Combine(film.Context.Out,"direction.json")));
        int pitch = live.Animation.Slots["pitch"];
        Assert.Equal(6,live.Animation.Row("M",20)[pitch]);
        var other = Rehearsal.Alternative(film.Context,live,Rehearsal.Variant(live.Plan.Setup.Scene,"greet={\"at\":30}"));
        Assert.Same(live.Articulation,other.Articulation);
        Assert.Equal(6,other.Animation.Row("M",30)[pitch]);
        Assert.NotEqual(live.Animation.Row("M",20)[pitch],other.Animation.Row("M",20)[pitch]);
        Directed.Compile(film.Context);
        Assert.True(Rehearsal.Scene(film.Context).Current);
        File.AppendAllText(path,"\n");
        Assert.False(Rehearsal.Scene(film.Context).Current);
        Assert.Equal(2,film.Calls);
    }

    [Fact]
    public void FlagsAndSelectorsBelongToTheirViewsOnly()
    {
        using var film = new AuditionFilm();
        Files.Write(Path.Combine(film.Context.Film,"card.md"),"# Part 33\n");
        Result View(params string[] args) => DirectViews.Run(new Context(Program.Home,["--project",film.Folder,"direct","33",..args]));
        foreach (string[] words in new string[][]
        {
            ["rehearse"],["where"],["where","1","--wide"],["levels","3","--on","M"],["levels","../x"],
            ["rehearse","../bad"],["eyes","--dry-run"],["eyes","0:3"],["where","0","--crop","0,0,1,2"]
        })
            Assert.Equal(2,Assert.Throws<Failure>(() => View(words)).Code);
        Assert.Equal(0,View("eyes","a,b","--dry-run").Code);
        Assert.Contains("0,9,21",View("rehearse","0,9,21","--dry-run").Summary.Single());
        Assert.Contains("--try=hold={\"rise\":3}",View("rehearse","12","--draft","--try","hold={\"rise\":3}","--dry-run").Summary.Single());
        Files.Write(Path.Combine(film.Context.Out,"checks","release","state.json"),"{}");
        Assert.Equal(3,Assert.Throws<Failure>(() => View("rehearse","1","--dry-run")).Code);
    }
}
