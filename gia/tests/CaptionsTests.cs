using System.IO.Compression;
using System.Text.Json.Nodes;
using Xunit.Abstractions;

namespace Gia.Tests;

public sealed class CaptionsTests(ITestOutputHelper output)
{
    [Fact]
    public void TightCutsAndNaturalReadingTimeChooseTheEnd()
    {
        const string question = "Can you still see him?";
        Assert.Equal(37, Subtitles.Finish(0, 20, question, [], 300));
        Assert.Equal(68, Subtitles.Finish(0, 60, question, [], 300));
        foreach (var (cut, end) in new[] { (60, 60), (66, 66), (70, 70), (71, 68), (55, 68), (59, 71) })
            Assert.Equal(end, Subtitles.Finish(0, 60, question, [cut], 300));
    }

    [Fact]
    public void FullWidthLettersAndPunctuationAgreeWithTheReleaseFont()
    {
        Assert.Equal(426.4375, Subtitles.TextWidth("I'll water your plant."));
        Assert.Equal(648.734375, Subtitles.TextWidth("¿Dónde está “Chloë”? Ça va…"));
        Assert.Equal(["Done.", "Five thousand dollars."], Subtitles.Lines(["Done.", "Five", "thousand", "dollars."])!);
        Assert.Equal(330, Subtitles.Place("high", "shot"));
        Assert.Equal(1000, Subtitles.Place("low", "shot"));
        foreach (var value in new JsonNode?[] { "middle", 239, 1041, 500d, true, null, new JsonArray(900) })
            Assert.Throws<Failure>(() => Subtitles.Place(value, "shot"));
        if (Environment.GetEnvironmentVariable("GIA_EXTENDED_VECTORS") == "1") Compare();
    }

    [Fact]
    public void PauseTimingSeparatesBreathsFromConsonantsAndLearnsFromTheLastBreak()
    {
        string[] phrases = ["We're secret agents, Gus.", "It's a cover."];
        var start = Subtitles.Starts(CaptionsSteps.Speech(.9, .4, .03, .1, .4), phrases);
        var breath = Subtitles.Starts(CaptionsSteps.Speech(.9, .2, .03, .2, .5), phrases);
        Assert.Equal(1.3, start[1].At);
        Assert.Equal(1.33, breath[1].At);
        var spread = Subtitles.Starts(CaptionsSteps.Speech(.9, .35, .3, .25, .9),
            ["Marv.", "Tip her.", "That drop just got us the key card."]);
        Assert.Equal([0d, 1.25, 1.8], spread.Select(p => p.At).ToArray());
        Assert.Throws<Failure>(() => Subtitles.Starts(new float[960], phrases));
        foreach (var (gap, count) in new[] { (.6, 2), (.1, 1) })
        {
            var wave = CaptionsSteps.Speech(1, gap, .6);
            var line = Data.Object(new { id = "joke", text = "I was only joking. I wasn't.", start = 0,
                end = wave.Length / 1600, startSample = 0, endSample = wave.Length });
            var cues = Subtitles.Compose([line], [], 120, new(), _ => wave);
            Assert.Equal(count, cues.Count);
            if (count == 2)
            {
                Assert.Equal(48, cues[1].Obj().I("start"));
                Assert.Equal("I wasn't.", cues[1].Obj().S("text"));
            }
        }
    }

    [Fact]
    public void TheMaskCoversAllChangedPixelsAndBurningLeavesTheSourceUntouched()
    {
        JsonArray cues = [Data.Object(new { start = 10, end = 40, text = "Can you still see him?" })];
        JsonArray board = [Data.Object(new { id = "one", start = 0, end = 100 })];
        var track = new SubtitleTrack(cues, board);
        var original = Enumerable.Repeat((byte)105, 720 * 1280 * 3).ToArray();
        var expected = (byte[])original.Clone();
        byte[] copy = track.Burn(original, 720, 10);
        Assert.Same(original, track.Burn(original, 720, 9));
        Assert.Same(original, track.Burn(original, 720, 40));
        Assert.True(expected.AsSpan().SequenceEqual(original));
        track.BurnInto(expected, 720, 10);
        Assert.True(expected.AsSpan().SequenceEqual(copy));
        var cue = Assert.Single(track.Cues);
        var mask = track.Hidden(10, 320, 180);
        Assert.True(track.Covers(10, cue.Box));
        Assert.False(track.Covers(9, cue.Box));
        Assert.True(SubtitleTrack.Contrast(copy, cue) > 220);
        Assert.Equal(0, SubtitleTrack.Contrast(original, cue));
        for (int i = 0; i < 720 * 1280; i++)
            if (!copy.AsSpan(3 * i, 3).SequenceEqual(original.AsSpan(3 * i, 3)))
                Assert.True(mask[i / (720 * 4) * 180 + (i % 720) / 4]);
    }

    [Fact]
    public void EmptyDialogueAndOverlappingPartialLinesHaveAPlaybackReceipt()
    {
        Assert.Equal("", Subtitles.Write([]));
        Assert.Empty(Subtitles.Read(""));
        string folder = Directory.CreateDirectory(Path.Combine(Program.Home, ".build", "tmp", Path.GetRandomFileName())).FullName;
        try
        {
            string path = Path.Combine(folder, "candidate.srt");
            Files.Write(path, "");
            Assert.Equal(0, Subtitles.Check(path, [], 90).I("cues"));
            JsonArray lines = [Data.Object(new { id = "a", text = "I was only joking. I wasn't.", start = 0, end = 66 }),
                Data.Object(new { id = "b", text = "Okay.", start = 40, end = 80 })];
            JsonArray cues = [Data.Object(new { start = 0, end = 48, text = "I was only joking." }),
                Data.Object(new { start = 40, end = 88, text = "Okay." }),
                Data.Object(new { start = 48, end = 74, text = "I wasn't." })];
            Files.Write(path, Subtitles.Write(cues));
            Assert.Equal(3, Subtitles.Check(path, lines, 100).I("cues"));
            Assert.Contains("incomplete", Assert.Throws<Failure>(() => Subtitles.Check(path, lines, 80)).Message);
            cues[^1]!["end"] = 60;
            Files.Write(path, Subtitles.Write(cues));
            Assert.Contains("incomplete", Assert.Throws<Failure>(() => Subtitles.Check(path, lines, 100)).Message);
        }
        finally { Directory.Delete(folder, true); }
    }

    void Compare()
    {
        string golden = Path.Combine(Program.Home, ".golden", "Captions");
        int lines = 0, cues = 0, sidecars = 0;
        long bytes = 0, different = 0;
        int worst = 0;
        void CheckPixels(BinaryReader reader, byte[] data)
        {
            byte[] expected = reader.ReadBytes(data.Length);
            Assert.Equal(data.Length, expected.Length);
            bytes += data.Length;
            if (data.AsSpan().SequenceEqual(expected)) return;
            for (int j = 0; j < data.Length; j++)
                if (data[j] != expected[j])
                {
                    different++;
                    worst = Math.Max(worst, Math.Abs(data[j] - expected[j]));
                }
        }
        for (int part = 18; part <= 56; part++)
        {
            string archive = $"/workspace/archive/corner/part{part}";
            var events = Files.Load(Path.Combine(archive, "performance.json")).Arr();
            var board = Files.Load(Path.Combine(archive, "shots.json")).Obj();
            var chosen = Files.Load(Path.Combine(archive, "cues.json")).Obj().O("subtitles");
            var actual = Subtitles.Compose(events, board.A("shots"), board.I("frames"), chosen, e => WordsTests.Samples(part, e));
            string current = Subtitles.Write(actual);
            string srt = part < 26 ? Subtitles.SampleSidecar(events) : current;
            Assert.Equal(File.ReadAllText(Path.Combine(archive, "candidate.srt")), srt);
            Assert.Equal(current, Subtitles.Write(Subtitles.Read(current)));
            var reference = Files.Load(Path.Combine(golden, $"{part}.json")).Obj().A("cues");
            Assert.Equal(reference.Count, actual.Count);
            var track = new SubtitleTrack(actual, board.A("shots"));
            using var reader = new BinaryReader(new GZipStream(File.OpenRead(Path.Combine(golden, $"{part}.bin.gz")), CompressionMode.Decompress));
            for (int i = 0; i < reference.Count; i++)
            {
                foreach (string field in new[] { "line", "text", "start", "end" })
                    Assert.True(JsonNode.DeepEquals(reference[i]![field], actual[i]![field]), $"Part {part} cue {i} {field}");
                var cue = track.Cues[i];
                Assert.Equal(cue.Shot, reference[i].Obj().S("shot"));
                Assert.Equal(reference[i].Obj().A("box").Select(Data.Int).ToArray(), cue.Box.Bounds);
                foreach (int shrink in new[] { 1, 2, 4 })
                {
                    var plate = Subtitles.Plate(cue.Text, shrink);
                    Assert.Equal(reader.ReadInt32(), plate.Width);
                    Assert.Equal(reader.ReadInt32(), plate.Height);
                    CheckPixels(reader, plate.Colour);
                    CheckPixels(reader, plate.Opacity);
                }
            }
            Assert.Equal(-1, reader.BaseStream.ReadByte());
            lines += events.Count;
            cues += actual.Count;
            sidecars += part < 26 ? events.Count : actual.Count;
            output.WriteLine($"Through Part {part}, {bytes} values, {different} different, maximum {worst}");
        }
        Assert.Equal(808, lines);
        Assert.Equal(1092, cues);
        Assert.Equal(1075, sidecars);
        Assert.Equal(0, different);
        output.WriteLine($"{lines} takes, {cues} modern cues, {sidecars} cues in the 39 original sidecars");
    }
}
