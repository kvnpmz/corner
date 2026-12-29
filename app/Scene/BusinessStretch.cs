using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Business
{
    /// Lean the torso just far enough to reach each prop and ease it back after release.
    public static void Stretch(Crew film, Dictionary<string, double[][]> tracks, Dictionary<string, int> slots)
    {
        if (film.Steps.Count == 0) return;
        var bones = Perform.Rig.Head;
        var order = Perform.Columns.Select(c => slots[c]).ToArray();
        var more = new Dictionary<string, (double[] Left, double[] Right)>();
        foreach (var ((actor, side), steps) in film.Steps)
        {
            var track = tracks[actor];
            var sign = Sides[side];
            var shoulder = bones["upperarm01." + side];
            var elbow = bones["lowerarm01." + side];
            var wrist = bones["wrist." + side];
            double longest = .985 * ((elbow - shoulder).Length + (wrist - elbow).Length);
            for (int i = 0; i < steps.Count; i++)
            {
                var step = steps[i];
                int begin = film.Begins(step), a = Math.Max(0, film.Lands(step));
                int b = i + 1 < steps.Count ? Math.Min(track.Length, film.Begins(steps[i + 1])) : track.Length;
                if (!film.Touches(step.Key) || !film.Beats.O(step.Key!).O("hand").B("lean") || a >= b) continue;
                var on = EvenFrames(a, b, 120);
                var rows = new double[on.Length][];
                var goals = new Vec[on.Length];
                for (int j = 0; j < on.Length; j++)
                {
                    goals[j] = film.Wrist(step.Key!, on[j]);
                    double[] row = rows[j] = new double[order.Length];
                    for (int k = 0; k < order.Length; k++) row[k] = track[on[j]][order[k]];
                }
                double[] Far(double amount)
                {
                    int bx = Perform.Index["bx"], by = Perform.Index["by"];
                    for (int j = 0; j < on.Length; j++)
                    {
                        rows[j][bx] = track[on[j]][order[bx]] + amount;
                        rows[j][by] = track[on[j]][order[by]] - sign * amount / 2;
                    }
                    var shoulders = Perform.Shoulders(rows, side);
                    double[] miss = new double[on.Length];
                    for (int j = 0; j < on.Length; j++) miss[j] = (shoulders[j] - goals[j]).Length - longest;
                    return miss;
                }
                const double stride = 40.0 / 16;
                double[][] distances = new double[17][];
                distances[0] = Far(0);
                if (distances[0].Max() <= 0) continue;
                for (int j = 1; j < distances.Length; j++) distances[j] = Far(j * stride);
                var levels = new double[on.Length];
                for (int j = 0; j < on.Length; j++)
                {
                    int first = 0;
                    for (int k = 1; k < distances.Length && distances[first][j] > 0; k++)
                        if (distances[k][j] < distances[first][j]) first = k;
                    double before = distances[Math.Max(0, first - 1)][j], after = distances[first][j];
                    double back = before > 0 && after <= 0 ? after / Math.Min(after - before, -1e-9) : 0;
                    levels[j] = first * stride - back * stride;
                }
                var need = new double[b - a];
                int x = 0;
                for (int f = a; f < b; f++)
                {
                    while (x + 1 < on.Length && f >= on[x + 1]) x++;
                    need[f - a] = f == on[x] ? levels[x] :
                        levels[x] + (levels[x + 1] - levels[x]) / (on[x + 1] - on[x]) * (f - on[x]);
                }
                need = Footwork.Eased(need, 12);
                if (!more.TryGetValue(actor, out var pair))
                    more[actor] = pair = (new double[track.Length], new double[track.Length]);
                double[] lean = side == "L" ? pair.Left : pair.Right;
                for (int f = 0; f < track.Length; f++)
                {
                    double amount = f < a ? need[0] * Ramp(f, begin - 3, a) :
                        f >= b ? need[^1] * (1 - Ramp(f, b, b + 18)) : need[f - a];
                    lean[f] = Math.Max(lean[f], amount);
                }
            }
        }
        foreach (var (actor, (left, right)) in more)
        {
            var track = tracks[actor];
            int bx = slots["bx"], by = slots["by"];
            for (int f = 0; f < track.Length; f++)
            {
                track[f][bx] += Math.Max(left[f], right[f]);
                track[f][by] -= (left[f] - right[f]) / 2;
            }
        }
        film.Forget();
    }

    internal static int[] EvenFrames(int start, int end, int limit)
    {
        int count = Math.Min(end - start, limit);
        if (count <= 0) return [];
        if (count == 1) return [start];
        double step = (end - start - 1.0) / (count - 1);
        var frames = new int[count];
        for (int i = 0; i < count - 1; i++) frames[i] = (int)(start + i * step);
        frames[^1] = end - 1;
        return frames;
    }
}
