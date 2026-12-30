using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature="Give one film a guest of its own")]
public sealed class WorkshopGuestSteps : IDisposable
{
    WorkshopGuestFilm? film;
    AuditionFilm? reading;
    Play? first,second;
    (Pose Pose,Dictionary<string,float[]> Mesh) left,right;
    Failure? refusal;

    public void Dispose()
    {
        first?.Dispose();
        second?.Dispose();
        film?.Dispose();
        reading?.Dispose();
    }

    [Given("the usher has her own paint, fitted costume, smile and hat")]
    public void Cast()
    {
        film = new WorkshopGuestFilm();
        first = film.Open();
        second = film.Open();
        Assert.NotSame(first.Lua,second.Lua);
        Assert.NotSame(first.Actor("V"),second.Actor("V"));
    }

    [When("two workers draw the usher in different frame orders")]
    public void Draw()
    {
        first!.Prepare(23);
        second!.Prepare(0);
        var a = first.Person("V",12);
        first.Prepare(0);
        var b = second.Person("V",12);
        second.Prepare(23);
        left = (a.Pose,a.Mesh.Pack());
        right = (b.Pose,b.Mesh.Pack());
    }

    [Then("the same joint positions, textures and dressed vertices appear on each matching frame")]
    public void Agree()
    {
        Assert.Equal(left.Pose.P,right.Pose.P);
        Assert.Equal(left.Pose.R,right.Pose.R);
        Assert.Equal(left.Pose.Smile,right.Pose.Smile);
        Assert.Equal(left.Mesh.Keys,right.Mesh.Keys);
        Assert.NotEmpty(left.Mesh["guest.V.ribbon"]);
        foreach (var (name,values) in left.Mesh) Assert.Equal(values,right.Mesh[name]);
    }

    [Given("an offscreen guest with a missing dressing function")]
    public void Broken()
    {
        reading = new AuditionFilm();
        Files.Write(Files.Inside(reading.Context.Film,"scene.lua"),"return {actors={M={},V={}}}");
        Files.Write(Files.Inside(reading.Context.Film,"checks.lua"),WorkshopGuestFilm.Checks);
        Files.Write(Files.Inside(reading.Context.Film,"usher.lua"),WorkshopGuestFilm.Usher.Replace("usher.dress(","usher.mend("));
    }

    [When("the director tries to audition the dialogue")]
    public void Audition() => refusal = Assert.Throws<Failure>(() => reading!.Audition());

    [Then("the missing function is named before any take is made")]
    public void Stopped()
    {
        Assert.Contains("dress/3",refusal!.Message);
        Assert.Equal(0,reading!.Recorded);
        Assert.Equal(0,reading.Calls);
    }

    [Then("correcting the guest lets the same audition reach the test voice")]
    public void Retry()
    {
        Files.Write(Files.Inside(reading!.Context.Film,"usher.lua"),WorkshopGuestFilm.Usher);
        Assert.Equal(2,reading.Audition().Measured);
        Assert.Equal(2,reading.Recorded);
    }
}
