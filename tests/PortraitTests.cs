using System.Security.Cryptography;

namespace Gia.Tests;

public sealed class PortraitTests : IDisposable
{
    readonly string folder = Directory.CreateDirectory(Path.Combine(Program.Home,".build","tmp",Path.GetRandomFileName())).FullName;

    public void Dispose() => Directory.Delete(folder,true);

    static string Digest(ReadOnlySpan<byte> data) => Convert.ToHexStringLower(SHA256.HashData(data));

    [Fact]
    public void AnOutlinedRoundedFieldUsesTheInsideArcAtTheRequestedWidth()
    {
        var page = new Page(1024,148,"f0cccc");
        page.RoundedRectangle([18,8,982,126],29,"ffffff","490f37",7);
        Assert.Equal("824c41d004bf3549a73de9bac5d61eb24de7c05e31ab3e47e52a680c8e9bb8da",Digest(page.Bytes));
    }

    [Fact]
    public void AClippedOvalKeepsTheOriginalCornersAndThePhotoOrientation()
    {
        var page = new Page(128,128,"ab3412");
        var photo = new RawMap(91,58,Enumerable.Range(0,91*58*3).Select(i => (byte)(i*13+12)).ToArray());
        page.Paste(photo,10,31,true);
        Assert.Equal("8e45a3b3f9c669234f84c6da41473783ca3685c69c87b37fdc4c13188a055cbc",Digest(page.Bytes));
        Assert.Throws<Failure>(() => page.Paste(photo,38,14));
        Assert.Throws<Failure>(() => page.Paste(new(3,2,[0,1]),0,0));
        page.Paste(photo,0,0);
        Assert.True(page.Bytes[..(91*3)].SequenceEqual(photo.Data.AsSpan(0,91*3)));
    }

    [Fact]
    public void CastChoicesBelongOnlyToTheNamedActor()
    {
        var config = Data.Object(new
        {
            C = new { adapter="women", seed=5301, locks_tint=new[] {3.18,2.4,1.73}, dress=true, band="a9142a" },
            M = new { adapter="marv", tie=false, ring=true, crown=false, cuffs="dddcdc", hand="fdb576",
                cloth="shirtWeave", print=new[] {.302,1.325} }
        });
        var cast = Ensemble.Register(["M","C","F"],31,config);
        Assert.Equal("shirtWeave",cast["M"].Bind["cloth"]);
        var m = cast["M"].Design;
        Assert.Null(m.Tie);
        Assert.True(m.Ring);
        Assert.False(m.Crown);
        Assert.Equal("dddcdc",m.Cuffs);
        Assert.Equal("fdb576",m.Hand);
        Assert.Equal(new[]{.302,1.325},m.Print);
        Assert.Equal(5301,cast["C"].Design.Seed);
        Assert.Equal(new Vec(3.18,2.4,1.73),cast["C"].Design.LocksTint);
        Assert.True(cast["C"].Design.CustomDress);
        Assert.Equal("a9142a",cast["C"].Design.Band);
        Assert.Null(cast["F"].Design.Seed);
        Assert.False(cast["F"].Design.CustomDress);
        Assert.Null(cast["F"].Design.LocksTint);
        Assert.Throws<Failure>(() => Figure.Create("C",fit:Data.Object(new { band="wrong" })));
        Assert.Throws<Failure>(() => Figure.Create("M",fit:Data.Object(new { print=new[] {-2,1} })));
    }

    [Fact]
    public void TheSeededWeaveRetainsItsBlueChannelAtTheHalfStep()
    {
        var weave = Suit.Weave(Formal.Duty,new Painter(4705));
        Assert.Equal("c847669c4444df9ed7ca7387ec1036c88d10c4a49448f537c6eec93f7d41c8a2",Digest(Art.Pixels(weave)));
    }

    [Fact]
    public void APhotoUsesTheLiveCostumeAndLastsForOneSetOfPages()
    {
        Files.Write(Path.Combine(folder,"set.lua"),"""
            local d = require("house.drawing")
            local saved
            local function dress(key,m,p)
                m:at(p.S,p.C,function() m:band(key) end)
                m:hoops({{p.S,p.C,.106,.062},{p.S+p.C*{0,-.22,0},p.C,.2,.145}},"802473","coat",12,.71,8)
                m:earpiece(p)
            end
            local function maps()
                local sheet = d.page(5,5,"000000")
                if not saved then
                    local p = d.perform({y=.95,seat=0,yaw=-12,smile=.3},0)
                    saved = d.portrait("C",p,p.H+{0,0,1},p.H,37,{1,.76,.52},3)
                end
                sheet:paste(saved,1,1)
                return {print=sheet:image()}
            end
            return {maps=maps,dress=dress,sets={room=function(m) end}}
            """);
        var setup = new SceneSetup(Data.Object(new { actors = new { C = new { } } }),new());
        var board = Data.Object(new { frames=1, shots=new[]{new { start=0, end=1, set="room", visible=new[]{"C"} }} });
        var plan = new ScenePlan(setup,[],board,new(),new(),Perform.Columns);
        var art = new Animation(Perform.Columns,new() { ["C"]=[Perform.Row(("y",.95))] },new() { ["C"]=[0] });
        using var lua = new FilmLua(folder,Path.Combine(Program.Home,"house"));
        var actor = Figure.Create("C",fit:Data.Object(new { dress=true }));
        var show = new Performance(plan,art,[],[],new());
        var stage = new LuaSet(lua,show,Performance.Playback(plan,art,new FilmHooks(lua,plan))) { Resolve=_=>actor };
        stage.Fit(actor);
        Assert.Contains("Take portraits",Assert.Throws<InvalidDataException>(() => stage.Maps()).Message);
        var maps = stage.Maps((who,p,m,camera,clear,size) =>
        {
            Assert.Same(actor,who);
            Assert.Equal(37,camera.Fov);
            Assert.Equal(p.H,camera.Aim);
            Assert.Equal(3,size);
            Assert.Equal(new Vec(1,.76,.52),clear);
            var packed = m.Pack();
            Assert.Equal(72*Packed.Stride,packed["coat"].Length);
            Assert.Contains("cloth",packed.Keys);
            Assert.Contains("flesh",packed.Keys);
            Assert.Contains("metal",packed.Keys);
            Assert.Contains("Chead",packed.Keys);
            return new(size,size,Enumerable.Repeat((byte)255,3*size*size).ToArray());
        });
        Assert.Equal(27,maps["print"].Data.Count(v=>v==1));
        Assert.Contains("portrait made during",Assert.Throws<InvalidDataException>(() => stage.Maps()).Message);
    }
}
