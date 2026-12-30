using System.Runtime.InteropServices;
using System.Text.Json.Nodes;
using Xunit.Abstractions;

namespace Gia.Tests;

public sealed class WordsTests(ITestOutputHelper output)
{
    internal static float[] Samples(int part, JsonObject line)
    {
        string path = Path.Combine(Program.Home, ".golden", "Articulation", "decoded", line.S("sha256") + ".f32");
        var raw = MemoryMarshal.Cast<byte, float>(File.ReadAllBytes(path).AsSpan());
        var samples = Sound.Trim(raw, part < 26 ? SpeechTrim.Core : SpeechTrim.Standard);
        Assert.Equal(line.I("samples"), samples.Length);
        return samples;
    }

    [Fact]
    public void OverlappingRunsChooseTheEarliestEqualMatchAndUnheardWordsFollowSyllables()
    {
        var heard = new[] { new HeardWord("It", .2, .38), new HeardWord("is", .42, .7), new HeardWord("true", .91, 1.15) };
        Assert.Equal([0d, .2, .42, .91, .91], Words.Align("Yes, it is true indeed.", heard)!);
        Assert.Equal([.2, .42, .42, .42], Words.Align("It is it is", heard)!);
        Assert.Equal([.2, .42, .542, .91], Words.Align("It is probably true", heard)!);
        Assert.Null(Words.Align("Something else entirely", heard));
        Assert.Equal(["thats.1", "a", "40000", "thats.2"], Words.Names("That's a 40,000. That’s."));
        if (Environment.GetEnvironmentVariable("GIA_EXTENDED_VECTORS") == "1") Compare();
    }

    void Compare()
    {
        int lines = 0, counts = 0;
        for (int part = 18; part <= 56; part++)
        {
            var events = Files.Load($"/workspace/archive/corner/part{part}/performance.json").Arr();
            var expected = Files.Load(Path.Combine(Program.Home, ".golden", "Captions", $"{part}.json")).Obj().A("times");
            Assert.Equal(events.Count, expected.Count);
            for (int i = 0; i < expected.Count; i++)
            {
                var line = events[i].Obj();
                var test = expected[i].Obj();
                string text = line.S("text");
                Assert.Equal(line.S("id"), test.S("id"));
                var x = Samples(part, line);
                var estimated = Words.Estimate(x, text);
                Assert.Equal(test.A("estimate").Doubles(), estimated);
                var heard = test.A("heard").Select(h => new HeardWord(h![0].Str(), h[1].Num(), h[1].Num())).ToArray();
                var aligned = Words.Align(text, heard);
                Assert.Equal(test["align"]?.Doubles(), aligned);
                if (aligned != null) Assert.Equal(test.A("settle").Doubles(), Words.Settle(x, text, aligned));
                counts += estimated.Length + 2 * (aligned?.Length ?? 0);
                lines++;
            }
        }
        Assert.Equal(808, lines);
        output.WriteLine($"{counts} word times in {lines} takes");
    }
}
