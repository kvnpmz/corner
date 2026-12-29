using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

/// A film's sample clock and the four layers built on it.
public sealed partial class MixSession
{
    public ScenePlan Plan { get; }
    public JsonArray Events => Plan.Events;
    public int Samples { get; }
    public Dictionary<string, float[]> Stems { get; }
    readonly Dictionary<string, int> starts;
    readonly Func<string, float[]> read;

    public MixSession(ScenePlan plan, Func<string, float[]> read)
    {
        Plan = plan;
        this.read = read;
        Samples = checked(plan.Frames * Sound.Spf);
        Stems = Mixer.Stems.ToDictionary(k => k, _ => new float[checked(Samples*2)], StringComparer.Ordinal);
        starts = Events.Select(Data.Obj).ToDictionary(e => e.S("id"), e => e["startSample"].Int(), StringComparer.Ordinal);
    }

    public float[] Raw(string name) => read(name);

    public int Frame(JsonNode? at) => Directions.When(Plan, at);

    /// Place a clip at a frame, named instant or line, shifted by an optional number of samples.
    public void Add(string stem, SoundClip x, JsonObject options)
    {
        Fields(options, "line frame offset db pan fade", stem);
        Require(Stems.TryGetValue(stem, out var buffer), stem, "choose one of the four layers");
        var frame = options["frame"];
        string? line = options["line"]?.Str();
        Require(line == null || !frame.IsString(), stem, "a named frame already counts from the start of the film, omit line");
        Require(line == null || starts.ContainsKey(line), stem, $"unknown line {line}");
        int first = line == null ? 0 : starts[line];
        int start = checked(first + (frame == null ? 0 : Frame(frame)) * Sound.Spf + options.I("offset"));
        Sound.Add(buffer, x, start, options["db"].Num(), options.N("pan"), options.N("fade", .01));
    }

    /// Put the processed line back on the original take's sample clock.
    public void Dialogue(JsonObject e, SoundClip x, JsonObject? levels = null)
    {
        Require(x.Length == e.I("samples"), e.S("id"), "preserve the take clock");
        var args = new JsonObject { ["db"] = -18d, ["pan"] = 0d, ["fade"] = .002 };
        if (levels != null)
        {
            Fields(levels, "db pan fade", e.S("id"));
            args = args.Merge(levels);
        }
        args["line"] = e.S("id");
        Add("dialogue", x, args);
    }

    public (int First, int Last) Span(string name, JsonNode? at, JsonNode? until)
    {
        int first = at == null ? 0 : Frame(at), last = until == null ? Plan.Frames : Frame(until);
        Require(first >= 0 && first < Plan.Frames, name, "start inside the film");
        Require(first < last && last <= Plan.Frames, name, "end after the start and inside the film");
        return (first, last);
    }

    /// Place a seeded house effect from a frame, cue, moment or word.
    public void Fx(string name, JsonObject options)
    {
        Fields(options, "at until seconds db pan seed fade", name);
        Require(Sound.Effects.TryGetValue(name, out var effect), name, $"choose {string.Join(", ", Sound.Effects.Keys)}");
        var (first, last) = Span(name, options["at"], options["until"]);
        Require(options["seconds"] == null || options["until"] == null, name, "give seconds or until, not both");
        double length = options["seconds"]?.Num() ??
            (options["until"] == null ? effect.Duration : null) ?? (double)(last-first) / Sound.Fps;
        var rng = new Rng(options.I("seed", first));
        var x = Sound.Effect(name, length, rng);
        Sound.Add(Stems[effect.Stem], x, first * Sound.Spf, options["db"].Num(), options.N("pan"), options.N("fade", effect.Fade));
    }

    /// Keep a track's position as it changes perspective and dips under dialogue.
    public void Radio(string song, JsonObject options)
    {
        Fields(options, "at until start db heard then under pan fade", song);
        var (first, last) = Span("radio", options["at"], options["until"]);
        int begin = checked((int)Math.Round(options.N("start") * Sound.Rate)), count = (last-first)*Sound.Spf;
        var recording = read(song);
        Require(begin >= 0 && begin <= recording.Length - count, song, "the song is too short, come in earlier or give until");
        var x = new double[count];
        for (int i = 0; i < count; i++) x[i] = recording[begin+i];
        Views("music", x, first, options, true);
    }

    /// Start the car with optional ignition, departure and changes of perspective.
    public void Engine(JsonObject options)
    {
        Fields(options, "at until key leave db heard then under pan seed fade", "engine");
        Require(options["at"] != null, "engine", "give the time when the motor catches");
        var (first, last) = Span("engine", options["at"], options["until"]);
        var rng = new Rng(options.I("seed", first));
        if (options["key"] != null)
        {
            int turn = Span("engine", options["key"], first).First;
            var starter = Sound.Starter((first-turn)*Sound.Spf + 3840, rng);
            Sound.Add(Stems["foley"], new(starter), turn*Sound.Spf, options.N("db", -27)-3, options.N("pan"), .019);
        }
        double? leave = options["leave"] == null ? null :
            (double)(Span("engine", options["leave"], last).First - first) / Sound.Fps;
        var x = Sound.Motor((last-first)*Sound.Spf, rng, leave);
        Views("foley", x, first, options, false);
    }

    readonly record struct View(int At, string Heard, double Db, int Over);

    void Views(string stem, double[] x, int first, JsonObject options, bool radio)
    {
        double under = options.N("under", radio ? .6 : 1);
        Require(under is >= 0 and <= 1, stem, "under is a share of the sound from 0 to 1");
        var views = new List<View> { new(0, options.S("heard", radio ? "near" : "full"), options.N("db", radio ? -33 : -27), 96) };
        foreach (var row in options.A("then").Select(Data.Arr))
        {
            Require(row.Count is 3 or 4, stem, "give each change a time, perspective, level and optional duration in frames");
            var at = checked((Frame(row[0]) - first)*Sound.Spf);
            int over = row.Count == 4 ? checked(row[3].Int()*Sound.Spf) : 0;
            views.Add(new View(at, row[1].Str(), row[2].Num(), over == 0 ? 96 : over));
        }
        var output = new double[x.Length];
        for (int i = 0; i < views.Count; i++)
        {
            var (a, heard, db, edge) = views[i];
            int b = i+1 < views.Count ? views[i+1].At : x.Length;
            int fade = i+1 < views.Count ? views[i+1].Over : 0;
            Require(a >= 0 && a < b && b <= x.Length && edge > 0 && edge <= b-a && fade >= 0,
                stem, "list the changes in order, each finished before the next and inside the sound");
            var y = Sound.Heard(x, heard);
            double power = Math.Pow(10, db/20), std = Math.Max(1e-7, Dsp.Std(y.AsSpan(a, b-a)));
            int stop = b + Math.Min(fade, x.Length - b);
            for (int j = a; j < stop; j++)
            {
                double value = y[j] * power / std;
                if (i > 0 && j < a+edge) value *= (double)(j-a) / edge;
                if (j >= b) value *= 1 - (double)(j-b) / fade;
                output[j] += value;
            }
        }
        if (under < 1)
        {
            var dip = new double[x.Length];
            System.Array.Fill(dip, 1);
            foreach (var line in Events.Select(Data.Obj))
            {
                int a = line.I("startSample") - first*Sound.Spf, b = line.I("endSample") - first*Sound.Spf;
                int from = a - 7*Sound.Spf, until = b + 12*Sound.Spf;
                int stop = Math.Min(x.Length, until);
                for (int j = Math.Max(0, from); j < stop; j++)
                {
                    double gain = j < a ? 1 + (j-from) * ((under-1) / (a-from))
                        : j < b ? under : under + (j-b) * ((1-under) / (until-b));
                    dip[j] = Math.Min(dip[j], gain);
                }
            }
            for (int i = 0; i < x.Length; i++) output[i] *= dip[i];
        }
        double level = 20 * Math.Log10(Math.Max(1e-7, Dsp.Rms(output)));
        Sound.Add(Stems[stem], new(output), first*Sound.Spf, level, options.N("pan", radio ? -.1 : 0), options.N("fade", .02));
    }
}
