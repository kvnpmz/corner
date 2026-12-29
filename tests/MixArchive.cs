using System.Runtime.InteropServices;
using System.Text;
using System.Text.Json.Nodes;

namespace Gia.Tests;

public sealed class MixArchive
{
    static string Root => MixFixture.Root;
    static string Inputs(int part) => Path.Combine(Root, ".golden", "Mixer", part.ToString());

    static SoundClip Clip(string dir, JsonNode? input)
    {
        if (input.IsNumber()) return new([input.Num()], 1, true);
        var row = input.Obj();
        var data = File.ReadAllBytes(Files.Inside(dir, row.S("file")));
        return row.B("single")
            ? SoundClip.From(MemoryMarshal.Cast<byte, float>(data.AsSpan()).ToArray(), row.I("channels"))
            : new(MemoryMarshal.Cast<byte, double>(data.AsSpan()).ToArray(), row.I("channels"));
    }

    static JsonObject Earlier(Context ctx, string folder, ScenePlan plan, Dictionary<string, float[]> takes)
    {
        string dir = Inputs(ctx.Episode!.Value);
        var inputs = Files.Load(Path.Combine(dir, "inputs.json")).Obj();
        var events = plan.Events.Select(Data.Obj).ToDictionary(e => e.S("id"));
        var session = new MixSession(plan, name => Sound.Raw(Mixer.Recording(ctx, Path.GetFileName(name))));
        var spoken = new HashSet<string>();
        foreach (var op in inputs.A("ops").Select(Data.Obj))
        {
            var options = op.O("args");
            string name = op.S("name"), stem = op.S("stem");
            SoundClip Source() => Clip(dir, op["wave"]);
            switch (op.S("op"))
            {
                case "speech":
                    var id = op.S("id");
                    var e = events[id];
                    Assert.True(spoken.Add(id));
                    var speech = op["wave"] != null ? Source() :
                        Sound.Speech(SoundClip.From(takes[id], 1, Sound.Finished(e.S("path"))));
                    session.Dialogue(e, speech, options);
                    break;
                case "add": session.Add(stem, Source(), options); break;
                case "fx": session.Fx(name, options); break;
                case "radio": session.Radio(name, options); break;
                case "engine": session.Engine(options); break;
                case "set": case "overlay": case "multiply":
                    session.Edit(op.S("op"), stem, op.I("start"), op.I("end"), Source());
                    break;
                case "saturate":
                    session.Saturate(stem, op.I("start"), op.I("end"), op.N("gain"), op.N("scale"));
                    break;
                default: Assert.Fail("Unknown sound operation"); break;
            }
        }
        Assert.True(spoken.SetEquals(events.Keys));
        Sound.Master(folder, session.Stems, inputs.N("gain"));
        return inputs.O("checks");
    }

    internal static (double Correlation, double Level, double Maximum) Difference(float[] x, float[] y)
    {
        Assert.Equal(x.Length, y.Length);
        double xx = 0, yy = 0, xy = 0, sumX = 0, sumY = 0, peak = 0;
        for (int i = 0; i < x.Length; i++)
        {
            double a = x[i], b = y[i];
            xx += a*a;
            yy += b*b;
            xy += a*b;
            sumX += a;
            sumY += b;
            peak = Math.Max(peak, Math.Abs(a-b));
        }
        if (xx == 0 && yy == 0) return (1, 0, 0);
        double r = (xy - sumX*sumY/x.Length) / Math.Sqrt((xx - sumX*sumX/x.Length) * (yy - sumY*sumY/x.Length));
        return (Math.Clamp(r, -1, 1), 10*Math.Log10(yy/xx), peak);
    }

    static int Opening(JsonObject expected, JsonArray events, Dictionary<string, float[]> layers, float[] decoded,
        float[] raw, int until)
    {
        int n = events[0].Obj().I("endSample");
        var later = events[1].Obj();
        Assert.Equal(expected.I("takeSamples"), n);
        Assert.Equal(expected.N("rawRMS"), Mixer.Db(raw));
        foreach ((string key, float[] track) in new[] { ("float", layers["premix"]), ("pcm", layers["mix"]), ("aac", decoded) })
        {
            double? Db(int a, int b) => Mixer.Db(track.AsSpan(2*a, 2*(b-a)));
            var reference = expected.O(key);
            Assert.Equal(reference.N("hook"), Db(0, n));
            Assert.Equal(reference.N("normal"), Db(later.I("startSample"), later.I("endSample")));
            double peak = 0;
            foreach (float value in track) peak = Math.Max(peak, Math.Abs(value));
            Assert.InRange(Math.Abs(reference.N("peak") - peak), 0, 1e-6);
            Assert.True(track.AsSpan(2*(n+2048), 2*(until-n-2048)).IndexOfAnyExcept(0f) < 0);
            Assert.Equal(reference.I("zeroSamples"), until - n - 2048);
            Assert.Equal(reference.N("attack"), Db(0, 480));
            Assert.Equal(reference.N("tail"), Db(Math.Max(0, n-1920), n));
            Assert.Equal(reference.N("before"), Db(until-1600, until));
            Assert.Equal(reference.N("after"), Db(until, until+1600));
        }
        return 26;
    }

    sealed class RecordedListener(string author, int part, int samples, JsonArray events, Dictionary<string, JsonObject> decisions) : IListener
    {
        int index;
        readonly Queue<string> retries = new();
        public int Heard { get; private set; }
        public int Retried { get; private set; }
        public string Backend => "recorded film clips";
        public Transcript Hear(float[] clip)
        {
            if (index++ == 0)
            {
                Assert.Equal(samples, clip.Length);
                return new Transcript("", []);
            }
            bool retry = index > events.Count + 1;
            string key = retry ? retries.Dequeue() : $"{part}-{events[index-2].Obj().S("id")}";
            var row = decisions[key];
            if (retry) Retried++;
            else
            {
                Heard++;
                if (!row.B("first")) retries.Enqueue(key);
            }
            var path = Path.Combine(author, "clips", retry ? "pad" : "film", key + ".wav");
            byte[] bytes = File.ReadAllBytes(path);
            Assert.True(bytes.AsSpan(36, 4).SequenceEqual("data"u8));
            var pcm = MemoryMarshal.Cast<byte, short>(bytes.AsSpan(44));
            Assert.Equal(pcm.Length, clip.Length);
            for (int i = 0; i < pcm.Length; i++)
                if (pcm[i] / 32768f != clip[i]) Assert.Fail($"{key} sample {i} does not match the listener input");
            return new Transcript(row[retry ? "padded" : "film"].Str(), []);
        }
        public void Dispose() { }
    }

    [ArchiveFact]
    public void EveryLayerAndMeasuredLineMatchesItsReference()
    {
        var config = new Settings(Path.Combine(Root, "gia.toml"));
        var decisions = File.ReadLines(Path.Combine(Root, ".golden", "Listener", "decisions.jsonl"))
            .Select(row => JsonNode.Parse(row).Obj()).ToDictionary(row => row.S("key"));
        var house = SceneSetup.ReadHouse(Path.Combine(Root, "house"));
        var log = new StringBuilder();
        int layers = 0, controls = 0, lines = 0, padded = 0, corrected = 0, legacy = 0;
        for (int part = 18; part <= 56; part++)
        {
            using var work = new MixFixture();
            var ctx = new Context(Root, ["--project", work.Folder]) { Episode = part };
            string source = Path.Combine(config.Text("paths.archive"), "part" + part);
            JsonNode Read(string name) => Files.Load(Path.Combine(source, name + ".json"));
            var hooks = new RecordedHooks(Path.Combine(Root, ".golden", "Hooks", part.ToString()));
            var plan = Directions.Resolve(Read("cues").Obj(), Read("performance").Arr(), house, hooks.Columns);
            var events = plan.Events;
            var takes = events.Select(Data.Obj).ToDictionary(e => e.S("id"), e =>
                Sound.Wav(Voicebank.Recording(ctx, e), part < 26 ? SpeechTrim.Core : SpeechTrim.Standard));
            string audio = Files.Inside(ctx.Out, "audio");
            JsonObject checks;
            if (part == 56)
            {
                using var lua = new FilmLua(Path.Combine(Root, "films", "56"), ctx.House);
                var result = Mixer.Build(ctx, plan, lua);
                Assert.Equal(audio, result.Folder);
                Assert.Equal(new[] { "library/music/neon_drive.wav" },Files.Load(Path.Combine(audio,"sources.json")).Strings());
                Assert.Equal(-15.1, result.Loudness);
                Assert.Equal(-1.8, result.Peak);
                checks = lua.Read("checks").Obj();
            }
            else checks = Earlier(ctx, audio, plan, takes);
            var tracks = Mixer.Verify(audio, plan, checks);
            int samples = checked(plan.Frames * Sound.Spf);
            foreach (string name in Mixer.Layers)
            {
                var original = Wave.ReadLayer(Path.Combine(source, "audio", name + ".wav"), samples, name == "mix");
                var (r, level, peak) = Difference(original, tracks[name]);
                if (!(r > .999 && Math.Abs(level) < .1))
                    Assert.Fail($"Part {part} {name} correlation {r:R}, level difference {level:R}");
                log.AppendLine($"{part} {name} r {r:R} dB {level:R} maximum {peak:R}");
                layers++;
            }
            var key = Read("checks/audio-review").Obj();
            var movie = Path.Combine(config.Text("paths.corner"), "films", $"part{part}.mp4");
            Assert.Equal(key.S("sha256"), Files.Sha(movie));
            var decoded = Mixer.Decode(movie, samples);
            var report = Mixer.Measurements(decoded, events, e => takes[e.S("id")]);
            if (key.ContainsKey("boundary"))
                legacy += Opening(key.O("boundary"), events, tracks, decoded, takes[events[0].Obj().S("id")], checks.I("isolated_until"));
            Mixer.Isolated(events, tracks, checks, decoded);
            using var listener = new RecordedListener(config.Text("paths.nano"), part, samples, events, decisions);
            Mixer.Transcribe(report, decoded, new Recognition(listener));
            Assert.Equal(events.Count, listener.Heard);
            lines += listener.Heard;
            padded += listener.Retried;
            double max = 0;
            void Compare(JsonObject output, JsonObject target, string[] fields)
            {
                foreach (string field in fields)
                {
                    if (!target.ContainsKey(field)) continue;
                    double error = Math.Abs(target[field].Num() - output[field].Num());
                    Assert.InRange(error, 0, 1e-6);
                    max = Math.Max(max, error);
                    controls++;
                }
            }
            Compare(report, key, ["spoken", "pauses", "opening", "tail"]);
            Assert.Equal(events.Count, report.A("lines").Count);
            for (int i = 0; i < events.Count; i++)
            {
                var row = report.A("lines")[i].Obj();
                var expected = key.A("lines")[i].Obj();
                Assert.Equal(expected.S("id"), row.S("id"));
                var verdict = decisions[$"{part}-{row.S("id")}"];
                Assert.Equal(verdict.B("reference"), row.B("wordsMatch"));
                Assert.Equal(verdict.B("accepted"), row.B("wordsMatch"));
                if (row.B("paddedMatch")) corrected++;
                Compare(row, expected, ["startSample", "endSample", "internalQuietMs", "db", "correlation", "peak", "attack_ms", "release_ms"]);
            }
            log.AppendLine($"{part} lines {events.Count} retries {listener.Retried} maximum review difference {max:R}");
            Files.Write(Path.Combine(Root, ".golden", "Mixer", "layers.txt"), log.ToString());
        }
        Assert.Equal((234, 6251, 808, 208), (layers, controls, lines, legacy));
        Assert.Equal((50, 11), (padded, corrected));
    }
}
