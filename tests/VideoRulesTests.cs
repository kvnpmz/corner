using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class VideoRulesTests : IDisposable
{
    readonly AuditionFilm film = new();
    string Input(string name) => Files.Inside(film.Context.Film,name);
    string Saved => Files.Inside(VideoCheck.Folder(film.Context),"failures.json");
    const string Source = """
        local rules = {}
        function rules.frames(play) return {1, 4, play.N - 1} end
        function rules.allow_solid(play, f) return f == 4 end
        function rules.properties(play)
            return {{"tone", {choices={"warm","cold"}}, function(t) return t=="warm" or t=="cold" end}}
        end
        function rules.constraints(play,c)
            c.contact("grip",{0,4},function(f) return {0,0,0},{0,0,0} end,{tolerance=0})
            c.foley("bell",3,function() return 4800 end,{tolerance_samples=0})
            c.ownership("cup",{{0,7,"M"},{7,12,"G"}},function(f) return f < 7 and "M" or "G" end)
            c.clearance("cup",{0,12},function(f) return .2 end,{minimum=.1})
            c.dialogue("edit",nil,{duration_frames={-2,2},
                check=function(b,e) assert(b.frames==play.N and e[1].id=="greeting") end})
            c.eyeline("door",{0,4},function(f) return {0,0,0},{1,0,0},{2,0,0} end,{degrees=5})
            c.continuity("coat",function(f) return "blue" end)
        end
        function rules.check_frame(play,f,image)
            local colour=image.pixel(1,0)
            return image.width==2 and image.height==1 and colour[1]==7 and colour[3]==9
        end
        return rules
        """;

    public VideoRulesTests()
    {
        string path = Input("scene.lua");
        File.WriteAllText(path,File.ReadAllText(path).Replace("visible={\"M\"}}}","visible={\"M\"}},{id=\"later\",at=60,camera=\"camera\",visible={\"M\"}}}"));
        Files.Write(Input("checks.lua"),Source);
        film.Audition();
        film.Lock();
    }

    Play Open() => new(film.Context,Directed.Compile(film.Context,false));

    static int Register(Play play,VideoRules rules,ProbeCases probes)
    {
        var plan=play.Show.Plan;
        return rules.Register(probes,shifted=>Directions.Resolve(plan.Setup.Scene,shifted,plan.Setup.House,plan.Columns).Board);
    }

    [Fact]
    public void LuaRegistersAllSevenObservationsAndSeesTheMeasuredPixel()
    {
        using var play=Open();
        var probes=new ProbeCases(Saved);
        var rules=new VideoRules(play);
        Assert.Equal(7,Register(play,rules,probes));
        Assert.Equal(8,probes.Ran.Count);
        Assert.True(probes.Count>=30);
        Assert.Equal(new[]{1,4,1499},rules.Frames());
        Assert.True(rules.AllowSolid(4));
        Assert.False(rules.AllowSolid(3));
        rules.Picture(1,2,1,[0,1,2,7,8,9]);
        Assert.Throws<Failure>(()=>rules.Picture(1,2,1,[0,1,2,8,8,9]));
    }

    [Fact]
    public void ATrialChecksTheStoryAndTheSceneCheckerMeasuresTheDeclaredContact()
    {
        const string rules = """
            local checks={}
            function checks.test_timing(play)
                assert(play.N==1500,"unexpected duration")
            end
            function checks.constraints(play,c)
                c.contact("wipe",{0,4},function(f)
                    return {0,0,0},{0,0,f==3 and .0119 or .002}
                end,{tolerance=.0035,every=true})
            end
            return checks
            """;
        string[] Trial(Play play) =>
            DirectViews.Trial(play,new SubtitleTrack([],play.Show.Plan.Board.A("shots")),"0:4").A("failed").Strings();
        Files.Write(Input("checks.lua"),rules);
        using (var play=Open())
        {
            Assert.Empty(Trial(play));
            var missed=Assert.Throws<FailedCase>(()=>Register(play,new VideoRules(play),new ProbeCases(Saved)));
            Assert.Equal("contact.wipe",missed.Property);
            Assert.Equal(3,missed.Value.Int());
            Assert.Contains("distance=0.0119",missed.Message);
        }
        Files.Write(Input("checks.lua"),rules.Replace(".0119",".003").Replace("==1500","==1501"));
        using var repaired=Open();
        Assert.Contains("unexpected duration",Assert.Single(Trial(repaired)));
        Assert.Equal(1,Register(repaired,new VideoRules(repaired),new ProbeCases(Saved)));
    }

    [Fact]
    public void AFollowingReplayRunsOnlyTheFormerOffenderAndNeverCertifiesAPass()
    {
        Files.Write(Input("checks.lua"),Source.Replace("return 4800","return 4900"));
        using (var play=Open())
        {
            var failed=Assert.Throws<FailedCase>(()=>Register(play,new VideoRules(play),new ProbeCases(Saved)));
            Assert.Equal("foley.bell",failed.Property);
            Assert.Equal(3,failed.Value.Int());
            Assert.Contains("delta=100",failed.Message);
            var replay = new ProbeCases(Saved,replay:true);
            Assert.Throws<FailedCase>(()=>Register(play,new VideoRules(play),replay));
            Assert.Equal(1,replay.Count);
        }
        Files.Write(Input("checks.lua"),Source);
        using var repaired=Open();
        var selected=new ProbeCases(Saved,replay:true);
        Assert.Equal(7,Register(repaired,new VideoRules(repaired),selected));
        selected.Complete();
        Assert.Equal(1,selected.Count);
        Assert.False(File.Exists(Files.Inside(VideoCheck.Folder(film.Context),"pass.json")));
    }

    [Fact]
    public void RulesCannotReturnFalseInsteadOfRegisteringOrOverrideAProperty()
    {
        Files.Write(Input("checks.lua"),Source.Replace("c.contact(","if play.N>0 then return false end\n    c.contact("));
        using (var play=Open())
            Assert.Contains("without returning",Assert.ThrowsAny<Exception>(()=>Register(play,new VideoRules(play),new ProbeCases(Saved))).Message);
        Files.Write(Input("checks.lua"),Source.Replace("\"tone\"","\"contact.grip\""));
        using var duplicate=Open();
        Assert.Contains("Duplicate",Assert.Throws<Failure>(()=>Register(duplicate,new VideoRules(duplicate),new ProbeCases(Saved))).Message);
    }

    public void Dispose() => film.Dispose();
}
