namespace Gia.Tests;

public sealed class AudioEvidenceTests
{
    [Theory]
    [InlineData("low",true)]
    [InlineData("high",true)]
    [InlineData("correlation",false)]
    [InlineData("duplicate",false)]
    [InlineData("overrun",false)]
    [InlineData("missing length",false)]
    [InlineData("negative start",false)]
    [InlineData("clock",false)]
    [InlineData("late",false)]
    [InlineData("quiet",false)]
    [InlineData("peak",false)]
    [InlineData("weak",false)]
    public void RecordedAndMeasuredAudioAgree(string change,bool pass)
    {
        using var p=new ReviewProject();
        p.Prepare();
        var (checks,render)=Ratchet.CandidateRecord(p.Ctx,26);
        checks["true_peak_dBTP"]=-1;
        checks["integrated_LUFS"]=change=="low" ? -16.5 : -13.8;
        var windows=checks.A("sync_windows");
        foreach (var w in windows) w!["correlation"]=.90;
        windows[0]!["delay_samples"]=-1;
        windows[1]!["delay_samples"]=1;
        var last=windows[2]!.Obj();
        switch (change)
        {
            case "correlation": last["correlation"]=1.2; break;
            case "duplicate": last["start_sample"]=0; break;
            case "overrun": last["start_sample"]=47999; break;
            case "missing length": last.Remove("length"); break;
            case "negative start": last["start_sample"]=-1; break;
            case "clock": checks["mix_samples_per_channel"]=1; break;
            case "late": last["delay_samples"]=2; break;
            case "quiet": checks["integrated_LUFS"]=-16.51; break;
            case "peak": checks["true_peak_dBTP"]=-.99; break;
            case "weak": last["correlation"]=.899; break;
        }
        Files.Save(p.Check("checks.json"),checks);
        Result Report(params string[] args)=>Evidence.Run(p.Command(["evidence","26","--archive-iteration","test","--dry-run",..args]));
        Assert.Equal(pass,Data.Object(Report().Data).O("audio").B("within_limits"));
        Assert.Equal(pass,MovieCheck.Failures(checks).Length==0);
        if (pass)
        {
            Assert.Equal(0,Report("--check-audio").Code);
            Assert.Empty(Ratchet.Measure(checks,render,26).Failures);
            return;
        }
        Assert.Equal(1,Assert.Throws<Failure>(()=>Report("--check-audio")).Code);
        if (change is "late" or "quiet" or "peak" or "weak")
            Assert.NotEmpty(Ratchet.Measure(checks,render,26).Failures);
        else Assert.Equal(3,Assert.Throws<Failure>(()=>Ratchet.Measure(checks,render,26)).Code);
    }
}
