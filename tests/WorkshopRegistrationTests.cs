namespace Gia.Tests;

public sealed class WorkshopRegistrationTests
{
    [Theory]
    [InlineData("usher.paint(id)","usher.paint()","paint/1")]
    [InlineData("usher.cast(id, maps)","usher.cast(id)","cast/2")]
    [InlineData("usher.pose(row, f)","usher.pose(row, f, extra)","pose/2")]
    [InlineData("usher.build(m, actor, p)","usher.helper(m, actor, p)","build/3")]
    [InlineData("return usher","usher.dress=true return usher","dress/3")]
    [InlineData("return usher","usher.dress=math.floor return usher","dress/3")]
    [InlineData("return usher","usher.KEY='Q' return usher","adapter ID differs")]
    [InlineData("return usher","return 9","return a table")]
    public void RejectAnInvalidRegistrationBeforeAnyVoiceCall(string original,string replacement,string message)
    {
        using var film = new AuditionFilm();
        string file = Files.Inside(film.Context.Film,"scene.lua");
        Files.Write(file,"return {actors={M={},V={}}}");
        Files.Write(Files.Inside(film.Context.Film,"checks.lua"),WorkshopGuestFilm.Checks);
        string role = Files.Inside(film.Context.Film,"usher.lua");
        Files.Write(role,WorkshopGuestFilm.Usher.Replace(original,replacement));
        Assert.Contains(message,Assert.Throws<Failure>(() => film.Audition()).Message);
        Assert.Equal(0,film.Calls);
        Assert.Equal(0,film.Recorded);
        Assert.False(File.Exists(Voicebank.Options(film.Context)));
    }

    [Fact]
    public void TheSameReadWithARegisteredGuestReachesTheFakeVoice()
    {
        using var film = new AuditionFilm();
        Files.Write(Files.Inside(film.Context.Film,"scene.lua"),"return {actors={M={},V={}}}");
        Files.Write(Files.Inside(film.Context.Film,"checks.lua"),WorkshopGuestFilm.Checks);
        Files.Write(Files.Inside(film.Context.Film,"usher.lua"),WorkshopGuestFilm.Usher);
        Assert.Equal(2,film.Audition().Measured);
        Assert.Equal(2,film.Recorded);
    }

    [Theory]
    [InlineData("return {cast={V={module='../../elsewhere'}}}","guest module")]
    [InlineData("return {cast={V={module='house.guest'}}}","guest module")]
    [InlineData("return {cast={V={module='drawing'}}}","guest module")]
    [InlineData("return {cast={V={module='set'}}}","guest module")]
    [InlineData("return {cast={V={module='missing'}}}","guest module")]
    [InlineData("return {cast={V={module='usher', adapter='women'}}}","unknown fields")]
    [InlineData("return {cast={X={module='usher'}}}","unlisted")]
    [InlineData("return {cast={V={adapter='gus'}}}","adapter ID differs")]
    [InlineData("return {cast={V={adapter='formal',seed=-4}}}","nonnegative seed")]
    [InlineData("return {}","add a cast adapter")]
    public void NameEachGuestInThisFilmOnly(string checks,string message)
    {
        using var film = new WorkshopGuestFilm();
        film.Write("checks",checks);
        Assert.Contains(message,Assert.Throws<Failure>(() => film.Open()).Message);
    }

    [Fact]
    public void RegisterCannotLoadOtherProgramsOrExposeDebugServices()
    {
        using var film = new WorkshopGuestFilm();
        film.Write("usher","""
            assert(debug==nil and io==nil and os==nil and load==nil and package==nil)
            assert(not pcall(require,"../other"))
            assert(not pcall(require,"io"))
            """+"\n"+WorkshopGuestFilm.Usher);
        using var play = film.Open();
        Assert.Equal("women",play.Actor("V").Adapter);
        film.Write("checks","return {cast=ordered{'V',{module='usher'},'V','women'}}");
        Assert.Contains("duplicate field",Assert.Throws<InvalidDataException>(() => film.Open()).Message);
        Assert.Contains("duplicate",Assert.Throws<Failure>(() => Ensemble.Register(["M","M"],42)).Message);
        Assert.Contains("identifier",Assert.Throws<Failure>(() => Ensemble.Register(["bad.id"],42)).Message);
    }

    [Theory]
    [InlineData("id=id, fit=","id='X', fit=","adapter ID differs")]
    [InlineData("adapter=\"women\"","adapter=\"gus\"","adapter ID differs")]
    [InlineData("adapter=\"women\"","adapter=\"unknown\"","unknown cast adapter")]
    [InlineData("ribbon=page:image()","ribbon=-4","finish ribbon")]
    [InlineData("seed=4204","seed=-1","nonnegative seed")]
    public void NoFallbackWhenTheFilmReturnsABrokenCostume(string original,string replacement,string message)
    {
        using var film = new WorkshopGuestFilm();
        film.Write("usher",WorkshopGuestFilm.Usher.Replace(original,replacement));
        Assert.Contains(message,Assert.Throws<Failure>(() => film.Open()).Message);
    }
}
