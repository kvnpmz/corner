using System.Runtime.InteropServices;
using System.Text.Json.Nodes;

namespace Gia;

public static class Motion
{
    /// Ease from zero to one between two frames, holding the endpoints outside the interval.
    public static double Ease(double f, double a = 0, double b = 1)
    {
        if (b == a) throw new DivideByZeroException("The two easing frames must differ.");
        double t = Math.Clamp((f - a) / (b - a), 0, 1);
        return t * t * (3 - 2 * t);
    }

    public static double Ease(double f, object a, object b, Func<string, double> when) =>
        Ease(f, a is string start ? when(start) : Convert.ToDouble(a), b is string end ? when(end) : Convert.ToDouble(b));

    /// Make a soft bump centred at t with height 1/e at the given distance.
    public static double Pulse(double f, double t, double width = 9)
    {
        if (width == 0) throw new DivideByZeroException("A pulse needs a nonzero width.");
        double d = (f - t) / width;
        return Math.Exp(-(d * d));
    }

    /// Read the values after each key's frame number, easing between keys.
    public static double[] Keys(double f, ReadOnlySpan<double[]> rows)
    {
        if (rows.Length == 0) throw new ArgumentException("At least one key is required.", nameof(rows));
        for (int i = 1; i < rows.Length; i++)
        {
            var a = rows[i - 1];
            var b = rows[i];
            if (f < b[0])
                return Mix(a.AsSpan(1), b.AsSpan(1), Ease(f, a[0], b[0]));
        }
        return rows[^1][1..];
    }

    public static double Mix(double a, double b, double v) => a * (1 - v) + b * v;
    public static Vec Mix(Vec a, Vec b, double v) => a * (1 - v) + b * v;
    public static Mat Mix(Mat a, Mat b, double v) => a * (1 - v) + b * v;
    public static double[] Mix(ReadOnlySpan<double> a, ReadOnlySpan<double> b, double v)
    {
        if (a.Length != b.Length) throw new ArgumentException("Blending needs rows of the same length.");
        var row = new double[a.Length];
        for (int i = 0; i < row.Length; i++) row[i] = Mix(a[i], b[i], v);
        return row;
    }

    /// Smooth a path with a Gaussian, reflecting about the endpoints to keep a steady speed.
    public static Vec[] Steady(ReadOnlySpan<Vec> path, int width = 8)
    {
        var result = new Vec[path.Length];
        Smooth(MemoryMarshal.Cast<Vec, double>(path), MemoryMarshal.Cast<Vec, double>(result.AsSpan()), 3, width);
        return result;
    }

    public static double[][] Steady(ReadOnlySpan<double[]> path, int width = 8)
    {
        if (path.IsEmpty) return [];
        int stride = path[0].Length;
        var rows = new double[path.Length][];
        var values = new double[checked(path.Length * stride)];
        for (int i = 0; i < path.Length; i++)
        {
            if (path[i].Length != stride) throw new ArgumentException("The path contains rows of different lengths.");
            path[i].CopyTo(values, i * stride);
        }
        var result = new double[values.Length];
        if (stride > 0) Smooth(values, result, stride, width);
        for (int i = 0; i < path.Length; i++) rows[i] = result.AsSpan(i * stride, stride).ToArray();
        return rows;
    }

    static void Smooth(ReadOnlySpan<double> path, Span<double> result, int stride, int width)
    {
        int last = path.Length / stride - 1;
        if (width < 1 || last < 1)
        {
            path.CopyTo(result);
            return;
        }
        int reach = (int)Math.Min(3L * width, last);
        var weights = new double[2 * reach + 1];
        double total = 0;
        for (int i = -reach; i <= reach; i++)
        {
            double x = (double)i / width;
            total += weights[i + reach] = Math.Exp(-.5 * (x * x));
        }
        for (int i = 0; i < weights.Length; i++) weights[i] /= total;
        var padded = new double[last + 1 + reach * 2];
        for (int column = 0; column < stride; column++)
        {
            for (int i = 0; i <= last; i++) padded[i + reach] = path[i * stride + column];
            for (int i = 1; i <= reach; i++)
            {
                padded[reach - i] = 2 * padded[reach] - padded[reach + i];
                padded[last + reach + i] = 2 * padded[last + reach] - padded[last + reach - i];
            }
            for (int i = 0; i <= last; i++)
            {
                double sum = 0;
                for (int j = 0; j < weights.Length; j++) sum += padded[i + j] * weights[j];
                result[i * stride + column] = sum;
            }
        }
    }

    public delegate int Mark(string name, int offset = 0);

    /// Snapshot the start frames of selected takes for gestures relative to the voice.
    public static Mark Anchored(IEnumerable<(string Id, int Start)> events)
    {
        Dictionary<string, int> times = new(StringComparer.Ordinal);
        foreach (var (id, start) in events) times[id] = start;
        return (name, offset) => times[name] + offset;
    }

    public static Mark Anchored(JsonArray events) =>
        Anchored(events.Select(line => (line!["id"]!.GetValue<string>(), line["start"]!.GetValue<int>())));
}
