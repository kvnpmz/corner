using static Gia.Model;
using static System.Math;

namespace Gia;

/// A tie with a fixed knot and a blade following the deformed jacket front.
public sealed class Tie
{
    readonly string texture;
    readonly double front;
    readonly UV[] flat, chart;
    readonly double[] offset;
    readonly Face[] faces;
    readonly Rigid knot = new();

    public Tie(double lean = 1, string tex = "tie")
    {
        texture = tex;
        var ring = Figure.Neckband(4)[0];
        double top = Figure.Neckband(0)[0].Y + 1, low = ring.Y - 8;
        double back = Figure.Neckband(1)[0].Z - 5, face = ring.Z + 14;
        front = (face - 5) * .001;
        ReadOnlySpan<(double T, double Width, double Drift, double Twist)> blade =
            [(0,12,0,0), (40,22,3,7), (88,33,9,-11), (140,44,17,13), (194,51,25,-9), (244,51,31,8), (274,30,34,0)];
        flat = new UV[blade.Length * 3 + 1];
        chart = new UV[flat.Length];
        offset = new double[flat.Length];
        int index = 0;
        foreach (var (t, w, drift, twist) in blade)
            for (int k = -1; k <= 1; k++)
            {
                flat[index] = new UV(-5 + lean * drift + k * w, ring.Y - t) * .001;
                chart[index] = new(.5 + k * w / 105, 1 - (t + 22) / 330);
                offset[index++] = (2.5 + (k == 0 ? 2.2 : 0) + Max(0, k * lean * w * Sin(Rad(twist))) + .012 * t) * .001;
            }
        flat[^1] = new UV(-5 + lean * 36, ring.Y - 298) * .001;
        chart[^1] = new(.5, 1 - 322.0 / 330);
        offset[^1] = .007;
        var triangles = new List<Face>();
        for (int row = 0; row < blade.Length - 1; row++)
            for (int k = 0; k < 2; k++)
            {
                int i = row * 3 + k;
                triangles.Add(new(i + 3, i + 4, i + 1));
                triangles.Add(new(i + 3, i + 1, i));
            }
        int last = (blade.Length - 1) * 3;
        triangles.Add(new(flat.Length - 1, last + 1, last));
        triangles.Add(new(flat.Length - 1, last + 2, last + 1));
        faces = triangles.ToArray();
        Vec[] vertices =
        [
            (-27,top,face - 9), (17,top,face - 9), (9,low,face), (-19,low,face),
            (-27,top,back), (17,top,back), (9,low,back + 4), (-19,low,back + 4)
        ];
        UV[] uv = [(.28,.995), (.72,.995), (.64,.93), (.36,.93), (.2,.995), (.8,.995), (.72,.93), (.28,.93)];
        double[] tones = [1.36,1.17,.84,.98,.64,.59,.53,.52];
        Quad[] quads = [new(3,2,1,0), new(0,4,7,3), new(2,6,5,1), new(7,6,2,3), new(0,1,5,4)];
        knot.Add(Array.ConvertAll(vertices, q => q * .001), quads, uv, Array.ConvertAll(tones, x => new Vec(x)), texture, .3, 18);
    }

    public void Draw(Mesh m, Pose p)
    {
        double[] depth = Suit.CastOn(flat, p.Coat, p.ChestFaces);
        Vec[] points = new Vec[flat.Length];
        for (int i = 0; i < flat.Length; i++)
        {
            if (!double.IsFinite(depth[i])) throw new Failure("The tie has left the coat.");
            double z = depth[i] + offset[i];
            points[i] = new(flat[i].U, flat[i].V, i < 3 ? Max(z, front) : z);
        }
        using var place = m.At(p.S, p.C);
        m.Add(points, faces, chart, "ffffff", texture, .55, 18);
        knot.Draw(m);
    }
}
