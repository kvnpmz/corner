using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class RatchetTests : IDisposable
{
    readonly Context ctx;
    readonly string candidate, sidecar, checks, render, pin, master, record;
    readonly JsonObject verified;

    internal static (JsonObject Checks,JsonObject Render) Sample()
    {
        string sha = Files.Digest("candidate");
        var checks = Data.Object(new
        {
            file = "films/16/out/candidate_16.mp4", sha256 = sha, bytes = 9, frames = 3, camera_frames = 3,
            mix_samples_per_channel = 4800, duration_seconds = .1, full_decode = "pass", faststart = true,
            video = "720x1280 30/1 H.264 High yuv420p BT.709", audio = "AAC-LC stereo 48000",
            shots = 1, voices = 1, integrated_LUFS = -15, true_peak_dBTP = -2,
            sync_windows = new[] { 0,1600,3200 }.Select(i => new { start_sample = i,length = 100,delay_samples = 0,correlation = 1 }),
            suspect_exposure = new int[0], unexpected_duplicates = new int[0], near_freeze_ranges = new int[0],
            large_changes = new int[0], zero_motion_noncut_frames = 0, status = "pass", failures = new string[0]
        });
        return (checks,Data.Object(new { frames = 3, movie = sha, preset = "fast", msaa = 4, internalWidth = 720, mapTaps = 4 }));
    }

    public RatchetTests()
    {
        string home = Environment.GetEnvironmentVariable("GIA_ROOT")!;
        string folder = Directory.CreateDirectory(Path.Combine(home,".build","tmp",Path.GetRandomFileName())).FullName;
        ctx = new(home,["--project",folder]) { Episode = 16 };
        candidate = Path.Combine(ctx.Out,"candidate_16.mp4");
        sidecar = Path.Combine(ctx.Out,"candidate.sha256");
        checks = Path.Combine(ctx.Out,"checks/checks.json");
        render = Path.Combine(ctx.Out,"checks/render.json");
        pin = ctx.PathTo("benchmarks","part16.json");
        master = ctx.PathTo("masters","part16.mp4");
        record = ctx.PathTo("masters","part16.checks.json");
        Files.Write(Path.Combine(ctx.Film,"card.md"),"# Part 16\n");
        Files.Write(candidate,"candidate");
        var (c,r) = Sample();
        Files.Save(checks,c);
        Files.Save(render,r);
        string sha = Files.Sha(candidate);
        Files.Write(sidecar,$"{sha}  {c.S("file")}\n");
        verified = Data.Object(new { status = "ok",master_sha256 = sha });
        Files.Save(Path.Combine(ctx.Out,"checks/release/approval.json"),new
        {
            episode = 16, approved_sha256 = sha, candidate_sha256 = sha, candidate_sidecar_sha256 = Files.Sha(sidecar)
        });
    }

    JsonObject Deliver()
    {
        var release = Ratchet.ReleaseRecord(ctx,16,verified);
        release["schema"] = 2;
        release["contract"] = Contracts.Identity(16);
        release["manifest_sha256"] = new string('0',64);
        Files.Save(record,release);
        File.Copy(candidate,master);
        return release;
    }

    [Fact]
    public void RecognizeBothDeliveryPresetsAndRejectWorkprints()
    {
        var (checks,render) = Sample();
        foreach (var preset in new[] { "fast", "veryfast" })
        {
            render["preset"] = preset;
            Assert.Equal(preset,Ratchet.Measure(checks,render,16).Metrics.S("preset"));
        }
        render["preset"] = "superfast";
        Assert.Throws<Failure>(() => Ratchet.Measure(checks,render,16));
    }

    [Fact]
    public void RejectEveryInvalidCountOrMeasurement()
    {
        foreach (var edit in new Action<JsonObject,JsonObject>[]
        {
            (c,r) => c["sync_windows"] = new JsonArray(),
            (c,r) => c.A("sync_windows")[1]!["start_sample"] = 0,
            (c,r) => c.A("sync_windows")[2]!["length"] = 1601,
            (c,r) => c.A("sync_windows")[1]!["length"] = 0,
            (c,r) => c.A("sync_windows")[1]!["delay_samples"] = false,
            (c,r) => c.A("sync_windows")[0]!["correlation"] = 1.001,
            (c,r) => c["faststart"] = false, (c,r) => c["near_freeze_ranges"] = null,
            (c,r) => c["voices"] = -1, (c,r) => c["shots"] = true, (c,r) => c.Remove("shots"),
            (c,r) => c["duration_seconds"] = .1002, (c,r) => c["integrated_LUFS"] = "3",
            (c,r) => c["full_decode"] = "incomplete", (c,r) => c["video"] = "360x640",
            (c,r) => c["audio"] = "mono", (c,r) => r["frames"] = 4, (c,r) => r["movie"] = "old",
            (c,r) => r["msaa"] = 2, (c,r) => r["preset"] = "fastest", (c,r) => r["mapTaps"] = -1
        })
        {
            var (c,r) = Sample();
            edit(c,r);
            Assert.Equal(3,Assert.Throws<Failure>(() => Ratchet.Measure(c,r,16)).Code);
        }
    }

    [Fact]
    public void TheEnginePassCannotHideARegression()
    {
        var (c,r) = Sample();
        c["true_peak_dBTP"] = -.9;
        c["large_changes"] = new JsonArray(2);
        c.A("sync_windows")[1]!["delay_samples"] = -2;
        var (metrics,errors) = Ratchet.Measure(c,r,16);
        Assert.Equal(["large_changes","loudness or peak","sync"],errors);
        Assert.Equal(2,metrics.I("max_lag_samples"));
        Assert.False(File.Exists(pin));
        c["status"] = "fail";
        Assert.Equal("engine checks",Ratchet.Measure(c,r,16).Failures.Last());
    }

    [Fact]
    public void LevelsAndSyncAreInclusiveAtBothEdges()
    {
        var (c,r) = Sample();
        foreach (double level in new[] { -16.501,-16.5,-13.8,-13.799 })
        foreach (double peak in new[] { -1.0,-.999 })
        foreach (int lag in new[] { -2,-1,1,2 })
        foreach (double corr in new[] { .8999,.90 })
        {
            c["integrated_LUFS"] = level;
            c["true_peak_dBTP"] = peak;
            c.A("sync_windows")[1]!["delay_samples"] = lag;
            c.A("sync_windows")[1]!["correlation"] = corr;
            var errors = Ratchet.Measure(c,r,16).Failures;
            Assert.Equal(level is < -16.5 or > -13.8 || peak > -1,errors.Contains("loudness or peak"));
            Assert.Equal(Math.Abs(lag) > 1 || corr < .90,errors.Contains("sync"));
        }
    }

    [Fact]
    public void ExistingBenchmarksAreComparedAndNeverOverwritten()
    {
        Deliver();
        var metrics = Ratchet.Baseline(ctx,16);
        Assert.Equal("benchmarks/part16.json",Ratchet.Save(ctx,16,metrics,dryRun:true));
        Assert.False(File.Exists(pin));
        Assert.Throws<Failure>(() => Ratchet.Save(ctx,16,metrics));
        Directory.CreateDirectory(ctx.PathTo("benchmarks"));
        Assert.Equal("benchmarks/part16.json",Ratchet.Save(ctx,16,metrics));
        Assert.True(JsonNode.DeepEquals(metrics,Ratchet.Baseline(ctx,16)));
        string digest = Files.Sha(pin);
        metrics["LUFS"] = -14.001;
        Assert.Throws<Failure>(() => Ratchet.Save(ctx,16,metrics));
        Assert.Equal(digest,Files.Sha(pin));
        Files.Save(pin,metrics);
        Assert.Throws<Failure>(() => Ratchet.Baseline(ctx,16));
    }

    [Fact]
    public void AChangedCandidateSidecarOrApprovalCannotBeReleased()
    {
        Assert.Throws<Failure>(() => Ratchet.CandidateRecord(ctx,15));
        string original = File.ReadAllText(sidecar);
        Files.Write(sidecar,"wrong");
        Assert.Throws<Failure>(() => Ratchet.CandidateRecord(ctx,16));
        Files.Write(sidecar,original + " ");
        Assert.Throws<Failure>(() => Ratchet.CandidateRecord(ctx,16));
        // Both endings parse, but the owner approved the exact bytes with a final newline.
        Files.Write(sidecar,original.TrimEnd('\n'));
        Ratchet.CandidateRecord(ctx,16);
        Assert.Throws<Failure>(() => Ratchet.ReleaseRecord(ctx,16,verified));
        Files.Write(sidecar,original);
        Files.Write(candidate,"not right");
        Assert.Throws<Failure>(() => Ratchet.CandidateRecord(ctx,16));
        Assert.Equal("films/16/out/candidate_16.mp4",Ratchet.Read(checks).S("file"));
    }

    [Fact]
    public void ALocalDeliveryMustBindApprovalHashStatusAndContractToTheSameMovie()
    {
        var original = Deliver();
        Ratchet.Baseline(ctx,16);
        foreach (var edit in new Action<JsonObject>[]
        {
            r => r["approval"] = new JsonObject(), r => r.O("verified")["status"] = "failed",
            r => r["schema"] = 7, r => r["contract"] = Contracts.Identity(16,historical:true),
            r => r["manifest_sha256"] = new string('A',64), r => r.O("checks")["file"] = "films/part16.mp4",
            r => r.O("checks")["large_changes"] = new JsonArray(1)
        })
        {
            var bad = original.DeepClone().AsObject();
            edit(bad);
            Files.Save(record,bad);
            Assert.Equal(3,Assert.Throws<Failure>(() => Ratchet.Baseline(ctx,16)).Code);
        }
        Files.Save(record,original);
        Files.Write(master,"corrupted");
        Assert.Throws<Failure>(() => Ratchet.Baseline(ctx,16));
        File.Delete(master);
        Assert.Throws<Failure>(() => Ratchet.Baseline(ctx,16));
    }

    [Fact]
    public void RejectNonlocalAndMalformedEvidence()
    {
        string link = ctx.PathTo("alias");
        Directory.CreateSymbolicLink(link,ctx.Out);
        Assert.Throws<Failure>(() => Ratchet.Local(Path.Combine(link,"candidate_16.mp4")));
        File.Delete(render);
        File.CreateSymbolicLink(render,checks);
        Assert.Throws<Failure>(() => Ratchet.CandidateRecord(ctx,16));
        File.Delete(render);
        Files.Write(render,"[");
        Assert.Equal(3,Assert.Throws<Failure>(() => Ratchet.Read(render)).Code);
        if (OperatingSystem.IsLinux()) Assert.False(Files.Regular("/dev/null"));
    }

    public void Dispose() => Directory.Delete(ctx.Root,true);
}
