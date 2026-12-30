namespace Gia.Tests;

public sealed class LuaChecksTests
{
    [Fact]
    public void FlatFloorsStairsAndRoofEdgesAreAppliedToAllSoles()
    {
        using var film = new ClearanceFilm();
        using var play = film.Open(BusinessFilm.Cup(),checks:"""
            local function floor(k,f,shoes)
                if k == "C" then return shoes.car end
                assert(shoes.count == 4)
                if f == 1 then return {kind="steps",tread=.25,rise=.2} end
                if f == 2 then return {kind="split",z=.106,before=0,after=-36} end
                if f == 3 then return {kind="steps",tread=0,rise=.2} end
                if f == 4 then return {kind="slope"} end
                return 0
            end
            return {floor=floor}
            """);
        Vec[] points = [(0,0,-.251),(0,0,-.25),(0,0,.106),(0,0,.107)];
        double[] Floor(int f) => play.Staging.Floor("M",f,points);
        Assert.Equal([Cabin.Floor],play.Staging.Floor("C",20,[]));
        Assert.Equal([0],Floor(0));
        Assert.Equal([.4,.2,0,0],Floor(1));
        Assert.Equal([0,0,0,-36],Floor(2));
        Assert.Throws<Failure>(() => Floor(3));
        Assert.Throws<Failure>(() => Floor(4));
    }

    [Fact]
    public void NamedTestsReadTheCutAndGetFreshArgumentsAndHandles()
    {
        using var film = new ClearanceFilm();
        using var play = film.Open(BusinessFilm.Cup(),checks:"""
            local prior, order
            local function check(play)
                assert(play.N == 150 and play.shot(1).id == play.shots[1].id)
                local eye,aim,angle = play.lens(9)
                assert(eye.z == 3 and angle == 40 and aim.y == 1)
                prior = play.pose("M",5)
                assert(prior.P["wrist.R"])
                play.shots[1].id = "hidden"
                order = "start"
            end
            local function test_second(play)
                assert(order == "first")
                return false
            end
            local function test_first(play)
                assert(play.shots[1].id == "all" and not pcall(function() return prior.P.head end))
                order = "first"
            end
            return {check=check,test_second=test_second,test_first=test_first}
            """);
        var error = Assert.Throws<Failure>(play.Staging.Story);
        Assert.Contains("test_second: returned false",error.Message);
        Assert.Equal("all",play.Cut[0].S("id"));
    }

    [Fact]
    public void CompareHandsPropsAndSnapshotsAndRejectAHandleFromAnotherFrame()
    {
        using var film = new ClearanceFilm();
        using var play = film.Open(BusinessFilm.Cup(),"""
            local function extra(k,m,p)
                m:snapshot("wearer")
                m:ball(p.H,.07,"ffffff")
            end
            return {details=extra,props={cup=function(m,f) m:box({0,.05,0},{.1,.1,.1},"cc3333") end}}
            ""","""
            local d = require("house.drawing")
            local prior
            local function test_hooks(play)
                assert(not pcall(function() d.shape(function(m) end) end))
            end
            local function crossings(f,people,order)
                if f == 0 then return array{} end
                local actor = people.M
                assert(order[1] == "M" and actor.pose.P["wrist.R"])
                local box = d.prop_shape("cup",f)
                if f == 2 then return {{"prior",prior,"cup",box}} end
                if f == 4 then return {{"cup",box,"absent",d.prop_shape("absent",f)}} end
                local ray = d.shape(function(m) m:tube({{0,0,0},{1,0,0}},.003,"eeeeee","grain",6) end)
                prior = ray
                local hands = d.hand_shapes("M")
                return array{{"M.R",hands.R,"cup",box,.005},{"ray",ray,"wearer",actor.shapes.wearer},
                    {"M.L",hands.L,"person",actor.mesh}}
            end
            return {crossings=crossings,test_hooks=test_hooks}
            """);
        play.Staging.Story();
        var person = play.Person("M",1);
        var hands = MeshChecks.Hands(person.Mesh,play.Actor("M"));
        ContactPair[] Pairs(int f) => play.Staging.Crossings(f,new Dictionary<string,(Pose,Mesh)> { ["M"]=person });
        Assert.Empty(Pairs(0));
        var result = Pairs(1);
        Assert.Equal(["M.R","ray","M.L"],result.Select(row => row.First));
        Assert.Same(hands[1],result[0].Left.Single());
        Assert.Same(hands[0],result[2].Left.Single());
        Assert.Equal(.005,result[0].Allow);
        Assert.NotEmpty(result[0].Right);
        Assert.NotEmpty(result[1].Left);
        Assert.True(result[1].Right.Length < result[2].Right.Length);
        Assert.Equal(MeshChecks.Blocks(person.Mesh),result[2].Right);
        Assert.Contains("another crossing",Assert.Throws<Failure>(() => Pairs(2)).Message);
        Assert.Equal(3,Pairs(3).Length);
        Assert.Empty(Pairs(4).Single().Right);
    }

    [Fact]
    public void OnlyTestsScheduledSeparatelyMayDeferToTheirOwnStep()
    {
        using var film = new ClearanceFilm();
        using var play = film.Open(BusinessFilm.Cup(),checks:"""
            local n = 0
            local checks = {check=function() n=n+1 end, test_named=function() error("separate check") end}
            checks["test_" .. "extra"] = function() n=n+1 end
            function checks.count() return tostring(n) end
            return checks
            """);
        var names=Verification.Own(play.Context).A("tests").Strings().ToHashSet();
        Assert.Equal("test_named",Assert.Single(names));
        play.Staging.Story(names);
        Assert.Equal("2",play.Staging.Test("count"));
        Assert.Contains("separate check",Assert.Throws<Failure>(play.Staging.Story).Message);
        Assert.Contains("separate check",Assert.Throws<Failure>(()=>play.Staging.Test("test_named")).Message);
    }

    [ArchiveFact]
    public void Part56KeepsTheHandleTheThumbTheBoreAndBothKnocks()
    {
        var ctx = new Context(Program.Home,["direct","56","trial"]) { Episode=56 };
        var show = Directed.Compile(ctx,false);
        using var play = new Play(ctx,show);
        Assert.Equal([0],play.Staging.Floor("G",1723,[]));
        Assert.Equal([Cabin.Floor],play.Staging.Floor("G",1724,[]));
        play.Staging.Story();
        show.Plan.Events[^1].Obj()["speaker"] = "G";
        Assert.Contains("home must end",Assert.Throws<Failure>(play.Staging.Story).Message);
    }
}
