namespace Gia.Tests;

public sealed class IncrementalTests
{
    [Fact]
    public void RealClipSkipsDrawingRemixesThenRejectsDamagedEvidence()
    {
        using var film=new WorkshopGuestFilm();
        using var play=film.Open();
        var ctx=film.Context;
        Files.Write(Path.Combine(ctx.Film,"card.md"),"# Part 42\n");
        Files.Save(Path.Combine(ctx.Out,"shots.json"),play.Show.Plan.Board);
        Files.Write(Path.Combine(ctx.Out,"candidate.srt"),"");
        string mix=Path.Combine(ctx.Out,"audio/mix.wav");
        Directory.CreateDirectory(Path.GetDirectoryName(mix)!);
        Wave.WriteFloat(mix,new float[3200*24]);
        string visual=Files.Digest("scene");
        Result Run() => RenderCut.Clip(ctx,play.Show,"welcome",4,16,visual,Files.Sha(mix),()=>{});
        var first=Run();
        Assert.Equal(12,first.Data["drawn_frames"]);
        string movie=(string)first.Artifacts["movie"]!;
        long modified=Files.Modified(movie);
        string hash=Files.Sha(movie);
        var repeat=Run();
        Assert.Equal("reuse",repeat.Data["decision"]);
        Assert.Equal(0,repeat.Data["drawn_frames"]);
        Assert.Equal(modified,Files.Modified(movie));
        Assert.Equal(hash,Files.Sha(movie));
        float[] samples=new float[3200*24];
        for (int i=6*3200;i<9*3200;i++) samples[i]=(float)(.15*Math.Sin(i*.05));
        Wave.WriteFloat(mix,samples);
        var remixed=Run();
        Assert.Equal("remix",remixed.Data["decision"]);
        Assert.Equal(0,remixed.Data["drawn_frames"]);
        string updated=Files.Sha(movie);
        Assert.NotEqual(hash,updated);
        File.AppendAllText((string)first.Artifacts["motion"]!,"damage");
        Assert.Equal("render",Run().Data["decision"]);
        Assert.Equal(updated,Files.Sha(movie));
        visual=Files.Digest("different camera");
        Assert.Equal("render",Run().Data["decision"]);
    }

    [Fact]
    public void ExplainsChangedSourcesWithoutPublishing()
    {
        using var sample=new ReleaseProject();
        var ctx=sample.Start(16);
        ReleaseProject.Conform(ctx);
        string before=Files.Sha(Path.Combine(ctx.Out,"direction.json"));
        Files.Write(Path.Combine(ctx.Film,"sound.lua"),"return {}");
        var result=Explain.Run(new Context(sample.Root,["explain","changes","--episode","16"]));
        Assert.Contains(result.Summary,s=>s.Contains("sound.lua") && s.Contains("mix"));
        Assert.Equal(before,Files.Sha(Path.Combine(ctx.Out,"direction.json")));
        Files.Write(sample.At("masters/part16.mp4"),"frozen");
        var frozen=Explain.Run(new Context(sample.Root,["explain","changes","--episode","16"]));
        Assert.Equal("gia library 16 --json",Assert.Single(frozen.Next));
    }
}
