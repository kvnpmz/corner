using System.Text.Json.Nodes;
using static Gia.Data;
using static Gia.Model;

namespace Gia;

public static partial class Acting
{
    public static (double Yaw, double Up) Bearing(Vec v) =>
        (Deg(Math.Atan2(v.X, v.Z)), Deg(Math.Atan2(v.Y, double.Hypot(v.X, v.Z))));

    public static Vec Direction(double yaw, double up)
    {
        var (sy, cy) = Math.SinCos(Rad(yaw));
        var (su, cu) = Math.SinCos(Rad(up));
        return new(sy * cu, su, cy * cu);
    }

    public static double HeadPart(double angle, double mannerShare, double free, double comfort, double share = 1)
    {
        if (mannerShare == 0) return 0;
        var size = Math.Abs(angle);
        return Math.Sign(angle) * Math.Max(share * mannerShare * Math.Max(0, size - free), size - comfort);
    }
}

public sealed partial class Life
{
    static readonly double[] Weights = Gaussian();
    static double[] Gaussian()
    {
        var kernel = Enumerable.Range(-12, 25).Select(i => Math.Exp(-i * i / 32d)).ToArray();
        var sum = kernel.Sum();
        return kernel.Select(v => v / sum).ToArray();
    }

    Vec[] Steady(Vec[] points)
    {
        var result = new Vec[frames];
        foreach (var shot in shots)
        {
            var a = shot.I("start");
            var b = shot.I("end");
            for (int f = a; f < b; f++)
            {
                Vec sample = default;
                for (int k = 0; k < Weights.Length; k++)
                    sample += points[Math.Clamp(f+k-12, a, b-1)] * Weights[k];
                result[f] = sample;
            }
        }
        return result;
    }

    Vec[] Target(JsonNode target, Dictionary<string, Vec[]> eyes, int start, int end, bool settled)
    {
        if (target is JsonArray) return Enumerable.Repeat(Vec.From(target), frames).ToArray();
        var key = target.Str();
        if (eyes.TryGetValue(key, out var path)) return Steady(path);
        int a = Math.Max(0, start), b = Math.Min(frames, end);
        if (!places.TryGetValue((key, a, b), out var found) || settled)
        {
            found = new Vec[frames];
            Require(b > a, key, "target must be visible for at least one picture");
            for (int f = a; f < b; f++) found[f] = crew.Spot(key, f).At;
            found.AsSpan(0, a).Fill(found[a]);
            found.AsSpan(b).Fill(found[b-1]);
            places[(key, a, b)] = found;
        }
        return Steady(found);
    }

    sealed class Gaze(int frames)
    {
        public readonly double[] Hips = new double[frames], Side = new double[frames], Rise = new double[frames],
            Body = new double[frames], Yaw = new double[frames], Pitch = new double[frames];
        public double[] Sight = [], Up = [];
        public List<(int At, double Angle)> Turns = [];
        public List<(int At, string? Key, string By)> Steps = [];
        public int Start, End;
    }

    (Vec[] Eyes, Mat[] Spin) Head(string actor, double[][] rows, int[] order)
    {
        var eyes = new Vec[frames];
        var spin = new Mat[frames];
        var tilt = tilts.GetValueOrDefault(actor);
        var standard = new double[order.Length];
        for (int f = 0; f < frames; f++)
        {
            for (int j = 0; j < order.Length; j++) standard[j] = rows[f][order[j]];
            var (origin, turn) = Perform.Head(standard);
            spin[f] = tilt == null ? turn : turn * Rz(tilt[f]);
            eyes[f] = origin + spin[f] * Acting.Eyes;
        }
        return (eyes, spin);
    }

    Dictionary<string, List<(int At, double Angle)>> Eyelines()
    {
        var order = Acting.Columns.Select(c => slots[c]).ToArray();
        var unseen = tracks.ToDictionary(p => p.Key, p => p.Value.Select(row => (double[])row.Clone()).ToArray());
        var states = new Dictionary<string, Gaze>();
        int gx = slots["gazeX"], gy = slots["gazeY"], hips = slots["hips"], bodyCol = slots["by"], yawCol = slots["yaw"], pitchCol = slots["pitch"];
        foreach (var (actor, cues) in looks)
        {
            var rows = unseen[actor];
            var basis = plain[actor];
            var spin = Head(actor, rows, order).Spin;
            var state = states[actor] = new Gaze(frames) { Steps = Acting.Chain(cues, plan.Beats) };
            for (int f = 0; f < frames; f++)
            {
                var row = basis[f];
                var (yaw, up) = Acting.Bearing(spin[f] * Acting.Direction(row[gx], row[gy]));
                state.Hips[f] = row[hips];
                state.Side[f] = Near(yaw - row[hips]);
                state.Rise[f] = up;
                state.Body[f] = row[bodyCol] - row[hips];
                state.Yaw[f] = Near(row[yawCol] - row[hips]);
                state.Pitch[f] = row[pitchCol];
            }
            state.Start = Math.Max(0, state.Steps.Min(step => step.At - plan.Specs.O(step.By).O("look").I("eyes")));
            var (at, left, by) = state.Steps[^1];
            var way = plan.Specs.O(by).O("look");
            state.End = left != null ? frames : Math.Min(frames,
                at + Math.Max(way.I("eyes"), way.I("lag") + 2 + (int)Math.Ceiling(1.4 * way.I("head"))));
        }

        for (int pass = 0; pass < 4; pass++)
        {
            var eyes = tracks.ToDictionary(p => p.Key, p => Head(p.Key, p.Value, order).Eyes);
            foreach (var (actor, state) in states)
            {
                var sight = (double[])state.Side.Clone();
                var up = (double[])state.Rise.Clone();
                var body = (double[])state.Body.Clone();
                var yaw = (double[])state.Yaw.Clone();
                var pitch = (double[])state.Pitch.Clone();
                state.Turns.Clear();
                for (int i = 0; i < state.Steps.Count; i++)
                {
                    var (at, key, by) = state.Steps[i];
                    var manner = plan.Specs.O(by).O("look");
                    int lead = manner.I("eyes"), head = manner.I("head"), lag = manner.I("lag");
                    var held = key == null ? null : plan.Specs.O(key).O("look");
                    var to = held?["to"];
                    int begin = key == by ? at-lead : at, start = begin+lag;
                    var spanEnd = i+1 < state.Steps.Count ? state.Steps[i+1].At + 60 : frames;
                    double[]? angles = to is JsonArray { Count: 2 } ? to.Doubles() : null;
                    var target = to == null || angles != null ? null : Target(to, eyes, at-lead, spanEnd, pass == 3);
                    var miss = held?["miss"].Doubles() ?? [0, 0];
                    double cheat = held?.N("cheat") ?? 0, dip = manner.N("dip");
                    double share = held?.N("share") ?? 0, free = held?.N("free") ?? 0, twist = held?.N("twist") ?? 0;
                    double trunkShare = held?.N("body") ?? 0;
                    int now = Math.Clamp(begin, 0, frames-1);
                    double swing = 0, previous = 0, correction = 0;
                    for (int f = 0; f < frames; f++)
                    {
                        double side = state.Side[f], rise = state.Rise[f];
                        double trunk = state.Body[f], headYaw = state.Yaw[f], nod = state.Pitch[f];
                        if (to != null)
                        {
                            if (angles != null) { side = angles[0]; rise = angles[1]; }
                            else
                            {
                                (side, rise) = Acting.Bearing(target![f] - eyes[actor][f]);
                                var radians = Rad(Near(side - state.Hips[f]));
                                if (f > 0)
                                {
                                    double change = radians - previous;
                                    if (change > Math.PI) correction -= Math.Tau;
                                    else if (change < -Math.PI) correction += Math.Tau;
                                }
                                previous = radians;
                                side = Deg(radians + correction);
                            }
                            double fraction = Math.Max(0, 1 - cheat / Math.Max(double.Hypot(side, rise), 1e-6));
                            side = fraction * side + miss[0];
                            rise = fraction * rise + miss[1];
                            double flat = Math.Cos(Rad(rise));
                            double away = side - state.Body[f];
                            double lean = Math.Max(trunkShare * Math.Abs(away), Math.Abs(away) - 60 - 21);
                            trunk += flat * Math.Sign(away) * Math.Min(lean, twist);
                            double face = flat * Math.Clamp(Acting.HeadPart(side - trunk, share, free, 21), -60, 60);
                            headYaw = trunk + face;
                            nod -= Math.Clamp(Acting.HeadPart(rise, share, free, 19, .55), -45, 45);
                        }
                        if (f == now)
                        {
                            state.Turns.Add((at, double.Hypot(side - sight[f], rise - up[f])));
                            swing = Math.Min(1, Math.Abs(headYaw - yaw[f]) / 40);
                        }
                        double quick = Ramp(f, begin, begin+lead);
                        double follow = Ramp(f, start, start+head);
                        double last = head != 0 ? Ramp(f, start+2, start+2+1.4*head) : follow;
                        sight[f] += quick * (side - sight[f]);
                        up[f] += quick * (rise - up[f]);
                        body[f] += last * (trunk - body[f]);
                        yaw[f] += follow * (headYaw - yaw[f]);
                        pitch[f] = pitch[f] + follow * (nod - pitch[f]) + dip * swing * Math.Sin(Math.PI * follow);
                    }
                }
                for (int f = state.Start; f < state.End; f++)
                {
                    var track = tracks[actor][f];
                    var row = unseen[actor][f];
                    var basis = plain[actor][f];
                    track[bodyCol] = state.Hips[f] + body[f] + row[bodyCol] - basis[bodyCol];
                    track[yawCol] = state.Hips[f] + yaw[f] + row[yawCol] - basis[yawCol];
                    track[pitchCol] = pitch[f] + row[pitchCol] - basis[pitchCol];
                }
                state.Sight = sight;
                state.Up = up;
            }
        }
        foreach (var (actor, state) in states)
        {
            var track = tracks[actor];
            var spin = Head(actor, track, order).Spin;
            for (int f = state.Start; f < state.End; f++)
            {
                var aim = spin[f].T * Acting.Direction(state.Sight[f] + state.Hips[f], state.Up[f]);
                var (side, up) = Acting.Bearing(aim);
                track[f][gx] = Math.Clamp(side, -29, 29) + unseen[actor][f][gx] - plain[actor][f][gx];
                track[f][gy] = Math.Clamp(up, -23, 23) + unseen[actor][f][gy] - plain[actor][f][gy];
            }
        }
        return states.ToDictionary(p => p.Key, p => p.Value.Turns);
    }

    void Tilt(double[][] track, double[] amount)
    {
        int pitch = slots["pitch"], yaw = slots["yaw"], roll = slots["roll"];
        for (int f = 0; f < frames; f++)
        {
            if (Math.Abs(amount[f]) <= 1e-6) continue;
            var row = track[f];
            var now = new Vec(row[pitch], row[yaw], row[roll]);
            var turn = Perform.Rot(now.X, now.Y, now.Z) * Rz(amount[f]);
            (row[pitch], row[yaw], row[roll]) = Perform.Angles(turn, now);
        }
    }
}
