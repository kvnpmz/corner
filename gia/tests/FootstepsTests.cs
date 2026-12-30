using Xunit.Abstractions;

namespace Gia.Tests;

public sealed class FootstepsTests(ITestOutputHelper log)
{
    [Fact]
    public void CountEachArrivalOnceAndInterpolateTheTimeOfTheChangeOfSign()
    {
        var walks = new Dictionary<string, double[]>
        {
            ["M"] = [.25, -.75, 0, -0.0, .4, 0],
            ["X"] = [0, 0, -.5, .5, .4, .2]
        };
        Assert.Equal([(10.25, "M", "L"), (12.0, "M", "R"), (12.5, "X", "R"), (15.0, "M", "L")],
            Footsteps.Contacts(walks, start: 10));
        walks["X"][2] = double.NaN;
        Assert.Contains("X", Assert.Throws<Failure>(() => Footsteps.Contacts(walks)).Message);
    }

    [Fact]
    public void PlaceAShoeAtTheSolvedLandingFromTheSoundDesign()
    {
        using var fixture=new MixFixture();
        var plan=MixFixture.Plan(30,0,0);
        double[][] walk=Animation.Rows(plan.Frames,1);
        walk[7][0]=.25;
        walk[8][0]=-.75;
        var animation=new Animation(["walk"],new() { ["M"]=walk },[]);
        Files.Write(fixture.FileName("sound.lua"),"""
            return {design=function(s)
                local steps = s.contacts({"M"})
                assert(#s.contacts()==2 and #steps==2)
                assert(steps[1].actor=="M" and steps[1].side=="L" and steps[1].frame==7.25)
                assert(steps[2].side=="R" and steps[2].frame==9)
                local shoe = s.shoe(rng(123),steps[1].actor)
                s.add("foley",shoe,{offset=math.floor(steps[1].frame*s.spf+.5),db=-28})
            end}
            """);
        using var lua=new FilmLua(fixture.Folder,Path.Combine(MixFixture.Root,"house"));
        var mixed=Mixer.Render(plan,lua,_=>[],_=>[],animation);
        var shoes=mixed.Session.Stems["foley"];
        Assert.Equal(2*(7*1600+400+1),shoes.AsSpan().IndexOfAnyExcept(0f));
        Assert.Contains("performed walk",Assert.Throws<InvalidDataException>(()=>Mixer.Render(plan,lua,_=>[],_=>[])).Message);
        var wrong=new Animation(["walk"],new() { ["G"]=walk },[]);
        Assert.Contains("choose an actor",Assert.Throws<InvalidDataException>(()=>Mixer.Render(plan,lua,_=>[],_=>[],wrong)).Message);
    }

    [Fact]
    public void SeedAndBodyFrequencyChooseTheFootfall()
    {
        double[] sole = Footsteps.Shoe(new Rng(123), "M");
        Assert.Equal(sole, Footsteps.Shoe(new Rng(123), "X", 190));
        Assert.Equal(9405, sole.Length);
        Assert.Equal(0, sole[0]);
        Assert.Equal(0, sole[^1]);
        Assert.Equal(.4395718346285199, sole[1253], 9);
        Assert.Equal(.911138579765977, sole.Max(Math.Abs), 9);
        Assert.Contains("X", Assert.Throws<Failure>(() => Footsteps.Shoe(new Rng(123), "X")).Message);
        if (Environment.GetEnvironmentVariable("GIA_EXTENDED_VECTORS") == "1") CheckSeries();
    }

    void CheckSeries()
    {
        string root = Environment.GetEnvironmentVariable("GIA_ROOT") ?? throw new InvalidOperationException("Run tests through gia.");
        using var reader = new BinaryReader(File.OpenRead(Path.Combine(root, ".golden", "Ground", "soles.bin")));
        int samples = 0;
        double worst = 0;
        foreach (int seed in new[] { 123, 0, 45777776, 891, 56, 1478, 321 })
        {
            var rng = new Rng(seed);
            foreach (var actor in new[] { "M", "G", "F", "C", "X" })
            {
                var step = Footsteps.Shoe(rng, actor, actor == "X" ? 183.12 : null);
                Assert.Equal(reader.ReadInt32(), step.Length);
                samples += step.Length;
                foreach (double sample in step) worst = Math.Max(worst, Math.Abs(reader.ReadDouble() - sample));
            }
            Assert.Equal(reader.ReadDouble(), rng.Random());
        }
        Assert.Equal(reader.BaseStream.Length, reader.BaseStream.Position);
        log.WriteLine($"35 soles, {samples} samples, maximum absolute difference {worst:R}");
        Assert.InRange(worst, 0, 5e-12);
    }
}
