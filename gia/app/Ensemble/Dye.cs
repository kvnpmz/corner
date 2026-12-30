using System.Numerics;
using static System.Math;

namespace Gia;

static class Dye
{
    internal enum Edge { Reflect, Wrap, Zero }
    internal static readonly Vec Luma = new(.299, .587, .114);

    internal static Vec[] Colours(PaintMap image)
    {
        Vec[] result = new Vec[image.Width * image.Height];
        var pixels = image.Data;
        for (int i = 0; i < result.Length; i++) result[i] = new(pixels[i * 3], pixels[i * 3 + 1], pixels[i * 3 + 2]);
        return result;
    }

    internal static PaintMap Image(Vec[] source, int width)
    {
        float[] result = new float[source.Length * 3];
        for (int i = 0; i < source.Length; i++)
        {
            result[3 * i] = (float)source[i].X;
            result[3 * i + 1] = (float)source[i].Y;
            result[3 * i + 2] = (float)source[i].Z;
        }
        return new(width, source.Length / width, result);
    }

    internal static double[] Gaussian(double[] source, int n, double sy, double? sx = null, Edge edge = Edge.Reflect,
        bool single = false)
    {
        double[] Pass(double[] input, double sigma)
        {
            int radius = (int)(4 * sigma + .5);
            var weights = new double[radius + 1];
            double scale = -.5 / (sigma * sigma), total = 1;
            weights[0] = 1;
            for (int i = 1; i <= radius; i++) total += 2 * (weights[i] = Exp(scale * (i * i)));
            for (int i = 0; i < weights.Length; i++) weights[i] /= total;
            int Index(int x) => edge switch
            {
                Edge.Wrap => ((x % n + n) % n) * n,
                Edge.Reflect => (x < 0 ? -x - 1 : x >= n ? 2 * n - x - 1 : x) * n,
                _ => (uint)x >= n ? -1 : x * n
            };
            var output = new double[input.Length];
            int lanes = Vector<double>.Count;
            var buffer = new double[n];
            for (int y = 0; y < n; y++)
            {
                int start = y * n;
                for (int x = 0; x < n; x++) buffer[x] = input[start + x] * weights[0];
                for (int j = radius; j > 0; j--)
                {
                    int a = Index(y - j), b = Index(y + j);
                    if (a < 0 && b < 0) continue;
                    var w = new Vector<double>(weights[j]);
                    int i = 0;
                    if (a < 0 || b < 0)
                    {
                        int row = Max(a, b);
                        for (; i <= n - lanes; i += lanes)
                        {
                            var sum = new Vector<double>(buffer, i) + new Vector<double>(input, row + i) * w;
                            sum.CopyTo(buffer, i);
                        }
                        for (; i < n; i++) buffer[i] += input[row + i] * weights[j];
                    }
                    else
                    {
                        for (; i <= n - lanes; i += lanes)
                        {
                            var pair = new Vector<double>(input, a + i) + new Vector<double>(input, b + i);
                            var sum = new Vector<double>(buffer, i) + pair * w;
                            sum.CopyTo(buffer, i);
                        }
                        for (; i < n; i++) buffer[i] += (input[a + i] + input[b + i]) * weights[j];
                    }
                }
                for (int i = 0; i < n; i++) output[i * n + y] = single ? (float)buffer[i] : buffer[i];
            }
            return output;
        }
        return Pass(Pass(source, sy), sx ?? sy);
    }

    internal static PaintMap Gaussian(PaintMap image, double sigma)
    {
        var data = new float[image.Data.Length];
        var plane = new double[data.Length / 3];
        for (int channel = 0; channel < 3; channel++)
        {
            for (int i = 0; i < plane.Length; i++) plane[i] = image.Data[3 * i + channel];
            var blurred = Gaussian(plane, image.Width, sigma, single: true);
            for (int i = 0; i < plane.Length; i++) data[3 * i + channel] = (float)blurred[i];
        }
        return new(image.Width, image.Height, data);
    }

    /// Extend the kept paint from large scales to small, normalizing by coverage at each scale.
    internal static Vec[] Fill(Vec[] image, double[] keep, int n, double sigma)
    {
        Vec sum = default;
        int count = 0;
        var masked = new double[3][];
        for (int j = 0; j < 3; j++) masked[j] = new double[image.Length];
        for (int i = 0; i < image.Length; i++)
            if (keep[i] > 0)
            {
                sum += image[i];
                count++;
                for (int j = 0; j < 3; j++) masked[j][i] = image[i][j];
            }
        Vec[] result = new Vec[image.Length];
        Array.Fill(result, sum / count);
        for (int scale = 4; scale >= 1; scale /= 2)
        {
            double reach = scale * sigma;
            var weights = Gaussian(keep, n, reach, edge: Edge.Zero);
            var red = Gaussian(masked[0], n, reach, edge: Edge.Zero);
            var green = Gaussian(masked[1], n, reach, edge: Edge.Zero);
            var blue = Gaussian(masked[2], n, reach, edge: Edge.Zero);
            for (int i = 0; i < result.Length; i++)
            {
                Vec near = new Vec(red[i], green[i], blue[i]) / Max(weights[i], 1e-9);
                result[i] = Model.Mix(result[i], near, Model.Sat(weights[i] / .02));
            }
        }
        return result;
    }

    internal static double Percentile(double[] sorted, double percent)
    {
        double at = (sorted.Length - 1) * (percent * .01);
        int index = (int)at;
        return Model.Mix(sorted[index], sorted[Min(index + 1, sorted.Length - 1)], at - index);
    }
}
