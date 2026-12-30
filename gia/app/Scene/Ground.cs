using System.Text.Json.Nodes;
using static Gia.Data;
using static Gia.Footwork;

namespace Gia;

public abstract class GroundMove(int begin, int over)
{
    public int Begin { get; } = begin;
    public int Over { get; } = over;
    public abstract Dictionary<string, Foot> Feet(int frame);
}

public readonly record struct Footprint(double Up, double Down, double Effort);

/// A path on its own clock, with a separate series of planted steps for each shoe.
public sealed class Walk : GroundMove
{
    public JsonObject Go { get; }
    public bool Rising { get; }
    public bool Sitting { get; }
    public double[] X { get; }
    public double[] Z { get; }
    public double[] Heading { get; }
    public double[] Pace { get; }
    public double[] Effort { get; }
    public double End => Heading[^1];
    public int Count { get; }
    public int Lead { get; }
    public Dictionary<int, List<Footprint>> Prints { get; } = new()
    {
        [1] = [new(-99, -99, 0)], [-1] = [new(-99, -99, 0)]
    };
    public double Stop { get; }
    public int Foot { get; }
    public double FirstLift => Math.Min(0, Math.Min(Prints[1][1].Up, Prints[-1][1].Up));
    readonly double step;
    readonly double lift;
    readonly double[] sampleClock;
    readonly (Vec Position, double Heading)[][] landings;

    public Walk(JsonObject before, JsonObject after, int begin, bool rising = false, bool sitting = false)
        : base(begin, after.O("walk").I("over"))
    {
        Go = after.O("walk");
        Rising = rising;
        Sitting = sitting;
        step = Go.N("step");
        lift = Go.N("lift");
        int size = Over + 1;
        Pace = new double[size];
        var gone = new double[size];
        double a = Math.Min(.42, 13.0 / Over);
        for (int i = 0; i < size; i++)
        {
            double t = (double)i / Over;
            Pace[i] = Motion.Ease(Math.Min(t, 1 - t) / a);
            if (i > 0) gone[i] = gone[i - 1] + (Pace[i] + Pace[i - 1]) / 2;
        }
        var (route, along) = Rounded(Go.A("path").Select(Data.Doubles));
        double length = along[^1], first = before.N("heading"), last = after.N("heading");
        var s = gone.Select(x => x / gone[^1] * length).ToArray();
        var pathX = route.Select(p => p.X).ToArray();
        var pathZ = route.Select(p => p.Z).ToArray();
        X = s.Select(x => Interp(x, along, pathX)).ToArray();
        Z = s.Select(x => Interp(x, along, pathZ)).ToArray();
        Heading = new double[size];
        if (length < .02 || Go.B("keep"))
        {
            for (int i = 0; i < size; i++) Heading[i] = first + (last - first) * Ramp((double)i / Over, 0, 1);
        }
        else
        {
            var mid = new double[along.Length - 1];
            var angle = Headings(route);
            double start = angle[0];
            for (int i = 0; i < mid.Length; i++)
            {
                mid[i] = (along[i + 1] + along[i]) / 2;
                angle[i] = Near(start, first) + angle[i] - start;
            }
            var way = s.Select(x => Interp(x, mid, angle)).ToArray();
            double settle = Math.Min(.45, .42 / length), end = Near(last, way[^1]);
            for (int i = 0; i < size; i++)
            {
                double into = Ramp(s[i] / length, 0, settle), leaving = Ramp(s[i] / length, 1 - settle, 1);
                Heading[i] = first + into * (way[i] - first) + leaving * (end - way[i]);
            }
        }

        Effort = new double[size];
        double previous = 0;
        for (int i = 0; i < size; i++)
        {
            double e = double.Hypot(Gradient(s, i) / step, Gradient(Heading, i) / 62);
            if (i > 0) Effort[i] = Effort[i - 1] + (e + previous) / 2;
            previous = e;
        }
        Count = Math.Max(1, checked((int)Math.Round(Effort[^1])));
        double distance = Math.Max(Effort[^1], 1e-9);
        sampleClock = new double[size];
        for (int i = 0; i < size; i++)
        {
            Effort[i] = Effort[i] / distance * Count;
            sampleClock[i] = i + i * 1e-9;
        }
        double turn = Near(Heading[Math.Min(size - 1, Math.Max(1, size / 3))], first) - first;
        Lead = turn > 4 || (Math.Abs(turn) <= 4 && before.I("lead", 1) < 0) ? 1 : -1;
        double beat = Math.Min(14.0, 30 * step / Go.N("speed"));
        int side = Lead;
        for (int i = 1; i <= Count + 1; i++)
        {
            double down = sitting && i == Count + 1 ? Over : When(i - .5, beat);
            double up = Math.Max(When(i - 1.5, beat) + .1 * beat, down - 15);
            if (rising && i == 1) up = Math.Max(0, up);
            side = i % 2 == 1 ? Lead : -Lead;
            up = Math.Max(up, Prints[side][^1].Down + 1);
            if (rising || sitting) Require(up < down, "walk", "allow time for the steps next to the chair");
            Prints[side].Add(new(up, down, Math.Min(i, Count)));
        }
        Stop = Math.Max(Prints[1][^1].Down, Prints[-1][^1].Down);
        Foot = -side;
        landings = [Prints[1].Select(p => Under(p.Effort, 1)).ToArray(), Prints[-1].Select(p => Under(p.Effort, -1)).ToArray()];
    }

    static double Gradient(double[] x, int i) => i == 0 ? x[1] - x[0]
        : i == x.Length - 1 ? x[^1] - x[^2] : (x[i + 1] - x[i - 1]) * .5;

    static double Interp(double x, double[] times, double[] values)
    {
        if (x < times[0]) return values[0];
        if (x >= times[^1]) return values[^1];
        int lo = 0, hi = times.Length - 1;
        while (hi > lo + 1)
        {
            int mid = lo + (hi - lo) / 2;
            if (x >= times[mid]) lo = mid;
            else hi = mid;
        }
        if (x == times[lo]) return values[lo];
        return (values[hi] - values[lo]) / (times[hi] - times[lo]) * (x - times[lo]) + values[lo];
    }

    public double When(double effort, double beat) =>
        effort < 0 ? effort * beat : effort > Count ? Over + (effort - Count) * beat : Interp(effort, Effort, sampleClock);

    public (Vec Position, double Heading) Under(double effort, int side)
    {
        double i = Interp(effort, Effort, sampleClock);
        int index = Math.Min((int)i, Over);
        double Sample(double[] track) => index == Over ? track[^1]
            : (track[index + 1] - track[index]) * (i - index) + track[index];
        double x = Sample(X), z = Sample(Z), heading = Sample(Heading);
        var (sin, cos) = Math.SinCos(Model.Rad(heading));
        double across = side * .126, on = .057 - .025 * side;
        return (new(x + cos * across + sin * on, 0, z - sin * across + cos * on), heading);
    }

    public Foot FootAt(int frame, int side)
    {
        int t = frame - Begin;
        var steps = Prints[side];
        var places = landings[side == 1 ? 0 : 1];
        int i = steps.Count - 1;
        while (i > 0 && steps[i].Up > t) i--;
        var (up, down, _) = steps[i];
        var (here, turn) = places[i];
        Vec flat = here;
        double angle = turn, pitch, height = 0;
        if (t < down && i > 0)
        {
            var (old, was) = places[i - 1];
            double u = (t - up) / (down - up), glide = u * u * (3 - 2 * u);
            double stride = Math.Min(1, (here - old).Length / Math.Max(step, 1e-6));
            flat = old + (here - old) * glide;
            angle = was + (turn - was) * glide;
            pitch = stride * (26 * (1 - Ramp(u, 0, .45)) - 13 * Ramp(u, .55, 1));
            height = lift * (.35 + .65 * stride) * Math.Pow(Math.Sin(Math.PI * Math.Min(1, u)), .9);
        }
        else
        {
            bool after = i + 1 < steps.Count;
            double late = after ? Ramp(t, steps[i + 1].Up - 6, steps[i + 1].Up) : 0;
            double far = after ? Math.Min(1, (places[i + 1].Position - here).Length / step) : 0;
            double landed = i > 0 ? 1 - Ramp(t, down, down + 4) : 0;
            double old = i > 0 ? (here - places[i - 1].Position).Length : 0;
            pitch = 26 * late * far - 13 * landed * Math.Min(1, old / step);
        }
        if (Rising) pitch *= Ramp(t, 0, 4);
        if (Sitting) pitch *= Ramp(Over - t, 0, 4);
        var toe = Rotation.Euler(pitch, angle + 9 * side);
        var pivot = new Vec(0, -.092, pitch > 0 ? .209 : -.075);
        var level = Rotation.Euler(0, angle + 9 * side);
        var ankle = flat + (level - toe) * pivot;
        double lowest = double.PositiveInfinity;
        foreach (var point in Sole) lowest = Math.Min(lowest, toe.TransformRow(point).Y);
        return new(ankle with { Y = height - lowest }, toe);
    }

    public override Dictionary<string, Foot> Feet(int frame) => new()
    {
        ["L"] = FootAt(frame, 1), ["R"] = FootAt(frame, -1)
    };
}

/// Rise or sit with the feet brought underneath before the weight leaves the chair.
public sealed class SeatChange : GroundMove
{
    public bool Rising { get; }
    public JsonObject Seat { get; }
    public JsonObject Stand { get; }

    public SeatChange(JsonObject before, JsonObject after, int begin, string actor) : base(begin, after.I("change"))
    {
        Rising = after.S("kind") == "stand";
        (Seat, Stand) = Rising ? (before, after) : (after, before);
        var (sin, cos) = Math.SinCos(Model.Rad(Stand.N("heading")));
        double dx = Stand.N("x") - Seat.N("x"), dz = Stand.N("z") - Seat.N("z");
        Require(Seat.S("kind") == "sit" && Math.Abs(Near(Seat.N("heading") - Stand.N("heading"))) < 1e-5
            && Math.Abs(dx * cos - dz * sin) < .06 && dx * sin + dz * cos is >= .15 and <= .55,
            actor, "stand 0.15 to 0.55 m in front of the seat at the same heading, then walk or turn");
    }

    public double Progress(int frame)
    {
        double t = Math.Clamp((double)(frame - Begin) / Over, 0, 1);
        return Rising ? t : 1 - t;
    }

    public void Rows(Dictionary<string, double[]> rows, int frame)
    {
        double t = Progress(frame);
        double lean = Ramp(t, 0, .4) - Ramp(t, .43, 1);
        double forward = Ramp(t, .21, .87), up = Ramp(t, .32, .95);
        rows["x"][frame] = Seat.N("x") + forward * (Stand.N("x") - Seat.N("x"));
        rows["z"][frame] = Seat.N("z") + forward * (Stand.N("z") - Seat.N("z"));
        rows["y"][frame] = (Seat.N("seat") + Footwork.Seat) * (1 - up) + Footwork.Stand * up;
        rows["seat"][frame] = 1 - up;
        rows["bx"][frame] = 2 - up + 27 * lean;
        rows["pitch"][frame] += 9 * lean;
    }

    public override Dictionary<string, Foot> Feet(int frame)
    {
        double heading = Stand.N("heading");
        Mat turn = Rotation.Euler(0, heading);
        var result = new Dictionary<string, Foot>();
        for (int s = 1; s >= -1; s -= 2)
        {
            Vec Ankle(JsonObject row, double x, double z) => turn * new Vec(s * x, .092, z) + new Vec(row.N("x"), 0, row.N("z"));
            Vec a = Ankle(Seat, .139, .45 - .035 * s), b = Ankle(Stand, .126, .057 - .025 * s);
            double t = s > 0 ? Ramp(Progress(frame), 0, .19) : Ramp(Progress(frame), .11, .31);
            var at = a + t * (b - a);
            at = at with { Y = at.Y + Math.Min(.035, .4 * (b - a).Length) * Math.Sin(Math.PI * t) };
            result[s > 0 ? "L" : "R"] = new(at, Rotation.Euler(0, heading + s * 9));
        }
        return result;
    }
}

public readonly record struct GroundSpan(int Begin, JsonObject Now, GroundMove? Go);

/// Compile all placed actors into hip, seat, hand and foot tracks.
public sealed class Ground
{
    static readonly string[] Channels = "x y z bx by yaw hips seat pitch walk bz lx ly lz rx ry rz lcurl rcurl swing".Split(' ');
    public int Count { get; }
    public Dictionary<string, List<GroundSpan>> Spans { get; } = new();

    public Ground(JsonObject starts, JsonObject beats, int count)
    {
        Count = count;
        foreach (var (actor, start) in starts)
        {
            List<GroundSpan> spans = [new(0, start.Obj(), null)];
            var cues = beats.Select(pair => pair.Value.Obj()).Where(b => b.S("actor") == actor && b.ContainsKey("ground"))
                .OrderBy(b => b.I("start")).ToArray();
            for (int i = 0; i < cues.Length; i++)
            {
                var cue = cues[i];
                var now = cue.O("ground");
                var (previous, before, last) = spans[^1];
                int free = previous + (last?.Over ?? 0);
                if (now.ContainsKey("change") || last is SeatChange)
                    Require(cue.I("start") >= free, actor, $"finish one movement before starting another on frame {cue.I("start")}");
                if (now.ContainsKey("walk"))
                {
                    var walk = now.O("walk");
                    int begin = cue.I("peak") - (walk.B("leaving") ? 0 : walk.I("over"));
                    bool sitting = i + 1 < cues.Length && cues[i + 1].O("ground").ContainsKey("change");
                    var go = new Walk(before, now, begin, last is SeatChange, sitting);
                    Require(spans.Count == 1 || begin >= free, actor,
                        $"let one walk finish before the next, this one sets off on frame {begin} and the one before ends on {free}");
                    spans.Add(new(begin, now.Merge(new() { ["heading"] = go.End, ["lead"] = go.Foot }), go));
                }
                else if (now.ContainsKey("change"))
                {
                    int begin = cue.I("peak") - now.I("change");
                    spans.Add(new(begin, now, new SeatChange(before, now, begin, actor)));
                }
                else spans.Add(new(cue.I("peak"), now, null));
            }
            Spans.Add(actor, spans);
        }
    }

    public GroundSpan Span(string actor, int frame)
    {
        var spans = Spans[actor];
        var found = spans[0];
        foreach (var span in spans)
            if (span.Begin <= frame || span.Go is Walk walk && span.Begin + walk.FirstLift <= frame)
                found = span;
        return found;
    }

    public Dictionary<string, Foot> Feet(string actor, int frame)
    {
        var (begin, _, go) = Span(actor, frame);
        if (go == null || go is SeatChange && frame >= begin + go.Over) return [];
        return go.Feet(frame);
    }

    public Dictionary<string, double[]> Rows(string actor)
    {
        var rows = Channels.ToDictionary(key => key, _ => new double[Count]);
        System.Array.Fill(rows["lcurl"], .24);
        System.Array.Fill(rows["rcurl"], .24);
        var spans = Spans[actor];
        for (int i = 0; i < spans.Count; i++)
        {
            var (begin, now, go) = spans[i];
            int start = Math.Max(0, begin), end = i + 1 < spans.Count ? Math.Min(Count, spans[i + 1].Begin) : Count;
            if (start >= end) continue;
            bool seated = now.S("kind") == "sit";
            double x = now.N("x"), y = now.N("seat") + (seated ? Seat : 0), z = now.N("z"), heading = now.N("heading");
            if (go is Walk walk)
            {
                WalkRows(rows, walk, start, end, y);
                continue;
            }
            for (int f = start; f < end; f++)
            {
                rows["x"][f] = x;
                rows["y"][f] = y;
                rows["z"][f] = z;
                rows["seat"][f] = seated ? 1 : 0;
                rows["hips"][f] = rows["by"][f] = rows["yaw"][f] = heading;
                rows["bx"][f] = seated ? 2 : 1;
                rows["pitch"][f] = 1;
                if (go is SeatChange change) change.Rows(rows, f);
            }
        }
        Hands(rows);
        return rows;
    }

    static void WalkRows(Dictionary<string, double[]> rows, Walk walk, int start, int end, double y)
    {
        var need = new double[end - start];
        double stride = Math.Min(1, walk.Go.N("step") / .6);
        double sway = walk.Go.N("sway"), crouch = walk.Go.N("crouch"), bob = walk.Go.N("bob");
        double lean = walk.Go.N("lean"), swing = walk.Go.N("swing");
        for (int f = start; f < end; f++)
        {
            int t = Math.Clamp(f - walk.Begin, 0, walk.Over);
            double effort = walk.Effort[t], pace = walk.Pace[t], heading = walk.Heading[t];
            double beat = Math.Cos(Math.PI * (effort - .5)) * walk.Lead * pace;
            double side = sway * walk.Lead * Math.Cos(Math.PI * (effort - 1)) * pace;
            var (sin, cos) = Math.SinCos(Model.Rad(heading));
            double x = walk.X[t] + cos * side;
            double z = walk.Z[t] - sin * side;
            double height = y - pace * crouch + pace * bob * Math.Cos(2 * Math.PI * effort);
            rows["x"][f] = x;
            rows["y"][f] = height;
            rows["z"][f] = z;
            rows["hips"][f] = heading - 4.5 * stride * beat;
            rows["by"][f] = heading + 3.2 * stride * beat;
            rows["yaw"][f] = heading;
            rows["bx"][f] = lean * pace + 1;
            rows["pitch"][f] = 1;
            rows["swing"][f] = swing * beat;
            need[f - start] = Math.Max(0, height - Reach(walk, f, x, z, heading));
        }
        var drop = Eased(need);
        for (int f = start; f < end; f++) rows["y"][f] -= drop[f - start];
        foreach (var (side, steps) in walk.Prints)
            for (int j = 1; j < steps.Count; j++)
            {
                var (up, down, _) = steps[j];
                int first = Math.Max(start, (int)Math.Floor(walk.Begin + Math.Min(up, down)));
                int last = Math.Min(end - 1, (int)Math.Ceiling(walk.Begin + Math.Max(up, down)));
                for (int f = first; f <= last; f++)
                {
                    double u = (f - walk.Begin - up) / (down - up);
                    if (u is > 0 and < 1) rows["walk"][f] += side * Math.Sin(Math.PI * u);
                }
            }
    }

    /// Maximum hip height attainable with both feet planted at the requested points.
    public static double Reach(Walk walk, int frame, double x, double z, double heading)
    {
        var (sin, cos) = Math.SinCos(Model.Rad(heading));
        double height = 9;
        for (int s = 1; s >= -1; s -= 2)
        {
            var ankle = walk.FootAt(frame, s).Ankle;
            double dx = ankle.X - x - cos * s * .117 - sin * .056;
            double dz = ankle.Z - z + sin * s * .117 - cos * .056;
            height = Math.Min(height, ankle.Y - .0066 + Math.Sqrt(Math.Max(.05, Leg * Leg - dx * dx - dz * dz)));
        }
        return height;
    }

    static void Hands(Dictionary<string, double[]> rows)
    {
        for (int f = 0; f < rows["hips"].Length; f++)
        {
            var (sin, cos) = Math.SinCos(Model.Rad(rows["hips"][f]));
            double sit = rows["seat"][f];
            for (int s = 1; s >= -1; s -= 2)
            {
                double across = (sit * .17 + (1 - sit) * .238) * s;
                double on = sit * .25 + (1 - sit) * .045 - s * rows["swing"][f];
                rows[s > 0 ? "lx" : "rx"][f] = rows["x"][f] + cos * across + sin * on;
                rows[s > 0 ? "lz" : "rz"][f] = rows["z"][f] - sin * across + cos * on;
                rows[s > 0 ? "ly" : "ry"][f] = sit * (rows["y"][f] + .118) + (1 - sit) * .835;
            }
        }
    }
}
