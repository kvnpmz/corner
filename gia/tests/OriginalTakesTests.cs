using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class OriginalTakesTests
{
    static string[] Recorded(IEnumerable<string> files) =>
        files.Where(k=>k.StartsWith("library/vo/cache/",StringComparison.Ordinal)).Order().ToArray();

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void RebuildingAnEditNeedsBothReadingsButNoUnusedAlternative(bool shorten)
    {
        using var film=new AuditionFilm();
        var ctx=film.Context;
        string Local(string path)=>Files.Inside(ctx.Film,path);
        string Saved(string sha)=>Local("out/checks/direction-inputs/"+sha);
        var first=film.Audition().Bank.A("greeting");
        string original=first[0].Obj().O("event").S("path");
        string spare=first[1].Obj().O("event").S("path");
        var row=film.Voices.O("lines").O("greeting");
        var reads=row.A("reads");
        var spec=new JsonObject { ["delivery"]=reads[0].Str() };
        if (shorten) spec["shorten"]=new JsonArray(8,17);
        else spec["repair"]="softer";
        reads[0]=spec;
        film.Write();
        Files.Write(Local("checks.lua"),"return {repair=function(id,name,raw) assert(name=='softer') return raw*.5 end}");
        Files.Write(Local("set.lua"),"return {}");
        Files.Write(Local("sound.lua"),"return {}");
        Files.Write(Local("card.md"),"# Part 33");
        film.Audition();
        string edited=film.Lock()[0].Obj().S("path");
        Assert.NotEqual(edited,original);
        Assert.Equal(2,film.Recorded);
        Directed.Compile(ctx);
        var receipt=Files.Load(Local("out/direction.json")).Obj();
        var both=new[]{edited,original}.Order().ToArray();
        Assert.Equal(both,Recorded(receipt.O("inputs").Keys()));
        Assert.Equal(both,Recorded(receipt.A("saved").Strings()));
        Inputs.Verify(ctx,receipt,capture:true);
        string hash=Files.Sha(ctx.PathTo(original));
        string selected=Files.Sha(ctx.PathTo(edited));
        Assert.NotEqual(hash,selected);
        Assert.Equal(hash,Files.Sha(Saved(hash)));
        Assert.Equal(selected,Files.Sha(Saved(selected)));
        string sandbox=Directory.CreateDirectory(ctx.PathTo(".build/cycle")).FullName;
        var copy=Cycle.Project(ctx,sandbox,33,null,false);
        Assert.Equal(hash,Files.Sha(copy.PathTo(original)));
        Assert.Equal(selected,Files.Sha(copy.PathTo(edited)));
        Assert.False(File.Exists(copy.PathTo(spare)));
        Assert.False(Files.SameFile(ctx.PathTo(original),copy.PathTo(original)));
        Directed.Compile(copy,false);
        File.Delete(ctx.PathTo(spare));
        Directed.Verify(ctx);
        File.Delete(ctx.PathTo(original));
        Assert.Contains(original,Assert.Throws<Failure>(()=>Directed.Compile(ctx)).Message);
        Assert.False(File.Exists(ctx.PathTo(original)));
        File.Copy(Saved(hash),ctx.PathTo(original));
        Directed.Verify(ctx);
        File.Delete(Saved(hash));
        Assert.Contains("damaged rebuild copy",Assert.Throws<Failure>(()=>Inputs.Verify(ctx,receipt)).Message);
        Assert.Equal(2,film.Recorded);
    }

    [ArchiveFact]
    public void EveryOriginalAndEditedPathMatchesTheArchivedCapture()
    {
        int originals=0,selected=0,edits=0;
        for (int number=18;number<=56;number++)
        {
            using var p=new PlanningProject(number);
            File.Copy(Path.Combine(Program.Home,"gia.toml"),Path.Combine(p.Root,"gia.toml"),true);
            var ctx=new Context(Program.Home,["--project",p.Root]) { Episode=number };
            string home=Files.Inside(ctx.Settings.Text("paths.archive"),"part"+number);
            string Read(string name)=>Files.Inside(home,name);
            var voices=Files.Load(Read("voices.json")).Obj();
            Files.Write(p.FileAt("voices.lua"),FilmLua.Encode(voices,true));
            Files.Write(p.FileAt("script.md"),File.ReadAllText(Read("SCRIPT.md")));
            var locked=Files.Load(Read("approved.json")).Obj();
            Files.Save(p.FileAt("out/approved.json"),locked);
            var reference=Files.Load(Read("direction.json")).Obj().O("inputs");
            var actual=Inputs.Sources(ctx);
            string[] files=Recorded(actual.Keys);
            Assert.Equal(Recorded(reference.Keys()),files);
            foreach (string path in files) Assert.Equal(reference.S(path),Files.Sha(actual[path]));
            string[] picks=locked.Select(item=>item.Value.Arr()[1].Str()).ToArray();
            Assert.Subset(files.ToHashSet(),picks.ToHashSet());
            var raw=files.Except(picks).Select(key=>reference.S(key)).ToArray();
            foreach (string tag in locked.Select(item=>item.Value.Arr()[0].Str()))
                if (raw.Any(hash=>tag.EndsWith("-"+hash[..16],StringComparison.Ordinal))) edits++;
            originals+=raw.Length;
            selected+=picks.Length;
        }
        Assert.Equal((808,58,56),(selected,edits,originals));
    }
}
