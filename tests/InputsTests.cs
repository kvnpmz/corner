using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class InputsTests : IDisposable
{
    readonly AuditionFilm film = new();
    Context Ctx => film.Context;
    string Local(string name) => Files.Inside(Ctx.Film,name);
    string Stored(string sha) => Local("out/checks/direction-inputs/"+sha);

    public InputsTests()
    {
        Files.Write(Local("card.md"),"# Part 33\n");
        Files.Write(Local("media/hand.txt"),"A right glove.");
        film.Audition();
        film.Lock();
    }

    [Fact]
    public void APreparedReceiptCannotTrustDamagedMissingOrReplacedRecoveryCopies()
    {
        Directed.Compile(Ctx);
        var receipt = Files.Load(Local("out/direction.json")).Obj();
        var names = receipt.A("saved").Strings();
        string media = "media/hand.txt";
        Assert.Contains(media,names);
        string selected = Assert.Single(names,n=>n.StartsWith("library/vo/cache/",StringComparison.Ordinal));
        Assert.Throws<Failure>(()=>Inputs.Verify(Ctx,receipt));
        Inputs.Verify(Ctx,receipt,true);
        Inputs.Verify(Ctx,receipt);
        Assert.Equal(Files.Sha(Ctx.PathTo(selected)),Files.Sha(Stored(receipt.O("inputs").S(selected))));
        string path = Stored(receipt.O("inputs").S(media));
        File.Delete(path);
        Assert.Contains("missing or damaged",Assert.Throws<Failure>(()=>Inputs.Verify(Ctx,receipt)).Message);
        Inputs.Verify(Ctx,receipt,true);
        Files.Write(path,"different");
        Assert.Throws<Failure>(()=>Inputs.Verify(Ctx,receipt,true));
        Assert.Equal("different",File.ReadAllText(path));
        File.Delete(path);
        File.CreateSymbolicLink(path,Local(media));
        Assert.Throws<Failure>(()=>Inputs.Verify(Ctx,receipt));
        Assert.Throws<Failure>(()=>Inputs.Verify(Ctx,receipt,true));
        Assert.Equal("A right glove.",File.ReadAllText(Local(media)));
    }

    [Fact]
    public void FilmShaderTravelsWithTheWorkprintAndChangingItInvalidatesTheScene()
    {
        const string name="window.glsl",original="float glow() { return 1.; }";
        Files.Write(Local(name),original);
        Directed.Compile(Ctx);
        var receipt=Files.Load(Local("out/direction.json")).Obj();
        Assert.Equal(Files.Sha(Local(name)),receipt.O("inputs").S(name));
        RenderCut.Capture(Ctx,Local("out/versions/first"),RenderCut.Hashes(Ctx));
        Files.Write(Local(name),"float glow() { return 0.; }");
        Assert.Equal(original,File.ReadAllText(Local("out/versions/first/"+name)));
        Assert.Contains(name,Assert.Throws<Failure>(()=>Directed.Load(Ctx)).Message);
    }

    [Fact]
    public void AChangedRecoveryClassAndAnExtraInputInvalidateTheEdit()
    {
        Directed.Compile(Ctx);
        var receipt = Files.Load(Local("out/direction.json")).Obj();
        receipt.O("recovery").O("scene.lua")["storage"]="git";
        Assert.Contains("stale recovery",Assert.Throws<Failure>(()=>Inputs.Verify(Ctx,receipt,true)).Message);
        Files.Write(Local("media/second.txt"),"Another glove.");
        Assert.Contains("second.txt",Assert.Throws<Failure>(()=>Directed.Load(Ctx)).Message);
    }

    [Fact]
    public void ARewrittenHashCannotHideACorruptPerformance()
    {
        Directed.Compile(Ctx);
        Directed.Verify(Ctx);
        var camera = Local("out/cameras.json");
        var data = Files.Load(camera).Obj();
        data.A("frames")[0]![7]=65;
        Files.Save(camera,data);
        var path = Local("out/direction.json");
        var receipt = Files.Load(path).Obj();
        receipt.O("outputs")["cameras.json"]=Files.Sha(camera);
        Files.Save(path,receipt);
        Assert.Contains("cameras.json",Assert.Throws<Failure>(()=>Directed.Verify(Ctx)).Message);
    }

    [Fact]
    public void RejectHardLinksForAnEditableFile()
    {
        string source = Local("card.md");
        Assert.True(Files.Singular(source));
        string other = Local("same");
        ProcessTool.Run("ln",[source,other]).Require("link");
        Assert.True(Files.Regular(source));
        Assert.False(Files.Singular(other));
        Assert.False(Files.Singular(source));
    }

    public void Dispose() => film.Dispose();
}
