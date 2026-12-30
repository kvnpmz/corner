using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Mixer
{
    static float[] Mono(ReadOnlySpan<float> stereo)
    {
        var x = new float[stereo.Length / 2];
        for (int i = 0; i < x.Length; i++) x[i] = .5f * (stereo[2*i] + stereo[2*i+1]);
        return x;
    }

    static double Correlation(double[] x, ReadOnlySpan<float> y)
    {
        Require(x.Length == y.Length, "correlation", "use matching samples");
        double xMean = 0, yMean = 0;
        for (int i = 0; i < x.Length; i++) { xMean += x[i]; yMean += y[i]; }
        xMean /= x.Length;
        yMean /= x.Length;
        double xx = 0, yy = 0, xy = 0;
        for (int i = 0; i < x.Length; i++)
        {
            double a = x[i] - xMean, b = y[i] - yMean;
            xx += a*a;
            yy += b*b;
            xy += a*b;
        }
        return Math.Clamp(xy / Math.Sqrt(xx*yy), -1, 1);
    }

    /// Longest quiet gap between active ten-millisecond blocks, including deliberate pauses.
    public static int InternalQuietMs(ReadOnlySpan<float> energy)
    {
        float max = 0;
        foreach (float level in energy) max = Math.Max(max, level);
        float threshold = max * (float)(.066 * .066);
        int previous = -1, longest = 0;
        for (int i = 0; i < energy.Length; i++)
        {
            if (energy[i] <= threshold) continue;
            if (previous >= 0) longest = Math.Max(longest, i-previous-1);
            previous = i;
        }
        return longest*10;
    }

    /// Measure each line of the decoded stereo track against its approved dry recording.
    public static JsonObject Measurements(float[] decoded, JsonArray events, Func<JsonObject, float[]> take)
    {
        Require(decoded.Length > 0 && decoded.Length % 2 == 0, "decoded", "supply a stereo track");
        var (spoken, pauses) = Levels(decoded, events, decoded.Length/2);
        var rows = new JsonArray();
        Span<float> last = stackalloc float[480];
        foreach (var e in events.Select(Data.Obj))
        {
            int start = e.I("startSample"), end = e.I("endSample");
            string id = e.S("id");
            var stereo = decoded.AsSpan(2*start, 2*(end-start));
            var y = Mono(stereo);
            var energy = new float[(y.Length + 479) / 480];
            for (int i = 0; i < energy.Length; i++)
            {
                var block = y.AsSpan(i * 480, Math.Min(480, y.Length-i*480));
                if (block.Length < 480)
                {
                    last.Clear();
                    block.CopyTo(last);
                    energy[i] = Dsp.SumSquares(last) / 480;
                }
                else energy[i] = Dsp.SumSquares(block) / 480;
            }
            float threshold = energy.Max() * .001f;
            int first = System.Array.FindIndex(energy, v => v > threshold);
            int stop = System.Array.FindLastIndex(energy, v => v > threshold);
            Require(first >= 0, id, "missing decoded line");
            var source = Sound.Speech(SoundClip.From(take(e), 1, Sound.Finished(e.S("path"))));
            double correlation = Correlation(source.Samples, y);
            Require(double.IsFinite(correlation), id, "invalid take correlation");
            double peak = 0;
            foreach (float value in stereo) peak = Math.Max(peak, Math.Abs(value));
            rows.Add(Object(new
            {
                id, speaker = e["speaker"]?.Str(), text = e.S("text"), direction = e.S("direction"),
                startSample = start, endSample = end, internalQuietMs = InternalQuietMs(energy),
                db = Db(stereo), correlation, peak, attack_ms = first*10, release_ms = (energy.Length-1-stop)*10
            }));
        }
        int span = Math.Min(decoded.Length, 32000);
        return new JsonObject
        {
            ["lines"] = rows, ["spoken"] = spoken, ["pauses"] = pauses,
            ["opening"] = Db(decoded.AsSpan(0, span)), ["tail"] = Db(decoded.AsSpan(decoded.Length-span))
        };
    }

    /// Hear the whole track and each line, retrying only mismatches with silence at both ends.
    public static void Transcribe(JsonObject report, float[] decoded, Recognition recognition, bool fresh = false)
    {
        var rows = report.A("lines").Select(Data.Obj).ToArray();
        var mono = Mono(decoded);
        float[] Clip(JsonObject row, int padding = 0) =>
            Recognition.Quantize(mono[row.I("startSample")..row.I("endSample")], pad: padding);
        var clips = new List<float[]>();
        if (rows.Length > 0) clips.Add(Recognition.Quantize(mono));
        foreach (var row in rows) clips.Add(Clip(row));
        var heard = recognition.Batch(clips, fresh);
        Require(heard.Length == clips.Count, "movie", "incomplete transcription");
        var retry = new List<JsonObject>();
        for (int i = 0; i < rows.Length; i++)
        {
            var row = rows[i];
            string text = heard[i+1].Text;
            row["heard"] = text;
            row["wordsMatch"] = SpeechCheck.Match(text, row.S("text"));
            if (!row.B("wordsMatch")) retry.Add(row);
        }
        if (retry.Count > 0)
        {
            var padded = recognition.Batch(retry.Select(row => Clip(row, 9600)).ToArray(), fresh);
            Require(padded.Length == retry.Count, "movie", "incomplete padded transcription");
            for (int i = 0; i < retry.Count; i++)
            {
                var row = retry[i];
                string text = padded[i].Text;
                row["padded"] = text;
                row["paddedMatch"] = SpeechCheck.Match(text, row.S("text"));
                row["wordsMatch"] = SpeechCheck.Accepted(row.S("text"), row.S("heard"), text);
            }
        }
        string transcript = heard.Length == 0 ? "" : heard[0].Text;
        report["transcript"] = transcript;
        report["wordsMatch"] = SpeechCheck.Match(transcript, string.Join(" ", rows.Select(row => row.S("text"))));
        report["inspect"] = Data.Array(rows.Where(row => !row.B("wordsMatch") || row.N("correlation") < .90).Select(row => row.S("id")));
    }

    /// Check the actual movie independently from the pre-render probe and publish its audio review.
    public static (JsonObject Report, float[] Decoded) Review(Context ctx, ScenePlan plan, FilmLua lua, string movie,
        Recognition recognition, bool fresh = false, string? destination = null)
    {
        string digest = Files.Sha(movie);
        var x = Decode(movie, checked(plan.Frames * Sound.Spf));
        var report = Measurements(x, plan.Events, e => Voicebank.Samples(ctx, e));
        Transcribe(report, x, recognition, fresh);
        report["sha256"] = digest;
        lua.Bind("when", values => Directions.When(plan, values[0]));
        var rules = Rules(lua);
        if (rules.ContainsKey("isolated_until"))
        {
            var layers = Verify(Files.Inside(ctx.Out, "audio"), plan, lua);
            report["isolated"] = Isolated(plan.Events, layers, rules, x);
        }
        var problem = Separation(report["spoken"]?.Num(), report["pauses"]?.Num(), rules.N("min_separation_db", 10));
        Require(problem.Length == 0, movie, problem);
        Require(digest == Files.Sha(movie), movie, "movie changed during the audio check");
        string folder = Files.Inside(ctx.Root, destination ?? Path.Combine(ctx.Out, "checks"));
        Directed.Publish(folder, new Dictionary<string, byte[]> { ["audio-review.json"] = Directed.Encode(report) });
        return (report, x);
    }
}
