using System.Diagnostics;
using System.Text.Json.Nodes;
using Reqnroll;

namespace Gia.Tests;

[Binding]
[Scope(Feature = "A readable film on one picture and sound clock")]
public sealed class CaptionsSteps
{
    const string Long = "You two are the only guys in a strip club looking at me.";
    const string Question = "Can you still see him?";
    JsonArray events = [], shots = [], cues = [], own = [], warnings = [];
    string text = "", sidecar = "";
    float[] sample = [];
    Exception? error;
    SubtitleTrack track = null!;
    byte[] full = [], half = [], first = [], last = [];
    CameraRow[] lenses = [];
    readonly Dictionary<int, double> report = [];

    static JsonObject Event(string id, string text, int start, int end, string speaker = "M") =>
        Data.Object(new { id, text, start, end, speaker, startSample = start * 1600, endSample = end * 1600 });

    static JsonObject Shot(string id, int start, int end, int subtitles = 1000, params string[] visible) =>
        Data.Object(new { id, start, end, subtitles, visible });

    internal static float[] Speech(params double[] spans)
    {
        int[] counts = spans.Select(s => (int)Math.Round(48000 * s)).ToArray();
        float[] samples = new float[counts.Sum()];
        int start = 0;
        for (int i = 0; i < counts.Length; i++)
        {
            if (i % 2 == 0)
                for (int j = 0; j < counts[i]; j++)
                    samples[start + j] = (float)(.3 * Math.Sin(2 * Math.PI * 180 * j / 48000));
            start += counts[i];
        }
        return samples;
    }

    JsonArray Compose(JsonObject? chosen = null) =>
        Subtitles.Compose(events, shots, shots[^1].Obj().I("end"), chosen ?? new(), _ => sample);

    [Given("speech too long to fit one caption")]
    public void LongLine()
    {
        events = [Event("ask", Long, 10, 100)];
        shots = [Shot("one", 0, 120)];
        sample = Speech(1.2, .32, 1.4);
        Assert.False(Subtitles.Fits(Long));
    }

    [When("the words are split automatically or by the filmmaker")]
    public void Split()
    {
        cues = Compose();
        own = Compose(new() { ["ask"] = new JsonArray("You two are the only guys", "in a strip club looking at me.") });
    }

    [Then("each part fits at most two lines")]
    public void Fits()
    {
        Assert.True(cues.Count > 1);
        Assert.Equal(2, own.Count);
        foreach (var c in cues.Concat(own))
        {
            var rows = c.Obj().S("text").Split('\n');
            Assert.InRange(rows.Length, 1, 2);
            Assert.All(rows, row => Assert.InRange(Subtitles.TextWidth(row), 1, Subtitles.Measure));
        }
    }

    [Then("joining the words reproduces the script in order")]
    public void Joins()
    {
        foreach (var list in new[] { cues, own })
            Assert.Equal(Long, string.Join(' ', list.Select(c => c.Obj().S("text").Replace('\n', ' '))));
    }

    [Then("a changed word or an unbreakable word too wide to draw is refused")]
    public void RefuseRewrite()
    {
        Assert.Contains("together they must read", Assert.Throws<Failure>(() =>
            Compose(new() { ["ask"] = new JsonArray(Long.Replace("guys", "men")) })).Message);
        Assert.Contains("too long for one subtitle line", Assert.Throws<Failure>(() => Subtitles.Pieces(new string('A', 40))).Message);
        Assert.Contains("no spoken line is called asks", Assert.Throws<Failure>(() => Compose(new() { ["asks"] = new JsonArray() })).Message);
        Assert.Contains("list the texts", Assert.Throws<Failure>(() => Compose(new() { ["ask"] = "one" })).Message);
        Assert.Contains("list the texts", Assert.Throws<Failure>(() => Compose(new() { ["ask"] = new JsonArray() })).Message);
    }

    [Given("^a caption containing (a hyphen within a word|a supported accent|an em dash|a standalone hyphen|a missing glyph)$")]
    public void Punctuation(string example)
    {
        text = example switch
        {
            "a hyphen within a word" => "Ten push-ups.",
            "a supported accent" => "¿Dónde está “Chloë”? Ça va…",
            "an em dash" => "No plans — today.",
            "a standalone hyphen" => "No plans - today.",
            _ => "Meatball 🐈"
        };
        events = [Event("a", text, 0, 60)];
        shots = [Shot("one", 0, 90)];
        sample = Speech(.7, .4, .7);
    }

    [When("the layout is prepared")]
    public void Prepare() => error = Record.Exception(() => { cues = Compose(); });

    [Then("^the caption is (accepted|refused)$")]
    public void Accept(string result)
    {
        if (result == "accepted")
        {
            Assert.Null(error);
            Assert.Equal(text, string.Join(' ', cues.Select(c => c.Obj().S("text").Replace('\n', ' '))));
        }
        else
        {
            string reason = text.Contains("🐈") ? "font cannot draw 🐈" : "take out the dash";
            Assert.Contains(reason, Assert.IsType<Failure>(error).Message);
        }
    }

    [Given("{string} is spoken in frames {int} through {int} of an uninterrupted shot")]
    public void Duck(string phrase, int start, int lastFrame)
    {
        events = [Event("short", phrase, start, lastFrame + 1)];
        shots = [Shot("one", 0, 300)];
    }

    [When("the next line and film end are far away")]
    public void PlentyOfTime() => cues = Compose();

    [Then("the caption stays until exclusive frame {int}")]
    public void Leaves(int frame) => Assert.Equal(frame, Assert.Single(cues).Obj().I("end"));

    [Then("any extension is bounded by the next non-overlapping line and the film end")]
    public void Bounded()
    {
        events.Add(Event("next", "Move!", 15, 33, "G"));
        shots = [Shot("one", 0, 36)];
        var pair = Compose();
        Assert.Equal(15, pair[0].Obj().I("end"));
        Assert.Equal(36, pair[1].Obj().I("end"));
    }

    [Given("different speakers hand over at the same sample inside frame {int}")]
    public void SameFrame(int f)
    {
        events = [Event("a", "Five thousand dollars.", 0, f + 1), Event("b", "Done.", f, 60, "G")];
        events[0]!["endSample"] = f * 1600 + 700;
        events[1]!["startSample"] = f * 1600 + 700;
    }

    [Given("different speakers intentionally speak over each other at frame {int}")]
    public void Interrupt(int f)
    {
        events = [Event("a", Question, 0, f + 10), Event("b", "He's following us.", f - 10, 90, "G")];
        events[1]!["overlap"] = true;
    }

    [When("their captions appear")]
    public void Appear()
    {
        shots = [Shot("one", 0, 200)];
        track = new(Compose(), shots);
    }

    [Then("frame {int} belongs to the incoming caption")]
    public void Incoming(int f)
    {
        Assert.Equal(f, track.Cues[0].End);
        Assert.Equal(f, track.Cues[1].Start);
        Assert.Equal("Done.", Assert.Single(track.At(f)).Text);
    }

    [Then("both captions show in separate boxes at frame {int}")]
    public void Separate(int f)
    {
        var active = track.At(f);
        Assert.Equal(2, active.Length);
        Assert.False(Subtitles.Touches(active[0].Box, active[1].Box));
        Assert.Equal(1000, active[0].Box.Bottom);
        Assert.Equal(active[0].Box.Top, active[1].Box.Bottom);
    }

    [Given("approved lines and shot-specific subtitle placement")]
    public void Approved()
    {
        events = [Event("a", "How much to take my old sofa downstairs?", 7, 60), Event("b", "Done.", 1790, 1800, "G")];
        shots = [Shot("high", 0, 100, 330), Shot("low", 100, 1800)];
        cues = Compose();
    }

    static void Folder(Action<string> test)
    {
        string dir = Directory.CreateDirectory(Path.Combine(Program.Home, ".build", "tmp", Path.GetRandomFileName())).FullName;
        try { test(dir); }
        finally { Directory.Delete(dir, true); }
    }

    [When("the subtitle file is read back and previews drawn")]
    public void Preview()
    {
        Folder(dir =>
        {
            string path = Path.Combine(dir, "candidate.srt");
            Files.Write(path, Subtitles.Write(cues));
            Files.Save(Path.Combine(dir, "shots.json"), new { shots });
            sidecar = File.ReadAllText(path);
            track = Subtitles.Load(dir);
            var checkedTimes = Subtitles.Check(path, events, 1800);
            Assert.Equal(2, checkedTimes.I("cues"));
            Assert.True(checkedTimes.N("maxErrorFrames") < .05);
            Assert.Equal(Files.Sha(path), checkedTimes.S("sha256"));
        });
        full = track.Burn(Enumerable.Repeat((byte)120, 720 * 1280 * 3).ToArray(), 720, 10);
        half = track.Burn(Enumerable.Repeat((byte)120, 360 * 640 * 3).ToArray(), 360, 10);
    }

    [Then("its words and frame boundaries agree with the prepared captions")]
    public void FileContents()
    {
        Assert.StartsWith("1\n00:00:00,233 --> ", sidecar);
        Assert.Contains("--> 00:01:00,000\nDone.\n", sidecar);
        Assert.Equal(cues.Count, track.Cues.Count);
        for (int i = 0; i < cues.Count; i++)
        {
            var c = cues[i].Obj();
            var visible = track.Cues[i];
            Assert.Equal((c.I("start"), c.I("end"), c.S("text")), (visible.Start, visible.End, visible.Text));
        }
        Assert.Equal(330, track.Cues[0].Box.Bottom);
        Assert.Equal(1000, track.Cues[1].Box.Bottom);
        foreach (var (from, to) in new[] { ("1\n00", "7\n00"), (",233", ",234"), (" --> ", " to "), ("Done.", "") })
            Assert.Throws<Failure>(() => Subtitles.Read(sidecar.Replace(from, to)));
    }

    [Then("the smaller picture has the corresponding layout")]
    public void Layout()
    {
        Assert.True(SubtitleTrack.Contrast(full, track.Cues[0]) > 220);
        double total = 0, max = 0;
        for (int y = 0; y < 640; y++)
            for (int x = 0; x < 360; x++)
                for (int c = 0; c < 3; c++)
                {
                    int i = (y * 2 * 720 + x * 2) * 3 + c, next = i + 720 * 3;
                    double pooled = (full[i] + full[i + 3] + full[next] + full[next + 3]) * .25;
                    double d = Math.Abs(pooled - half[(y * 360 + x) * 3 + c]);
                    max = Math.Max(max, d);
                    total += d;
                }
        Assert.True(max < 40 && total / half.Length < .3);
        Assert.Contains("divides 720", Assert.Throws<Failure>(() => track.Burn([], 270, 10)).Message);
    }

    [Then("a script mismatch fails the caption check")]
    public void Mismatch()
    {
        Folder(dir =>
        {
            string path = Path.Combine(dir, "candidate.srt");
            Files.Write(path, sidecar.Replace("sofa", "chair"));
            Assert.Contains("matches no approved line", Assert.Throws<Failure>(() => Subtitles.Check(path, events, 1800)).Message);
            var shifted = cues.DeepClone().AsArray();
            shifted[0]!["start"] = 9;
            Files.Write(path, Subtitles.Write(shifted));
            Assert.Contains("starts late", Assert.Throws<Failure>(() => Subtitles.Check(path, events, 1800)).Message);
            Files.Write(path, Subtitles.Write(new JsonArray(cues[0]!.DeepClone())));
            Assert.Contains("incomplete subtitle", Assert.Throws<Failure>(() => Subtitles.Check(path, events, 1800)).Message);
        });
    }

    static (Vec Left, Vec Right, Vec Mouth) Face(string actor, double lift = 0)
    {
        double y = (actor == "M" ? 1.34 : 1.62) + lift;
        return ((-.033, y + .07, .1), (.033, y + .07, .1), (0, y, .1));
    }

    SubtitleTrack FaceShot(int bottom, params string[] visible) =>
        new(cues, [Shot("s0", 0, 60, bottom, visible)]);

    [Given("a subtitle crosses the visible mouth of a measured actor")]
    public void Mouth()
    {
        lenses = Enumerable.Repeat(new CameraRow("s0", (0, 1.5, 1.2), (0, 1.5, 0), 34), 60).ToArray();
        cues = [Data.Object(new { start = 10, end = 40, text = "I don't think\nhe can hear me." })];
        track = FaceShot(1000, "M");
    }

    [Given("another height is free")]
    public void FreePosition() => Assert.Empty(FaceShot(330, "M").Covered(lenses, (actor, _) => Face(actor)));

    [When("placement is reviewed")]
    public void Review() => warnings = track.Covered(lenses, (actor, _) => Face(actor));

    [Then("the warning identifies the conflict and suggests a free height")]
    public void Warn()
    {
        var warning = Assert.Single(warnings).Obj();
        Assert.Equal("s0", warning.S("shot"));
        Assert.Equal("M", warning.S("actor"));
        Assert.Equal(10, warning.I("frame"));
        Assert.Equal("\"high\"", warning.S("place"));
        var pair = FaceShot(1000, "M", "G").Covered(lenses, (actor, _) => Face(actor));
        int selected = int.Parse(Assert.Single(pair).Obj().S("place"));
        Assert.Empty(FaceShot(selected, "M", "G").Covered(lenses, (actor, _) => Face(actor)));
        Assert.Equal("1020", Assert.Single(track.Covered(lenses, (actor, _) => Face(actor, .03))).Obj().S("place"));
    }

    [Then("the report makes no claim about hidden faces without landmarks")]
    public void UnsupportedFaces()
    {
        Assert.Empty(track.Covered(lenses, (actor, _) => Face(actor), new HashSet<string> { "s0" }));
        Assert.Empty(track.Covered(lenses, (_, _) => null));
        Assert.Empty(track.Covered(lenses, (_, _) => throw new Failure("Supply landmarks for custom faces")));
    }

    [Given("a subtitle with no adjoining text in its box")]
    public void BeforeAndAfter()
    {
        cues =
        [
            Data.Object(new { start = 4, end = 20, text = Question }),
            Data.Object(new { start = 20, end = 32, text = "No." }),
            Data.Object(new { start = 40, end = 64, text = "He's right\nbehind you, Marv." })
        ];
        shots = [Shot("s0", 0, 36), Shot("s1", 36, 72)];
        track = new(cues, shots);
        Assert.Empty(track.At(32));
        full = new byte[720 * 1280 * 3];
        for (int y = 0; y < 1280; y++)
            for (int x = 0; x < 720; x++)
            {
                int i = 3 * (y * 720 + x);
                full[i] = (byte)(x / 4 + 10);
                full[i + 1] = (byte)(y / 6);
                full[i + 2] = (byte)((x + y) / 9);
            }
    }

    [When("the decoded movie is screened")]
    public void Screen()
    {
        Folder(dir =>
        {
            string path = Path.Combine(dir, "captions.mp4");
            byte[] dark = Enumerable.Repeat((byte)3, full.Length).ToArray();
            var encoder = ProcessTool.Run("ffmpeg", ["-v", "error", "-nostdin", "-f", "rawvideo", "-pix_fmt", "rgb24",
                "-s", "720x1280", "-r", "30", "-i", "-", "-c:v", "libx264", "-threads", "1", "-filter_threads", "1",
                "-preset", "ultrafast", "-crf", "16", "-pix_fmt", "yuv420p", path],
                send: stream =>
                {
                    for (int f = 0; f < 72; f++) stream.Write(track.Burn(f < 36 ? full : dark, 720, f));
                });
            encoder.Require("ffmpeg");
            var info = ProcessTool.Info("ffmpeg", ["-v", "error", "-nostdin", "-threads", "1", "-filter_threads", "1",
                "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]);
            using var process = Process.Start(info)!;
            process.StandardInput.Close();
            var errors = process.StandardError.ReadToEndAsync();
            try
            {
                byte[] image = new byte[full.Length];
                for (int frame = 0; frame < 72; frame++)
                {
                    process.StandardOutput.BaseStream.ReadExactly(image);
                    track.Lettering(frame, image, report);
                    if (frame == 10) first = (byte[])image.Clone();
                    if (frame == 31) last = (byte[])image.Clone();
                }
                Assert.Equal(-1, process.StandardOutput.BaseStream.ReadByte());
                Assert.True(process.WaitForExit(30000));
                Assert.True(process.ExitCode == 0, errors.GetAwaiter().GetResult());
            }
            finally
            {
                if (!process.HasExited) { process.Kill(true); process.WaitForExit(); }
            }
        });
    }

    [Then("the expected lettering must be visible on every active frame")]
    public void Visible()
    {
        Assert.Equal([0, 1, 2], report.Keys.Order().ToArray());
        Assert.True(report.Values.Min() > SubtitleTrack.Written + 60);
    }

    [Then("missing or wrong lettering or text persisting onto the next frame fails screening")]
    public void DamagedFrames()
    {
        void Refuse(int frame, byte[] image, string why) =>
            Assert.Contains(why, Assert.Throws<Failure>(() => track.Lettering(frame, image, new Dictionary<int, double>())).Message);
        Refuse(10, full, "does not show the subtitle 'Can you still see him");
        Refuse(25, first, "does not show");
        Refuse(32, last, "is still in the movie");
    }
}
