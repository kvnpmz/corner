namespace Gia.Tests;

public sealed class WorkshopPictureTests
{
    [Fact]
    public void HatShowsInTheFilmsLightAndSeekingBackRepeatsTheFrame()
    {
        using var film = new WorkshopGuestFilm();
        using var play = film.Open();
        using var scope = new Renderer(play,180,0);
        var first = scope.Render(play.Prepare(0));
        var middle = play.Prepare(12);
        var smiling = scope.Render(middle);
        Assert.True(first.Zip(smiling).Count(p => Math.Abs(p.First-p.Second)>2) > 1000);
        Assert.True(middle.Layers[1].Mesh!.Remove("guest.V.ribbon"));
        var noRibbon = scope.Render(middle);
        Assert.True(smiling.Zip(noRibbon).Count(p => Math.Abs(p.First-p.Second)>2) > 500);
        Assert.Equal(first,scope.Render(play.Prepare(0)));
    }

    [Fact]
    public void APortraitUsesTheGuestsBodyAndCostumeAndTheSetsPoseCanBuildOnTheGuest()
    {
        using var film = new WorkshopGuestFilm();
        film.Write("set",WorkshopGuestFilm.Set.Replace("return {sets=room", """
            local function pose(key,f)
                local p = d.crew(key,f)
                p.brow = .3
                return p
            end
            local function maps()
                local p = d.pose("V",12)
                local sheet = d.page(16,16,"000000")
                local photo = d.portrait("V",p,p.H+Z,p.H,36,{.6,.7,.8},16)
                sheet:paste(photo,0,0)
                return {poster=sheet:image()}
            end
            return {pose=pose, maps=maps, sets=room
            """));
        using var play = film.Open();
        var (_,body) = play.Person("V",12);
        int expected = body.Pack()["guest.V.ribbon"].Length;
        var posters = play.Staging.Maps((actor,p,m,_,_,size) =>
        {
            Assert.Same(play.Actor("V"),actor);
            Assert.Equal(.3,p.Brow);
            Assert.Equal(.6,p.Smile,12);
            Assert.Equal(expected,m.Pack()["guest.V.ribbon"].Length);
            return new RawMap(size,size,new byte[size*size*3]);
        });
        Assert.Equal(16,posters["poster"].Width);
    }

    [Fact]
    public void TwoGuestsMayUseOneModuleWithoutSharingTheirTextureHandles()
    {
        using var film = new WorkshopGuestFilm();
        var path = Files.Inside(film.Context.Film,"scene.lua");
        film.Write("scene",File.ReadAllText(path).Replace("actors={V=", "actors={W={stand={1,0,0}},V="));
        film.Write("checks","return {cast={V={module='usher'},W={module='usher'}}}");
        using var play = film.Open();
        Assert.Contains("guest.V.ribbon",play.Person("V",0).Mesh.Pack().Keys);
        Assert.Contains("guest.W.ribbon",play.Person("W",0).Mesh.Pack().Keys);
        Assert.DoesNotContain("guest.V.ribbon",play.Person("W",0).Mesh.Pack().Keys);
        Assert.NotEqual(play.Pose("V",0).Origin,play.Pose("W",0).Origin);
        var second = play.Show.Animation.Actors["W"][0];
        Assert.Equal(0,second[Perform.Index["yaw"]]);
    }
}
