using System.Text;
using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public sealed partial class Life
{
    readonly ScenePlan plan;
    readonly Dictionary<string, double[][]> tracks;
    readonly Dictionary<string, int> slots;
    readonly Dictionary<string, string[]> looks = [];
    readonly Dictionary<string, double[]> tilts = [], calm = [];
    readonly Dictionary<string, JsonObject> idles = [];
    readonly Dictionary<string, int[]> typedBlinks = [];
    readonly Dictionary<string, double[][]> plain = [];
    readonly Dictionary<(string, int, int), Vec[]> places = [];
    readonly int frames;
    readonly JsonObject[] shots;
    readonly Crew crew;

    public Life(ScenePlan plan, Animation animation, Dictionary<string, double[][]> art, Crew crew)
    {
        this.plan = plan;
        this.crew = crew;
        tracks = animation.Actors;
        slots = animation.Slots;
        frames = plan.Frames;
        shots = plan.Board.A("shots").Select(Data.Obj).ToArray();
        foreach (var (key, track) in tracks)
        {
            var mine = plan.Beats.Where(p => p.Value.Obj().S("actor") == key).Select(p => p.Key).ToArray();
            var glances = mine.Where(k => plan.Specs.O(k).ContainsKey("look")).ToArray();
            if (glances.Length > 0) looks[key] = glances;
            var feels = mine.Where(k => plan.Specs.O(k).ContainsKey("feel")).ToArray();
            var profile = plan.Setup.Actors.O(key);
            if (glances.Length == 0 && feels.Length == 0 && !profile.ContainsKey("idle")) continue;
            var missing = Acting.Columns.Except(slots.Keys).ToArray();
            Require(missing.Length == 0, key, "looks, moods and idles need the standard columns, add " + string.Join(", ", missing));
            int[] Typed(string kind) => mine.Where(k => plan.Beats.O(k).S("action") == kind).Select(k => plan.Beats.O(k).I("peak")).ToArray();
            typedBlinks[key] = Typed("blink");
            plain[key] = track.Select(v => (double[])v.Clone()).ToArray();
            if (feels.Length > 0) Moods(key, track, feels);
            if (profile.ContainsKey("idle"))
            {
                var style = idles[key] = Acting.Idle(profile["idle"], key, plan.Setup);
                var amount = calm[key] = Liveliness(key, feels);
                Alive(track, key, style, art[key], amount, Typed("nod"));
            }
        }
    }

    public void Finish()
    {
        var turns = looks.Count == 0 ? new Dictionary<string, List<(int At, double Angle)>>() : Eyelines();
        foreach (var (key, amount) in tilts) Tilt(tracks[key], amount);
        foreach (var (key, style) in idles)
        {
            var values = Blinks(key, style, typedBlinks[key], turns.GetValueOrDefault(key) ?? [], calm[key]);
            int index = slots["blink"];
            for (int f = 0; f < frames; f++) tracks[key][f][index] += values[f];
        }
    }

    IEnumerable<(JsonObject? Goal, int Start, int End)> Changes(string[] cues)
    {
        foreach (var (at, key, by) in Acting.Chain(cues, plan.Beats))
        {
            int over = plan.Specs.O(by).I("over");
            yield return (key == null ? null : plan.Specs.O(key), key == by ? at-over : at, key == by ? at : at+over);
        }
    }

    void Moods(string actor, double[][] track, string[] cues)
    {
        var names = cues.SelectMany(k => plan.Specs.O(k).O("feel").Keys()).Distinct().Order().ToArray();
        var state = names.ToDictionary(c => c, c => new double[frames]);
        foreach (var (spec, a, b) in Changes(cues))
            foreach (var (name, values) in state)
            {
                var target = spec?.O("feel").N(name) ?? 0;
                for (int f = 0; f < frames; f++) values[f] += Ramp(f, a, b) * (target - values[f]);
            }
        foreach (var (name, values) in state)
        {
            if (name == "tilt") { tilts[actor] = values; continue; }
            int col = slots[name];
            for (int f = 0; f < frames; f++) track[f][col] += values[f];
        }
    }

    double[] Liveliness(string actor, string[] cues)
    {
        var amount = Enumerable.Repeat(1d, frames).ToArray();
        foreach (var (spec, a, b) in Changes(cues))
        {
            double life = spec?.N("life", 1) ?? 1;
            for (int f = 0; f < frames; f++) amount[f] += Ramp(f, a, b) * (life - amount[f]);
        }
        var spans = new List<(int A, int B)>();
        foreach (var shot in shots)
        {
            if (shot["hold"] is not JsonObject hold || !shot["visible"].Strings().Contains(actor)) continue;
            int a = hold.I("start"), b = hold.I("end");
            if (spans.Count > 0 && spans[^1].B == a)
            {
                a = spans[^1].A;
                spans.RemoveAt(spans.Count - 1);
            }
            spans.Add((a, b));
        }
        foreach (var (a, b) in spans)
            for (int f = 0; f < frames; f++)
                amount[f] = Math.Min(amount[f], 1 - Ramp(f, a-1, a+7) + Ramp(f, b-7, b+1));
        return amount;
    }

    static uint Seed(string actor)
    {
        uint crc = uint.MaxValue;
        foreach (byte b in Encoding.UTF8.GetBytes(actor))
        {
            crc ^= b;
            for (var i = 0; i < 8; i++) crc = (crc >> 1) ^ ((crc & 1) == 1 ? 0xEDB88320u : 0);
        }
        return ~crc;
    }

    /// Find stressed syllables in decreasing order with separation between accents.
    public static IEnumerable<(int Frame, double Voice)> Stresses(double[][] art, int start, int end, int gap = 24)
    {
        int n = end-start;
        var voice = new double[Math.Max(n, 3)];
        double Jaw(int f) => f < 0 || f >= n ? 0 : art[f + start][0];
        for (int f = 0; f < voice.Length; f++)
        {
            int i = f - (n < 3 ? 1 : 0);
            voice[f] = .25 * Jaw(i-1) + .5 * Jaw(i) + .25 * Jaw(i+1);
        }
        var peaks = Enumerable.Range(1, voice.Length-2)
            .Where(i => voice[i-1] <= voice[i] && voice[i] > voice[i+1] && voice[i] > .55)
            .OrderByDescending(i => voice[i]);
        var kept = new List<int>();
        foreach (int i in peaks)
            if (kept.All(j => Math.Abs(i-j) >= gap))
            {
                kept.Add(i);
                yield return (start+i, voice[i]);
            }
    }

    void Alive(double[][] track, string actor, JsonObject style, double[][] art, double[] amount, int[] typed)
    {
        var rng = new Rng(Seed(actor));
        var phase = rng.Uniform(0, Math.Tau, 6);
        var period = style.N("period") * rng.Uniform(.94, 1.06);
        var lines = plan.Events.Select(Data.Obj).Where(e => e.S("speaker") == actor).Select(e => (e.I("start"), e.I("end"))).ToArray();
        var bx = slots["bx"];
        var pitch = slots["pitch"];
        var yaw = slots["yaw"];
        var bz = slots["bz"];
        double breathGain = style.N("breath"), drift = style.N("drift"), sway = style.N("sway");
        for (int f = 0; f < frames; f++)
        {
            double t = Math.Tau * (f/30d);
            double breath = Math.Sin(t / period + phase[0]);
            double talking = 0;
            foreach (var (a, b) in lines) talking = Math.Max(talking, Ramp(f, a-6, a+6) - Ramp(f, b-6, b+8));
            double Wander(int a, int b, double slow, double fast) => .62 * Math.Sin(t / slow + phase[a]) + .38 * Math.Sin(t / fast + phase[b]);
            double movement = drift * (1 + .9 * talking);
            track[f][bx] += amount[f] * breathGain * breath;
            track[f][pitch] += amount[f] * (.8 * breathGain * breath + .7 * movement * Wander(1, 2, 5.3, 2.9));
            track[f][yaw] += amount[f] * movement * Wander(3, 4, 6.7, 3.7);
            track[f][bz] += amount[f] * sway * Math.Sin(t / 7.9 + phase[5]);
        }
        var nods = new double[frames];
        foreach (var (start, end) in lines)
        {
            int i = 0;
            foreach (var (peak, voice) in Stresses(art, start, end).Take(1 + (end-start)/45))
            {
                double strength = i++ == 0 ? 1 : .6;
                if (typed.Any(at => Math.Abs(peak-at) < 18)) continue;
                double gain = rng.Uniform(.75, 1.15);
                for (int f = Math.Max(0, peak-5); f < Math.Min(peak+9, frames); f++)
                {
                    double weight = Ramp(f, peak-5, peak) - Ramp(f, peak, peak+9);
                    nods[f] = Math.Max(nods[f], weight * voice * strength * gain);
                }
            }
        }
        double nod = 5 * style.N("nod");
        for (int f = 0; f < frames; f++) track[f][pitch] += nod * nods[f];
    }

    double[] Blinks(string actor, JsonObject style, int[] typed, List<(int At, double Angle)> turns, double[] amount)
    {
        double interval = style.N("blink");
        var values = new double[frames];
        if (interval == 0) return values;
        var taken = typed.Order().ToList();
        var ends = plan.Events.Select(Data.Obj).Where(e => e.S("speaker") == actor).Select(e => e.I("end")).ToArray();
        foreach (var shot in shots)
        {
            if (!shot["visible"].Strings().Contains(actor)) continue;
            int a = shot.I("start")+7, b = shot.I("end")-7;
            var rng = new Rng(Seed(actor + "/" + shot.S("id")));
            var wishes = new List<(int Rank, int At)>();
            wishes.AddRange(turns.Where(t => t.Angle > 24).Select(t => (0, t.At+1)));
            wishes.AddRange(ends.Select(end => (1, end + rng.Integers(3, 10))));
            double time = a + rng.Uniform(.1, .8) * interval * 30;
            while (time < b)
            {
                wishes.Add((2, (int)Math.Round(time)));
                time += 30 * Math.Max(1.1, interval * Math.Exp(rng.Normal(-.08, .4)));
            }
            wishes.Sort();
            foreach (var (rank, at) in wishes)
            {
                double room = rank < 2 ? 24 : .55 * interval * 30;
                if (at < a || at >= b || amount[at] <= .99 || taken.Any(other => Math.Abs(at-other) < room)) continue;
                taken.Add(at);
                for (int f = Math.Max(0, at-50); f <= Math.Min(frames-1, at+50); f++)
                    values[f] = Math.Max(values[f], Motion.Pulse(f, at, 1.8));
            }
        }
        return values;
    }
}
