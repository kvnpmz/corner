using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

internal sealed class MixFixture : IDisposable
{
    public static string Root => Environment.GetEnvironmentVariable("GIA_ROOT")!;
    public string Folder { get; } = Directory.CreateDirectory(Path.Combine(Root, ".build", "tmp", Path.GetRandomFileName())).FullName;
    public string FileName(string name) => Path.Combine(Folder, name);
    public static float[] Tone(int count, double amplitude = .2) =>
        Enumerable.Range(0, count).Select(i => (float)(amplitude*Math.Sin(.03*i))).ToArray();

    public static ScenePlan Plan(int frames = 30, int start = 9000, int samples = 8000)
    {
        var setup = new SceneSetup(Data.Object(new { actors = new { M = new { } } }), new());
        var events = samples == 0 ? new JsonArray() : Data.Array(new[]
        {
            new { id = "hello", text = "Hello", speaker = "M", startSample = start, endSample = start + samples, samples }
        });
        var board = Data.Object(new { frames, shots = new object[] { }, moments = new { hit = 15 } });
        return new ScenePlan(setup, events, board, new(), new(), []);
    }

    public static MixSession Session(ScenePlan plan)
    {
        var session = new MixSession(plan, _ => throw new InvalidOperationException("unexpected recording"));
        foreach (var line in plan.Events.Select(Data.Obj))
            session.Dialogue(line, Sound.Speech(SoundClip.From(Tone(line.I("samples")))));
        return session;
    }

    public void Dispose() => Directory.Delete(Folder, true);
}

[Binding]
[Scope(Feature = "A readable film on one picture and sound clock")]
public sealed class MixSteps : IDisposable
{
    readonly MixFixture fixture = new();
    readonly JsonObject rules = new();
    ScenePlan plan = null!;
    MixSession session = null!;
    Dictionary<string, float[]> tracks = null!;
    Failure? error;
    string expected = "";
    float[] aac = [];
    JsonArray events = [];
    (double? Spoken, double? Pauses) levels;

    [Given(@"^a prepared mix with (.*)$")]
    public void Prepared(string defect)
    {
        plan = MixFixture.Plan(start: 31);
        session = MixFixture.Session(plan);
        Sound.Master(fixture.Folder, session.Stems, 0);
        tracks = Mixer.Verify(fixture.Folder, plan, rules);
        Assert.True(tracks["dialogue"].AsSpan(0, 62).IndexOfAnyExcept(0f) < 0);
        Assert.True(tracks["dialogue"].AsSpan(64, 15000).IndexOfAnyExcept(0f) >= 0);
        switch (defect)
        {
            case "a layer changed without its premix":
                tracks["music"][0] = .001f;
                Wave.WriteFloat(fixture.FileName("music.wav"), tracks["music"]);
                expected = "sum differs";
                break;
            case "a layer at 44100 Hz":
                Wave.WriteFloat(fixture.FileName("music.wav"), tracks["music"], 44100);
                expected = "invalid rate";
                break;
            case "audible dialogue during declared silence":
                rules["silence"] = new JsonArray { new JsonArray("dialogue", 0, 8000) };
                expected = "expected silence";
                break;
            default: throw new InvalidOperationException(defect);
        }
    }

    [When("the sound is checked")]
    public void Check() => error = Assert.Throws<Failure>(() => Mixer.Verify(fixture.Folder, plan, rules));

    [Then("verification fails")]
    public void Failed() => Assert.Contains(expected, error!.Message);

    [Given("the scene calls for speech alone before a named sample")]
    public void Isolated()
    {
        plan = MixFixture.Plan();
        session = MixFixture.Session(plan);
        rules["isolated_until"] = 32000;
        session.Add("music", SoundClip.From(MixFixture.Tone(12000)), new JsonObject { ["frame"] = 20, ["db"] = -30 });
        Sound.Master(fixture.Folder, session.Stems, 0);
        tracks = Mixer.Verify(fixture.Folder, plan, rules);
        var opening = Mixer.Isolated(plan.Events, tracks, rules, tracks["mix"]).Obj();
        Assert.Equal(new[] { "hello" }, opening["lines"].Strings());
        Assert.True(opening.I("silentSamples") > 15000);
        Assert.Null(opening.O("aac")["later"]);
        var dirty = (float[])tracks["mix"].Clone();
        dirty[2*25000] = .01f;
        Assert.Throws<Failure>(() => Mixer.Isolated(plan.Events, tracks, rules, dirty));
    }

    [When("another layer makes sound in that interval")]
    public void Another()
    {
        session.Add("music", SoundClip.From(MixFixture.Tone(9000)), new JsonObject { ["db"] = -45 });
        Sound.Master(fixture.Folder, session.Stems, 0);
        tracks = Mixer.Verify(fixture.Folder, plan, rules);
    }

    [Then("isolation fails")]
    public void FailsIsolation()
    {
        var failure = Assert.Throws<Failure>(() => Mixer.Isolated(plan.Events, tracks, rules, tracks["mix"]));
        Assert.Contains("music: starts", failure.Message);
        Assert.Contains("voices alone until 32000", failure.Message);
    }

    [Then("the same opening need not be voice-only without that instruction")]
    public void Unrestricted()
    {
        Assert.Null(Mixer.Isolated(plan.Events, tracks, new(), tracks["mix"]));
        foreach (var until in new JsonNode[] { 2.5, 5000, 99999 })
            Assert.Throws<Failure>(() => Mixer.Isolated(plan.Events, tracks, new JsonObject { ["isolated_until"] = Data.Node(until) }));
    }

    [Given("a named moment on frame {int}")]
    public void Named(int frame)
    {
        plan = MixFixture.Plan(120, samples: 0);
        Assert.Equal(frame, Directions.When(plan, "moment.hit"));
    }

    void Effect(MixSession mix, string name) => mix.Fx(name, new JsonObject
    {
        ["at"] = "moment.hit-1", ["seconds"] = .3, ["db"] = -35, ["pan"] = .15
    });

    [When("an effect is placed a frame before it")]
    public void PlaceEffects()
    {
        session = MixFixture.Session(plan);
        foreach (string name in Sound.Effects.Keys) Effect(session, name);
        Assert.Contains("choose", Assert.Throws<Failure>(() => Effect(session, "missing")).Message);
    }

    [Then("its sound starts on the frame {int} sample boundary in its own atmosphere or foley stem")]
    public void Start(int frame)
    {
        Assert.Equal(8, Sound.Effects.Count);
        foreach (var (name, effect) in Sound.Effects)
        {
            var mix = MixFixture.Session(plan);
            Effect(mix, name);
            var samples = mix.Stems[effect.Stem];
            Assert.True(samples.All(float.IsFinite));
            Assert.Equal(2*frame*Sound.Spf + 2, Array.FindIndex(samples, v => v != 0));
            Assert.True(samples.AsSpan(2*(frame+9)*Sound.Spf).IndexOfAnyExcept(0f) < 0);
            foreach (var (stem, x) in mix.Stems)
                if (effect.Stem != stem) Assert.True(x.AsSpan().IndexOfAnyExcept(0f) < 0);
        }
    }

    static void Custom(MixSession mix) => mix.Add("foley", new SoundClip(Enumerable.Repeat(1d, 1600).ToArray()),
        new JsonObject { ["frame"] = "moment.hit+30", ["offset"] = 7, ["db"] = -32 });

    [Then("a custom recording can use the same moment with frame and sample offsets")]
    public void CustomSample()
    {
        Custom(session);
        int last = Array.FindLastIndex(session.Stems["foley"], value => value != 0) / 2;
        Assert.Equal(46*Sound.Spf + 5, last);
    }

    [Then("repeating the design reproduces the same samples without adding to dialogue or music")]
    public void Deterministic()
    {
        var other = MixFixture.Session(plan);
        foreach (string name in Sound.Effects.Keys) Effect(other, name);
        Custom(other);
        foreach (var (name, x) in session.Stems)
            Assert.True(x.AsSpan().SequenceEqual(other.Stems[name]));
        Assert.True(session.Stems["dialogue"].AsSpan().IndexOfAnyExcept(0f) < 0);
        Assert.True(session.Stems["music"].AsSpan().IndexOfAnyExcept(0f) < 0);
    }

    [Given("an AAC track with overlapping lines and trailing encoder padding")]
    public void Encoded()
    {
        events = Data.Array(new[] { new { startSample = 17, endSample = 20000 }, new { startSample = 19900, endSample = 23999 } });
        var tone = MixFixture.Tone(48000);
        Wave.WriteFloat(fixture.FileName("mix.wav"), tone.SelectMany(x => new[] { x, x }).ToArray());
        var path = fixture.FileName("probe.m4a");
        ProcessTool.Run("ffmpeg", ["-nostdin", "-v", "error", "-threads", "1", "-filter_threads", "1",
            "-i", fixture.FileName("mix.wav"), "-c:a", "aac", "-b:a", "256k", path]).Require("AAC");
        var full = Wave.Decode(path, 2);
        Assert.InRange(full.Length / 2, 48001, 49024);
        aac = Mixer.Decode(path, 48000);
        Assert.Equal(96000, aac.Length);
        Assert.True(full.AsSpan(0, 96000).SequenceEqual(aac));
        Assert.Throws<Failure>(() => Mixer.Decode(path, full.Length/2 - 1025));
        Assert.Throws<Failure>(() => Mixer.Decode(path, full.Length/2 + 1));
    }

    [When("Corner measures dialogue and pauses")]
    public void Measure() => levels = Mixer.Levels(aac, events, 48000);

    [Then("each spoken sample counts once and padding contributes to neither region")]
    public void SampleUnion()
    {
        Assert.Equal(Mixer.Db(aac.AsSpan(34, 2*(23999-17))), levels.Spoken);
        Assert.Equal(Mixer.Db([..aac[..34], ..aac[(2*23999)..]]), levels.Pauses);
        Assert.Null(Mixer.Levels(aac, [], 48000).Spoken);
        Assert.Null(Mixer.Levels(aac, new JsonArray { new JsonObject { ["startSample"] = 0, ["endSample"] = 48000 } }, 48000).Pauses);
        var synthetic = new float[2*48128];
        synthetic.AsSpan(34, 2*(23999-17)).Fill(.125f);
        synthetic.AsSpan(96000).Fill(.8f);
        Assert.Equal((-18.062, -160d), Mixer.Levels(synthetic, events, 48000));
    }

    [Then("the speech lead must exceed the film's limit, normally {int} dB, when both regions exist")]
    public void Lead(int decibels)
    {
        Assert.NotEmpty(Mixer.Separation(-17, -17-decibels));
        Assert.Empty(Mixer.Separation(-17, -17-decibels-.001));
        Assert.Empty(Mixer.Separation(null, -13));
        Assert.Empty(Mixer.Separation(-13, null));
        Assert.Empty(Mixer.LevelIssues(-16.5, -1));
        Assert.Empty(Mixer.LevelIssues(-13.8, -1));
        Assert.Equal(2, Mixer.LevelIssues(-13.7, -.9).Count);
    }

    [Then("the film's current limit applies to reused measurements")]
    public void Reuse()
    {
        MixLevels Try() => Mixer.Precheck(fixture.FileName("mix.wav"), events, 30, rules, fixture.Folder);
        Assert.Contains("speech versus pause", Assert.Throws<Failure>(Try).Message);
        var cache = fixture.FileName("encoded-mix.json");
        File.SetLastWriteTimeUtc(cache, DateTime.UnixEpoch);
        rules["min_separation_db"] = -3;
        Assert.NotNull(Try().Spoken);
        Assert.Equal(DateTime.UnixEpoch, File.GetLastWriteTimeUtc(cache));
        events.Clear();
        Assert.Null(Try().Spoken);
        Assert.NotEqual(DateTime.UnixEpoch, File.GetLastWriteTimeUtc(cache));
    }

    public void Dispose() => fixture.Dispose();
}
