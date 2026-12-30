using static Gia.Model;
using static Gia.Bones;
using static System.Math;

namespace Gia;

public sealed partial class Figure
{
    internal const int N = 42;
    internal static readonly double[] Angle = Angles();
    internal static readonly double[] Sn = Array.ConvertAll(Angle, Sin), Cs = Array.ConvertAll(Angle, Cos);
    static readonly Vec[][] Bands = Enumerable.Range(0, 5).Select(Neckband).ToArray();

    static double[] Angles()
    {
        double[] phi = [0, 10, 20, 30, 40, 50, 60, 68, 75, 82, 90, 98, 106, 114, 122, 130, 138, 146, 154, 163, 171, 180];
        return phi.Concat(phi[1..^1].Reverse().Select(x => -x)).Select(Rad).ToArray();
    }

    internal static Vec[] Neckband(int index)
    {
        ReadOnlySpan<(double Width, double Drop, double Depth)> settings =
            [(72, 0, 0), (76, -1.5, 3), (79, 2, 6), (82, 26, 8), (84, 40, 10)];
        var (w, drop, depth) = settings[index];
        Vec[] ring = new Vec[N];
        for (int i = 0; i < N; i++)
        {
            double a = Angle[i], s = Sn[i], c = Cs[i], front = Max(c, 0);
            double x = -5 + w * s + 1.8 * Sin(3 * a);
            double y = 84 - 24 * c - 6 * front * front;
            y -= drop * (.12 + .88 * Pow(front, 3.4));
            y += 1.4 * Sin(3 * a + .37) + 1.8 * s;
            ring[i] = new(x, y, 51 + (82 + depth) * c - .056 * drop);
        }
        return ring;
    }

    public Vec[] Expression(Pose p)
    {
        double lid = p.Blink;
        if (Key == "M") lid += (1 - lid) * (.098 + .021 * Cos(1.6 * p.T));
        Vec[] open = Rig.Mouth["open"], purse = Rig.Mouth["pursing"], wide = Rig.Mouth["parling"], later = Rig.Mouth["part-later"];
        var result = new Vec[Base.Length];
        for (int i = 0; i < result.Length; i++)
        {
            var (x, y, z) = Base[i];
            double asym = .8 + .25 * Ease((-x + .015) / .035);
            Vec point = Base[i] + close[i] * lid + p.Smile * asym * smile[i] + p.Brow * brow[i]
                + .25 * p.Brow * inner[i] + (-.215 + .52 * p.Smile) * (1 - lid) * squint[i];
            point = Fit(point, x, y, z, p.Brow);
            if (Key == "M")
            {
                point += inner[i] * (.14 + .22 * p.Brow);
                point += brow[i] * (.99 * p.Arch) * Ease((x + .008) / .038);
            }
            if (Key == "C") point += brow[i] * p.Arch * Ease((x + .024) / .044);
            if (!p.Rail)
                point += .364 * p.Talk * open[i] + .38 * p.Round * purse[i] + .21 * p.Wide * wide[i] + .065 * p.Talk * later[i];
            result[i] = point;
        }
        FinishExpression?.Invoke(p, result);
        return result;
    }

    Vec Fit(Vec point, double x, double y, double z, double brow)
    {
        var (u, v, w) = point;
        if (Design.Fit is "shape" or "bob")
        {
            u *= 1 - .235 * Ease((-y - .03) / .065) * Ease((z + .035) / .085);
            w -= .008 * Ease((z - .093) / .023) * Gauss((y + .037) / .019);
            v += .009 * Ease((-y - .076) / .041) + .004 * Gauss((y - .021) / .015);
            v += .002 * brow * Gauss((x + .03) / .025);
            if (Design.Fit == "bob")
            {
                u *= 1 + .08 * Ease((-y - .008) / .06);
                v *= 1 - .018 * Ease((-y - .01) / .07);
            }
        }
        else
        {
            u *= 1 + .093 * Gauss((y + .077) / .026) * Ease((z + .011) / .069);
            w -= .006 * Ease((z - .094) / .018) * Gauss((y + .04) / .021);
            v += .005 * Ease((-y - .078) / .035);
            u *= 1 + .052 * Gauss((y + .003) / .016) * Ease((z - .045) / .021);
            v += .003 * brow * Gauss((y - .017) / .014) * Gauss((x + .031) / .022) * Ease((z - .05) / .018);
            u *= 1 + .066 * Ease((Abs(x) - .066) / .015);
        }
        return new(u, v, w);
    }

    sealed record Neck(Vec[] Offset, ProfileRow[] Profiles, Face[] Faces, UV[] UV, Vec[] Colours, double[] Tags);
    sealed record ProfileRow(double X, double Y, Vec[] End, Vec[] Bottom, Vec[] Detail);

    Neck MakeNeck(Npz data)
    {
        int count = Base.Length;
        var bottom = Bands[0];
        Vec[] offset = new Vec[N], end = new Vec[N];
        for (int i = 0; i < N; i++)
        {
            offset[i] = new(-3 * Sn[i], -21 + 5 * Cs[i], -13 - 2 * Cs[i]);
            end[i] = bottom[i] + new Vec(-18 * Sn[i], 13 + 6 * Cs[i] * Cs[i], 15 - 7 * Cs[i]);
        }
        double[] bands = [.18, .43, .72, 1];
        int[] indices = edge;
        var faces = data["faces"].Faces().ToList();
        var uv = data["uv"].UVs().Select(co => co with { V = 1 - co.V }).ToList();
        var colours = Rest.Select(r => r * 1000).ToList();
        var tags = Enumerable.Repeat((double)Design.Face, count).ToList();
        var profiles = new ProfileRow[bands.Length];
        for (int row = 0; row < bands.Length; row++)
        {
            double u = bands[row], a = 1 - u;
            var profile = profiles[row] = new(a * a * a, 3 * u * a * a, new Vec[N], new Vec[N], new Vec[N]);
            var more = Enumerable.Range(count + row * N, N).ToArray();
            var quads = new Quad[N];
            for (int i = 0; i < N; i++)
            {
                double ridge = Gauss((Abs(Angle[i]) - 1.62 + .991 * u) / .247);
                double detail = Sin(PI * u) * (.82 * Cos(5 * Angle[i]) + 3.5 * ridge);
                profile.End[i] = 3 * u * u * a * end[i];
                profile.Bottom[i] = u * u * u * bottom[i];
                profile.Detail[i] = detail * new Vec(Sn[i], 0, Cs[i]);
                colours.Add(Mix(Rest[edge[i]] * 1000, new Vec(70 * Sn[i], -183, 69 * Cs[i] - 21), u));
                tags.Add(Design.Face + .4 * u);
                int j = (i + 1) % N;
                quads[i] = new(more[i], more[j], indices[j], indices[i]);
            }
            faces.AddRange(Tri(quads));
            uv.AddRange(new UV[N * 6]);
            indices = more;
        }
        return new(offset, profiles, faces.ToArray(), uv.ToArray(), colours.ToArray(), tags.ToArray());
    }

    /// Place the neck in chest space, then join it to the same rim the jaw uses.
    public void Throat(Mesh m, Vec[] head, Vec s, Mat r)
    {
        var points = new Vec[head.Length + neck.Profiles.Length * N];
        head.CopyTo(points, 0);
        var inv = Inverse(m.Rot);
        var rt = r.T;
        for (int i = 0; i < N; i++)
        {
            Vec a = rt.TransformRow(m.Rot.TransformRow(head[edge[i]]) + (m.Pos - s)) * 1000;
            Vec start = a + neck.Offset[i];
            int j = head.Length + i;
            foreach (var row in neck.Profiles)
            {
                Vec ring = row.X * a + row.Y * start + row.End[i] + row.Bottom[i] + row.Detail[i];
                points[j] = inv.TransformRow(r.TransformRow(ring * .001) + (s - m.Pos));
                j += N;
            }
        }
        m.Add(points, neck.Faces, neck.UV, neck.Colours, Design.HeadMap, .85, neck.Tags);
    }

    static (Rigid Upper, Rigid Tongue) MakeMouth(Vec shift)
    {
        void Strip(Mesh m, double xs, double[] depth, (double Y, int K, double Z, string Colour)[] rows)
        {
            var points = new Vec[depth.Length * rows.Length];
            var tint = new Vec[points.Length];
            int index = 0;
            foreach (var (y, k, z, colour) in rows)
                for (int i = 0; i < depth.Length; i++)
                {
                    double x = -xs + 2 * xs / (depth.Length - 1) * i;
                    points[index] = (new Vec(x, y + k * x * x / 300, depth[i] + z) + shift) * .001;
                    tint[index++] = Col(colour) * (1 - .44 * (x / xs) * (x / xs));
                }
            Surface(m, points, depth.Length, new UV[points.Length], tint, "flat", -4);
        }
        Rigid top = new(), bottom = new();
        Strip(top, 30, [69,78,81,78,69], [(-96,1,-6,"210f12"), (-74,1,0,"291115"), (-54,0,-1,"150c11")]);
        Strip(top, 20, [81,86,89,90,89,86,81], [(-73.6,2,0,"c79b75"), (-66,1,-.3,"78533a")]);
        Strip(bottom, 18, [78,82,84,85,84,82,78], [(-84,0,1,"401b19"), (-75,1,0,"863e35")]);
        return (top, bottom);
    }

    public void Mouth(Mesh m, Pose p)
    {
        upper.Draw(m);
        var pivot = Rig.Head["jaw"] / 1.055;
        var hinge = p.R["head"].T * p.R["jaw"];
        using (m.At(pivot - hinge * pivot, hinge)) tongue.Draw(m);
    }

    sealed record Globe(Vec[] Points, Face[] Faces, Vec[] Normals, UV[] UV)
    {
        internal static Globe Make(double depth, Vec radii, int sides, params double[] angles)
        {
            int n = angles.Length;
            var points = new Vec[1 + n * sides];
            var normals = new Vec[points.Length];
            var faces = new Face[(2 * n - 1) * sides];
            points[0] = Z * radii + depth * Z;
            normals[0] = (Z / radii).Unit;
            for (int row = 0; row < n; row++)
                for (int i = 0; i < sides; i++)
                {
                    double theta = 2 * PI * i / sides, phi = Rad(angles[row]);
                    Vec direction = new(Cos(theta) * Sin(phi), Sin(theta) * Sin(phi), Cos(phi));
                    int j = row * sides + 1 + i, k = row * sides + 1 + (i + 1) % sides;
                    points[j] = direction * radii + depth * Z;
                    normals[j] = (direction / radii).Unit;
                    if (row == 0) faces[i] = new(0, j, k);
                    else
                    {
                        faces[(2 * row - 1) * sides + i] = new(j - sides, j, k);
                        faces[2 * row * sides + i] = new(j - sides, k, k - sides);
                    }
                }
            return new(points, faces, normals, new UV[points.Length]);
        }

        internal void Draw(Mesh m, Paint colour, double tag = 5, string tex = "flat", UV[]? chart = null) =>
            m.Add(Points, Faces, chart ?? UV, colour, tex, spec: tag, n: Normals);
    }

    static readonly Globe White = Globe.Make(0, (.0169, .0146, .0154), 12, 22, 43, 66, 104);
    static readonly Globe Iris = Globe.Make(.01375, (.0074, .0067, .00206), 12, 45, 90);
    static readonly Globe Pupil = Globe.Make(.01525, (.0045, .004, .00094), 10, 45, 90);
    static readonly Globe Glint = Globe.Make(0, new Vec(.00083), 8, 90);

    public void Eyes(Mesh m, Pose p, double scale = 28)
    {
        for (int s = -1; s <= 1; s += 2)
        {
            Vec center = Eye * new Vec(1.052 * s, 1, 1) + new Vec(0, -.0014, .0001 - .002 * p.Blink);
            using var scope = m.At(center);
            var turn = Ry(p.Gaze + 10 * s) * Rx(-p.Look);
            if (Design.EyeMap == null)
            {
                White.Draw(m, "967560");
                using var gaze = m.At(O, turn);
                Iris.Draw(m, "40251a");
                Pupil.Draw(m, "170f10");
                using (m.At((-.0023, .0023, .01594))) Glint.Draw(m, "d3aa79", -1);
            }
            else
            {
                var uv = new UV[White.Points.Length];
                var r = turn.T;
                for (int i = 0; i < uv.Length; i++)
                {
                    var q = r.TransformRow(White.Points[i]);
                    uv[i] = new(.5 + scale * q.X, .5 + scale * q.Y);
                }
                White.Draw(m, (1, .86, .84), 15, Design.EyeMap, uv);
            }
        }
    }

    sealed record HandMesh(Vec[] Rest, RigWeights Weights, UV[] UV, Face[] Faces, double[] Colour);

    static readonly Lazy<Dictionary<string, HandMesh>> HandData = new(() =>
    {
        var d = Rig.Hands;
        return Sides.ToDictionary(x => x.Side, x =>
        {
            string side = x.Side;
            return new HandMesh(d[side + "xyz"].Vectors(), new(d[side + "weight"].Singles(), Rig.Names.Length),
                Array.ConvertAll(d[side + "uv"].UVs(), xy => xy * .63), d[side + "faces"].Faces(), d[side + "color"].Doubles());
        });
    });

    public void DrawHands(Mesh m, Pose p)
    {
        var matrices = Rig.Matrices(p.R, p.P);
        foreach (var (s, side) in Sides)
        {
            var data = HandData.Value[side];
            var q = Rig.Skin(p.R, p.P, data.Rest, data.Weights, matrices).Points;
            var wrist = p.P["wrist." + side];
            for (int i = 0; i < q.Length; i++) q[i] = Mix(wrist, q[i], .84);
            p.Touch?.Invoke(side, q);
            var colour = Col(Design.Hand);
            var tint = new Vec[q.Length];
            for (int i = 0; i < q.Length; i++) tint[i] = data.Colour[i] * colour * (p.Rail && s < 0 ? .68 : 1);
            m.Add(q, data.Faces, data.UV, tint, Design.SkinMap, .72, 5);
        }
        if (!Design.Ring) return;
        const string bone = "finger4-1.L";
        var center = p.P[bone] + p.R[bone] * Rig.Hands["ring"].Vectors()[0];
        var axis = p.R[bone] * (Rig.Tail[bone] - Rig.Head[bone]).Unit;
        center = Mix(p.P["wrist.L"], center, .84);
        m.Tube([center - axis * .0036, center + axis * .0036], .0108, "dfb469", "metal", 11, .6, 5,
            tile: (.16, .08), cap: false);
    }
}
