using System.Security.Cryptography;

namespace Gia.Tests;

public sealed class ShopSignTests
{
    [Fact]
    public void TheShopFaceUsesIntegerWidthsAndHistoricFallbackGlyphs()
    {
        var page = new Page(384,56,"163e54");
        var blank = page.Bytes.ToArray();
        foreach (bool serif in new[]{false,true})
            Assert.Contains("font has no",Assert.Throws<Failure>(() => page.Text("🍤",192,25,"ffe6af",31,serif:serif)).Message);
        Assert.Throws<Failure>(() => Lettering.Font(31,true,true));
        Assert.Contains("off the page",Assert.Throws<Failure>(() => page.Text("CAFÉ LUC",0,0,"ffe6af",31,aileron:true)).Message);
        Assert.True(page.Bytes.SequenceEqual(blank));
        Assert.Equal([121d,15,263,37],page.Text("CAFÉ LUC",192,25,"ffe6af",31,aileron:true));
        Assert.Equal("fb6dfc36eea248f790db88318f50127689a925c54b5e178ffd96857954877831",
            Convert.ToHexStringLower(SHA256.HashData(page.Bytes)));
    }

    [Fact]
    public void LuaSelectsTheSameFacesForMeasuringAndPainting()
    {
        using var film = new ClearanceFilm();
        using var play = film.Open(BusinessFilm.Scene("{}"),"""
            local d = require("house.drawing")
            local function read()
                local p = d.page(384,56)
                return {p:measure("CAFÉ LUC",31,"mm","Aileron"),
                    p:text("CAFÉ LUC",192,25,"ffe6af",31,nil,"mm","Aileron"),
                    p:measure("FIFTH ST",31),p:measure("FIFTH ST",31,"la",true)}
            end
            return {read=read}
            """);
        var rows = play.Staging.Call("set","read").Arr();
        Assert.Equal([-71d,-10,71,12,142],rows[0].Doubles());
        Assert.Equal([121d,15,263,37],rows[1].Doubles());
        Assert.Equal([0d,9,137,31,137.015625],rows[2].Doubles());
        Assert.Equal([0d,7,167,30,167.140625],rows[3].Doubles());
    }

    [Theory]
    [InlineData("p:measure('word',31,'bad')","two-letter anchor")]
    [InlineData("p:measure('word',31,'la','wrong')","Aileron")]
    [InlineData("p:text('word',90,25,'ffffff',31,nil,'mm',7)","Aileron")]
    [InlineData("p:measure('🍤',31)","font has no")]
    [InlineData("p:noise(rng(5),-.2)","nonnegative deviation")]
    public void LuaReportsAnInvalidLetteringRequest(string action,string reason)
    {
        using var film = new ClearanceFilm();
        using var play = film.Open(BusinessFilm.Scene("{}"),$$"""
            local d = require("house.drawing")
            return {probe=function()
                local p = d.page(384,56)
                return {{action}}
            end}
            """);
        Assert.Contains(reason,Assert.Throws<InvalidDataException>(() => play.Staging.Call("set","probe")).Message);
    }

    [Fact]
    public void BrightnessUsesOneDrawPerPixelAfterTheBrushAndClipsOnlyWhenRequested()
    {
        using var film = new ClearanceFilm();
        using var play = film.Open(BusinessFilm.Scene("{}"),"""
            local d = require("house.drawing")
            local function paint(clip)
                local r = rng(316)
                for i=1,3 do r:normal(0,12) end
                local p = d.page(2,2,"97816f")
                return p:noise(r,1.7,clip)
            end
            return {maps=function() return {plain=paint(false),clipped=paint()} end}
            """);
        var maps = play.Staging.Maps();
        float[] values = [.5093538165f,.435143292f,.37442565f,1.85937834f,1.58847547f,1.36682773f,
            .96129823f,.82124150f,.70664966f,.68431693f,.58461511f,.50304091f];
        Assert.Equal(values,maps["plain"].Data);
        Assert.Equal(values.Select(x=>Math.Clamp(x,0f,1f)),maps["clipped"].Data);
        Assert.Throws<Failure>(() => new Page(2,2).Noise(new Rng(47),double.NaN));
        Assert.Throws<Failure>(() => new Page(8,8,"000000").Noise(new Rng(31),double.MaxValue));
    }
}
