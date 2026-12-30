using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Screening
{
    readonly record struct Trace(int Frame, double Talk, double Volume, int Dark);

    static double? Correlation(double[] a, double[] b)
    {
        if (a.Length < 2 || a.Min() == a.Max() || b.Min() == b.Max()) return null;
        double x = a.Average(), y = b.Average();
        double xx = 0, yy = 0, xy = 0;
        for (int i = 0; i < a.Length; i++)
        {
            double u = a[i]-x, v = b[i]-y;
            xx += u*u;
            yy += v*v;
            xy += u*v;
        }
        return Math.Clamp(xy/Math.Sqrt(xx*yy),-1,1);
    }

    static double[] Rms(float[] audio, int frames)
    {
        Require(audio.Length == (long)frames*3200,"audio","use one stereo pair for each 48 kHz sample");
        var rms = new double[frames];
        for (int f = 0, i = 0; f < frames; f++)
        {
            double energy = 0;
            for (int j = 0; j < 1600; j++, i += 2)
            {
                double v = (audio[i]+audio[i+1])*.5f;
                energy += v*v;
            }
            rms[f] = Math.Sqrt(energy/1600);
        }
        return rms;
    }

    static JsonObject SpeechReport(Play play, Mouths speech, Dictionary<string,List<Trace>> traces)
    {
        var lines = new JsonObject();
        bool custom = Eyes.Custom(play,"check_mouth");
        foreach (string key in speech.Measured())
        {
            var rows = traces[key];
            var opening = rows.Select(row => row.Talk).ToArray();
            var volume = rows.Select(row => row.Volume).ToArray();
            var area = rows.Select(row => (double)row.Dark).ToArray();
            if (custom)
            {
                var frames = rows.Select(row => row.Frame).ToArray();
                var answer = play.Staging.Call("checks","check_mouth",key,Node(frames),Node(opening),Node(volume),Node(area));
                if (answer.IsString()) throw new Failure($"{key}: {answer.Str()}");
                if (answer != null) Require(answer.Bool(),key,"check visible jaw and mouth pixels");
            }
            else
            {
                speech.CheckLength(key);
                Require(opening.Max()-opening.Min() > .1 && area.Max()-area.Min() > 5,key,"check visible jaw and mouth pixels");
            }
            lines[key] = Object(new
            {
                samples = rows.Count, jawVsDarkPixels = Correlation(opening,area), jawVsAudio = Correlation(opening,volume)
            });
        }
        var measurements = traces.ToDictionary(p => p.Key,p => p.Value.Select(r => new object[] {r.Frame,r.Talk,r.Volume,r.Dark}));
        return Object(new { lines, measurements, hidden = play.Checks.O("hidden"), covered = speech.Covered().Order(StringComparer.Ordinal),
            columns = new[] {"frame","talk","decodedRMS","darkPixels"} });
    }

    static JsonObject EyesReport(Play play, Dictionary<string,List<EyeSample>> samples, HashSet<string> behind,
        Dictionary<string,string> watched)
    {
        behind.RemoveWhere(key => samples.TryGetValue(key,out var rows) && rows.Count(r => r.Blink < .15) >= 6);
        var shots = Eyes.Stats(play,samples.Where(p => !behind.Contains(p.Key)).ToDictionary());
        var measurements = samples.ToDictionary(p => p.Key,p => p.Value.Select(r =>
            new object[] {r.Frame,r.Blink,r.Red,r.Blue,r.Contrast,r.Left,r.Right}));
        var hidden = play.Checks.O("hidden");
        var unwatched = play.Shots.Where(s => s.A("visible").Count > 0 && !hidden.ContainsKey(s.S("id")) && !watched.ContainsKey(s.S("id")))
            .ToDictionary(s => s.S("id"),s => s.A("visible"));
        return Object(new {shots,measurements,covered = behind.Order(StringComparer.Ordinal),watched,unwatched});
    }
}
