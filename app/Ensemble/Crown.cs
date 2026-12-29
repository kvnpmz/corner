using static Gia.Model;
using static System.Math;

namespace Gia;

/// A paper crown cut to clear the hair and the head beneath it.
public sealed class Crown
{
    readonly Vec centre;
    readonly Mat tilt;
    readonly double[] theta, radius;
    readonly double tip, flare;
    readonly Rigid paper = new();
    public double Clear { get; }

    public Crown(Figure figure, Vec centre, Mat tilt, int points = 7, double band = 19, double valley = 50,
        double tip = 132, double flare = .2, double margin = 4, string tex = "paper")
    {
        this.centre = centre;
        this.tilt = tilt;
        this.tip = tip;
        this.flare = flare;
        int n = points * 2;
        if (n < 6) throw new ArgumentException("Give the crown at least three points.");
        Mesh scratch = new();
        figure.Hair(scratch, 0);
        var rot = tilt.T;
        var under = new List<Vec>();
        foreach (var parts in scratch.Batches.Values)
            foreach (var part in parts)
                for (int i = 0; i < part.Length; i += Packed.Stride)
                {
                    Vec q = new(part[i], part[i + 1], part[i + 2]);
                    under.Add(rot.TransformRow(q * 1000 - centre));
                }
        int hair = under.Count;
        foreach (var q in figure.Base) under.Add(rot.TransformRow(q * 1000 - centre));
        for (int i = 0; i < hair; i++)
        {
            Vec a = under[i], b = under[i % 3 == 0 ? i + 2 : i - 1];
            if (a.Y * b.Y < 0) under.Add(a + (b - a) * (a.Y / (a.Y - b.Y)));
        }
        theta = new double[n];
        double[] need = new double[n];
        for (int k = 0; k < n; k++) theta[k] = 2 * PI * k / n;
        foreach (var q in under)
        {
            if (q.Y <= -4 || q.Y >= tip) continue;
            double a = Atan2(q.X, q.Z), r = double.Hypot(q.X, q.Z) / (1 + flare * Max(q.Y, 0) / tip);
            for (int k = 0; k < n; k++)
                if (Abs(IEEERemainder(a - theta[k], 2 * PI)) < 1.2 * 2 * PI / n) need[k] = Max(need[k], r + margin);
        }
        radius = Fit(need, theta);
        double gap = need.Zip(radius, (a,b) => a - b).Max();
        for (int i = 0; i < n; i++) radius[i] += gap;
        Clear = radius.Zip(need, (a,b) => a - b + margin).Min();
        Cut(band, valley, tex);
    }

    /// The five least-squares columns are orthogonal on evenly spaced angles.
    static double[] Fit(double[] need, double[] theta)
    {
        double[] result = Enumerable.Repeat(need.Average(), need.Length).ToArray();
        for (int harmonic = 1; harmonic <= 2; harmonic++)
        {
            double cosine = 0, sine = 0;
            for (int i = 0; i < need.Length; i++)
            {
                cosine += Cos(harmonic * theta[i]) * need[i];
                sine += Sin(harmonic * theta[i]) * need[i];
            }
            for (int i = 0; i < result.Length; i++)
                result[i] += (cosine * Cos(harmonic * theta[i]) + sine * Sin(harmonic * theta[i])) * 2 / need.Length;
        }
        return result;
    }

    Vec Ring(double height, int k)
    {
        double r = radius[k] * (1 + flare * height / tip);
        return new Vec(r * Sin(theta[k]), height, r * Cos(theta[k])) * .001;
    }

    public void Draw(Mesh m, Pose p)
    {
        using var head = m.At(p.H, p.R["head"] * 1.055);
        using var place = m.At(centre * .001, tilt);
        paper.Draw(m);
    }

    void Cut(double band, double valley, string tex)
    {
        int n = theta.Length;
        Vec[] points = new Vec[2 * n], colours = new Vec[2 * n], gems = new Vec[2 * n];
        Quad[] faces = new Quad[n], corners = new Quad[n / 2];
        UV[] uv = new UV[4 * n];
        double Top(int k) => k % 2 == 1 ? tip : valley;
        for (int k = 0; k < n; k++)
        {
            int j = (k + 1) % n;
            points[k] = Ring(0, k);
            points[k + n] = Ring(Top(k), k);
            faces[k] = new(k, j, n + j, n + k);
            double u = 3.0 * k / n, end = u + 3.0 / n;
            uv[k * 4] = new(u, 0);
            uv[k * 4 + 1] = new(end, 0);
            uv[k * 4 + 2] = new(end, Top(j) / tip);
            uv[k * 4 + 3] = new(u, Top(k) / tip);
            colours[k] = new(.9);
            colours[k + n] = new(k % 2 == 1 ? 1.08 : .97);
        }
        paper.Add(points, faces, uv, colours, tex, .2, 19);
        for (int i = 1; i < n; i += 2)
        {
            Vec c = points[n + i], normal = (c * new Vec(1, 0, 1)).Unit;
            Vec side = Y.Cross(normal), up = (Y + flare * normal).Unit;
            int j = i / 2 * 4;
            gems[j] = c + up * .012;
            gems[j + 1] = c + side * .0055 + up * .0045;
            gems[j + 2] = c - up * .002;
            gems[j + 3] = c - side * .0055 + up * .0045;
            corners[i / 2] = new(j, j + 1, j + 2, j + 3);
        }
        paper.Add(gems, corners, Enumerable.Repeat(new UV(.5,.62), gems.Length).ToArray(), "ffe08a", tex, 0, 19.3);
        foreach (var (turn, stone) in new[] { (0.0, "1c8f77"), (2 * PI / 7, "c3202e"), (-2 * PI / 7, "c3202e") })
        {
            double step = (turn < 0 ? turn + 2 * PI : turn) * n / (2 * PI);
            int k = (int)step;
            double r = Mix(radius[k], radius[(k + 1) % n], step - k) * (1 + flare * band / tip);
            Vec normal = new(Sin(turn), 0, Cos(turn)), side = Y.Cross(normal);
            Vec c = (r + 1.5) * .001 * normal + band * .001 * Y;
            Vec[] jewel = [c + normal * .006, c + Y * .0125, c + side * .0085, c - Y * .0125, c - side * .0085, c - normal * .002];
            Face[] f = [new(0,1,2), new(0,2,3), new(0,3,4), new(0,4,1), new(5,2,1), new(5,3,2), new(5,4,3), new(5,1,4)];
            paper.Add(jewel, f, new UV[6], stone, "flat", 0, 19.3);
        }
    }
}
