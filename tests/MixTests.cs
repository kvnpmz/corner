using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class MixTests
{
    static void Near(double[] expected, double[] values)
    {
        Assert.Equal(expected.Length, values.Length);
        for (int i = 0; i < expected.Length; i++) Assert.InRange(Math.Abs(values[i] - expected[i]), 0, 1e-12);
    }

    [Fact]
    public void ShelfPeakAndPolyphaseResamplingFollowReferenceVectors()
    {
        double[] x = [.25,-.5,.4,.7,.1,-.8,.3,.2,.5];
        Near([.25,.4,.7,.7,.7,.7,.3,.5,.5], Dsp.Maximum(x, 4));
        Near([.25,.4,.7,.7,.7,.3,.3,.5,.5], Dsp.Maximum(x, 3));
        Near([.2036509283931877,-.3862115948665313,.2951545016672107,.5872435620753356,.14978900259770206,
            -.6060098765920893,.20178269888370207,.16501423901011825,.4253149570170787], Dsp.Shelf(x, 4500, .76));
        Near([.250159141272278,-.42398032331417784,-.17295164203180494,.5933082794056241,.7004455955623784,
            .3766272778509189,-.5679509745702525,-.6199061370780166,.3001909695267335,.2770966637801471,
            .29616473847030067,.48384946602868156], Dsp.Resample(x, 4, 3));
        Near([-.05488168712895965,.31405581117533665,-.13505062794727754,.27883029046064284], Dsp.Resample(x, 2, 5));
        Near([.09535668268755254,-.290276738563054,.8163910551574681,-.07327104449045917,-.4328281401623507,
            .38441934782437914,.3194769125303861], Dsp.Resample(x, 6, 8));
        Near(x, Dsp.Resample(x, 7, 7));
        var signal = Enumerable.Range(0, 19).SelectMany(_ => x).ToArray();
        var stereo = signal.SelectMany(v => new[] { v, -2*v }).ToArray();
        Near(Dsp.Gaussian(signal, 3.1).SelectMany(v => new[] { v, -2*v }).ToArray(), Dsp.Gaussian(stereo, 3.1, 2));
        Near([1, 1, 1.5, 2, 4, 4], Dsp.Interp([-1, 0, .5, 1, 2, 3], [0, 1, 2], [1, 2, 4]));
        Assert.Throws<Failure>(() => Dsp.Resample(x, 0, 1));
        Assert.Throws<Failure>(() => Dsp.Maximum(x, 0));
    }

    [Fact]
    public void NamedRepairReturnsAnIndependentWaveAndRejectsExpiredBuffers()
    {
        using var fixture = new MixFixture();
        File.WriteAllText(fixture.FileName("checks.lua"), """
            local s = require("house.audio")
            local saved
            local function repair(key, name, raw)
                if name == "old" then return saved end
                saved = raw
                if name == "stereo" then return s.stereo(raw,raw) end
                if name == "bad" then return raw / 0 end
                if name == "too long" then return s.clock(90) end
                assert(key == "a" and name == "treat" and #raw == 1200)
                local gain = s.interp(s.time(raw), {0,.01}, {0,1})
                return s.concat(s.slice(gain*raw, 0, 600), s.slice(raw*.5 + raw*.25, 600))
            end
            return {repair=repair}
            """);
        using var lua = new FilmLua(fixture.Folder, Path.Combine(MixFixture.Root, "house"));
        var raw = MixFixture.Tone(1200);
        var result = Mixer.Repair(lua, "a", "treat", raw);
        Assert.Equal(raw.Length, result.Length);
        for (int i = 0; i < result.Length; i++)
            Assert.InRange(Math.Abs(result[i] - raw[i]*(i < 600 ? Math.Min(1, i/480d) : .75)), 0, 1e-7);
        Assert.Equal(MixFixture.Tone(1200), raw);
        string path = fixture.FileName("repaired.wav");
        Wave.WriteMono(path, result);
        Assert.Equal(result, Sound.Raw(path));
        Assert.Throws<Failure>(() => Mixer.Repair(lua, "a", "old", raw));
        Assert.Throws<Failure>(() => Mixer.Repair(lua, "a", "stereo", raw));
        Assert.Throws<Failure>(() => Mixer.Repair(lua, "a", "bad", raw));
        Assert.Throws<InvalidDataException>(() => Mixer.Repair(lua, "a", "too long", raw));
    }

    [Fact]
    public void RejectsUnreachableMediaWrongDurationsAndInvalidEffects()
    {
        using var work = new MixFixture();
        var ctx = new Context(MixFixture.Root, ["--project", work.Folder]) { Episode = 56 };
        Directory.CreateDirectory(Path.Combine(ctx.Film, "media"));
        string safe = Path.Combine(ctx.Film, "media", "safe.wav");
        Wave.WriteMono(safe, MixFixture.Tone(8000));
        Assert.Equal(safe, Mixer.Recording(ctx, "safe.wav"));
        Assert.Throws<Failure>(() => Mixer.Recording(ctx, "../safe.wav"));
        Assert.Throws<Failure>(() => Mixer.Recording(ctx, "media/../safe.wav"));
        Assert.Throws<Failure>(() => Mixer.Recording(ctx, "script.md"));
        File.CreateSymbolicLink(Path.Combine(ctx.Film, "media", "link.wav"), safe);
        Assert.Throws<Failure>(() => Mixer.Recording(ctx, "link.wav"));
        File.WriteAllText(Path.Combine(ctx.Film, "sound.lua"), """
            local a = require("house.audio")
            return {process=function(e,y) return a.slice(y,0,#y-1) end, design=function(s) end}
            """);
        using var lua = new FilmLua(ctx.Film, ctx.House);
        var plan = MixFixture.Plan();
        Assert.Contains("preserve", Assert.Throws<Failure>(() =>
            Mixer.Render(plan, lua, _ => MixFixture.Tone(8000), _ => [])).Message);
        var session = new MixSession(plan, _ => MixFixture.Tone(1200));
        Assert.Throws<Failure>(() => session.Fx("room", new JsonObject { ["seconds"] = .3, ["until"] = 10, ["db"] = -40 }));
        Assert.Throws<Failure>(() => session.Radio("short", new()));
        Assert.Throws<Failure>(() => session.Engine(new JsonObject { ["at"] = 4, ["key"] = 9 }));
        Assert.Throws<Failure>(() => session.Add("foley", new([1]), new JsonObject { ["line"] = "hello", ["frame"] = "moment.hit", ["db"] = -20 }));
    }

    [Fact]
    public void ArrivalAndAudibilityUseExactIntervals()
    {
        var plan = MixFixture.Plan();
        var session = MixFixture.Session(plan);
        var track = session.Stems["foley"];
        var rules = new JsonObject { ["lands"] = new JsonArray { new JsonArray("foley", "moment.hit") } };
        Assert.Throws<Failure>(() => Mixer.Timing(plan, session.Stems, rules));
        int at = 15*Sound.Spf;
        track[2*at] = .2f;
        Mixer.Timing(plan, session.Stems, rules);
        track[2*(at-2000)] = .2f;
        Assert.Contains("early", Assert.Throws<Failure>(() => Mixer.Timing(plan, session.Stems, rules)).Message);
        rules = new JsonObject { ["audible"] = new JsonArray { new JsonArray("foley", 0, "end") } };
        Assert.Throws<Failure>(() => Mixer.Timing(plan, session.Stems, rules));
        track.AsSpan().Fill(.012f);
        Mixer.Timing(plan, session.Stems, rules);
        Assert.Equal(30, Mixer.InternalQuietMs([0, .4f, .01f, 0, 0, .00001f, 1, 0]));
        Assert.Equal(0, Mixer.InternalQuietMs([0, 0, 0]));
    }

    sealed class Listener(params string[] answers) : IListener
    {
        public string Backend => "test";
        public List<float[]> Clips { get; } = [];
        public Transcript Hear(float[] mono48000)
        {
            Clips.Add(mono48000);
            return new Transcript(answers[Clips.Count-1], []);
        }
        public void Dispose() { }
    }

    [Fact]
    public void ReviewUsesTheAcceptedSecondHearingAndKeepsIndependentWarnings()
    {
        var rows = Data.Array(new[]
        {
            new { id = "figure", text = "40,000", startSample = 0, endSample = 4000, correlation = 1d },
            new { id = "again", text = "The plant.", startSample = 6000, endSample = 8500, correlation = .99 },
            new { id = "weak", text = "Your plant.", startSample = 9500, endSample = 11000, correlation = .7 },
            new { id = "wrong", text = "I said no.", startSample = 11100, endSample = 12500, correlation = .93 }
        });
        var report = new JsonObject { ["lines"] = rows };
        using var listener = new Listener("Forty thousand the plant your plant I said no", "forty thousand", "The plan",
            "Your plant", "I said so", "The plant", "I said so");
        Mixer.Transcribe(report, MixFixture.Tone(30000), new Recognition(listener));
        Assert.Equal(7, listener.Clips.Count);
        Assert.Equal(19200 + 2500, listener.Clips[5].Length);
        Assert.True(listener.Clips[5].AsSpan(0, 9600).IndexOfAnyExcept(0f) < 0);
        Assert.True(listener.Clips[5].AsSpan(9600, 2500).SequenceEqual(listener.Clips[2]));
        Assert.True(listener.Clips[5].AsSpan(12100).IndexOfAnyExcept(0f) < 0);
        Assert.True(report.B("wordsMatch"));
        Assert.True(rows[0].Obj().B("wordsMatch"));
        Assert.True(rows[1].Obj().B("wordsMatch"));
        Assert.Equal("The plan", rows[1].Obj().S("heard"));
        Assert.True(rows[1].Obj().B("paddedMatch"));
        Assert.False(rows[3].Obj().B("wordsMatch"));
        Assert.Equal(new[] { "weak", "wrong" }, report["inspect"].Strings());
        var silent = new JsonObject { ["lines"] = new JsonArray() };
        Mixer.Transcribe(silent, new float[4000], new Recognition(listener));
        Assert.Equal(7, listener.Clips.Count);
        Assert.Empty(silent.A("inspect"));
    }

    [Fact]
    public void TheMixNamesOnlyTheRecordingsTheFilmOpened()
    {
        using var work=new MixFixture();
        var ctx=new Context(MixFixture.Root,["--project",work.Folder]) { Episode=56 };
        string take="library/vo/cache/fixture.wav",path=ctx.PathTo(take);
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        Directory.CreateDirectory(Path.Combine(ctx.Film,"media"));
        Wave.WriteMono(path,MixFixture.Tone(48000));
        Wave.WriteMono(Path.Combine(ctx.Film,"media","local.wav"),MixFixture.Tone(48000));
        var plan=MixFixture.Plan(start:0,samples:48000);
        plan.Events[0]!["path"]=take;
        plan.Events[0]!["sha256"]=Files.Sha(path);
        Files.Write(Path.Combine(ctx.Film,"sound.lua"),"""
            local a = require("house.audio")
            local function design(s)
                local _,unused="name","skyline_car.mp3"
                local local_hit = a.raw("local.wav")
                assert(#local_hit == #a.raw("media/local.wav"))
                assert(#a.raw("marv_pistol/sync.wav") > 0)
                s.radio("neon_drive.wav", {at=0, ["until"]=15, db=-39})
            end
            return {levels=function(e) return {db=-17.25} end, design=design}
            """);
        using var lua=new FilmLua(ctx.Film,ctx.House);
        var mix=Mixer.Build(ctx,plan,lua);
        string names=Path.Combine(mix.Folder,"sources.json");
        Assert.Equal(new[]{"library/music/neon_drive.wav","library/props/marv_pistol/sync.wav","media/local.wav"},
            Files.Load(names).Strings());
        Files.Write(Path.Combine(ctx.Out,"direction.json"),"{}");
        var binding=Directed.Binding(ctx);
        Assert.Equal(Files.Sha(names),binding.S("sounds"));
        Files.Save(names,new JsonArray());
        Assert.False(JsonNode.DeepEquals(binding,Directed.Binding(ctx)));
    }

    [Fact]
    public void TheRealAacPrecheckAndFinalReviewReadTheirOwnInputs()
    {
        using var work = new MixFixture();
        var ctx = new Context(MixFixture.Root, ["--project", work.Folder]) { Episode = 56 };
        Directory.CreateDirectory(ctx.Film);
        string takePath = "library/vo/cache/fixture.wav";
        string path = ctx.PathTo(takePath);
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        Wave.WriteMono(path, MixFixture.Tone(48000));
        var plan = MixFixture.Plan(start: 0, samples: 48000);
        var e = plan.Events[0].Obj();
        e["path"] = takePath;
        e["sha256"] = Files.Sha(path);
        File.WriteAllText(Path.Combine(ctx.Film, "sound.lua"), """
            return {levels=function(e) return {db=-17.25} end, design=function(s) end}
            """);
        File.WriteAllText(Path.Combine(ctx.Film, "checks.lua"), """
            local function check(events, s)
                assert(#events == 1 and s.max(s.abs(s.stem("dialogue"))) > .01)
                assert(s.max(s.abs(s.stem("music"))) == 0)
            end
            return {check_stems=check}
            """);
        using var lua = new FilmLua(ctx.Film, ctx.House);
        using var listener = new Listener("Hello", "Hello");
        var recognition = new Recognition(listener);
        var result = Mixer.Build(ctx, plan, lua);
        Assert.Empty(Files.Load(Path.Combine(result.Folder,"sources.json")).Strings());
        Assert.InRange(result.Loudness, -16.5, -13.8);
        Assert.Null(result.Pauses);
        Assert.Empty(listener.Clips);
        string movie = work.FileName("sound.m4a");
        ProcessTool.Run("ffmpeg", ["-nostdin", "-v", "error", "-threads", "1", "-filter_threads", "1",
            "-i", result.Master, "-c:a", "aac", "-b:a", "256k", movie]).Require("AAC");
        var (report, decoded) = Mixer.Review(ctx, plan, lua, movie, recognition);
        Assert.Equal(96000, decoded.Length);
        Assert.Equal(Files.Sha(movie), report.S("sha256"));
        Assert.Single(listener.Clips);
        Assert.True(report.B("wordsMatch"));
        Assert.True(File.Exists(Path.Combine(ctx.Out, "checks", "audio-review.json")));
        File.WriteAllText(movie, "bad movie");
        Assert.Throws<Failure>(() => Mixer.Review(ctx, plan, lua, movie, recognition));
        Assert.Single(listener.Clips);
    }
}
