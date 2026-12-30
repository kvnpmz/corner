using static System.Math;
using static Gia.Batch;
using static Gia.Rotation;

namespace Gia;

/// The first three actors, drawn on the indexed stage with articulated faces and the half-body wardrobe.
public static partial class Players
{
    public static readonly Vec Pivot = new(.007, .77, .061);

    public static Vec Skin(string key, bool oldCast = false) => key switch
    {
        "M" => (.976, .676, .528), "D" => (.99, .668, .503),
        "G" => oldCast ? (.71, .457, .349) : (.645, .398, .292),
        _ => throw new ArgumentOutOfRangeException(nameof(key))
    };

    public static Vec Fabric(string key) => key switch
    {
        "M" => (.155, .144, .17), "D" => (.314, .161, .234), "G" => (.93, .876, .774),
        _ => throw new ArgumentOutOfRangeException(nameof(key))
    };

    public sealed partial class Actor
    {
        public string Role { get; set; }
        public string Key { get; }
        public bool OldCast { get; }
        public Cast Rig { get; }
        public LegacyPart Legs { get; }
        public Vec Base { get; }
        public Vec Lip { get; set; }
        public Vec Complexion { get; set; }
        public Dictionary<string, RawMap> Maps { get; } = [];
        readonly HairGrid hair;

        public Actor(string key, bool repair = true, bool deepen = true, bool oldCast = false)
        {
            Key = Role = key;
            OldCast = oldCast;
            Complexion = Skin(key);
            Lip = key switch
            {
                "D" => (.76, .325, .273), "G" => (.469, .214, .162), _ => (.703, .36, .292)
            };
            if (key == "G" && deepen)
            {
                Complexion *= new Vec(.88, .865, .87);
                Lip *= new Vec(.91, .90, .905);
            }
            Rig = new Cast(key);
            hair = Hair(key, Rig.Geo[0].Points, oldCast);
            Maps[key + "0"] = Repaint(Rig.Images[0], key, repair, deepen, oldCast);
            Maps[key + "2"] = Maps[key + "3"] = SeriesEyes.Eyes(key);
            Maps[key + "6"] = Rig.Images[6];
            var (bones, skin) = Rig.Pose("Idle");
            Legs = Rig.Deform(6, skin);
            Base = bones["head"].P;
        }

        static float Fade(float x)
        {
            x = Clamp(x, 0, 1);
            return x * x * (3 - 2 * x);
        }

        static float Soft(float x) => MathF.Exp(-x * x);

        /// Apply the expression and gaze in local portrait coordinates before placing the head.
        public void Head(Batch b, Vec h, Mat r, double jaw = 0, double smile = 0, double blink = 0,
            double brow = 0, UV gaze = default, double hiss = 0, double sway = 0, double rounding = 0, double wide = 0)
        {
            bool d = Key == "D";
            double mx = d ? .007 : .005, my = d ? .741 : .745, mz = d ? .174 : .155;
            if (d) blink = .12 + .88 * blink;
            var (p, n, uv, faces) = Rig.Geo[0];
            var shown = faces.Where(f => p[f.A].Y > .669f && p[f.B].Y > .669f && p[f.C].Y > .669f).ToArray();
            var colors = new Vec[p.Length];
            var face = new Vec[p.Length];
            Vec World(Vec point) => r.TransformRow(point - Pivot) + h;
            for (int i = 0; i < p.Length; i++)
            {
                float x = (float)p[i].X, y = (float)p[i].Y, z = (float)p[i].Z;
                float dx = x - (float)mx, dy = y - (float)my;
                float edge = dx / .044f;
                float mouth = Fade((z - (float)mz + .063f) / .04f) * Soft(edge * edge);
                float pull = Soft(dy / .023f) * mouth;
                float py = y + (float)(smile * .008) * pull * Soft((Abs(dx) - .026f) / .014f);
                float px = x + (float)(smile * .24 + .15 * wide - .22 * rounding) * pull * dx;
                float pz = z + (float)(.005 * rounding) * pull;
                py -= (float)(jaw * .013) * mouth * Fade((.001f - dy) / .006f);
                pz -= (float)(jaw * .005) * mouth * Fade(-dy / .014f);
                py += (float)(smile * .004) * Soft((Abs(dx) - .043f) / .02f) * Soft((dy - .033f) / .024f) * Fade((z - .082f) / .02f);
                if (Key == "G")
                {
                    px += .084f * dx * Soft((y - .723f) / .035f) * Fade((Abs(dx) - .02f) / .032f);
                    py -= .003f * Soft((y - .707f) / .019f);
                }
                if (d)
                {
                    px -= .087f * dx * Soft((y - .731f) / .036f);
                    pz -= .0045f * Soft((y - .78f) / .021f) * Soft(dx / .017f);
                    py += .004f * Soft((y - .693f) / .019f) * Fade((z - .096f) / .035f);
                    py += .002f * Soft((y - .782f) / .017f) * Fade((z - .13f) / .03f);
                }
                float e = y - (d ? .810f : .816f) + .051f * dx;
                float lid = Soft((Abs(dx) - .031f) / .017f) * Fade((z - .086f - (d ? .022f : 0)) / .027f);
                py -= (float)blink * lid * Clamp(e / .006f, -1, 1) * .0081f * Soft(e / .016f);
                py += (float)(brow * .0072) * lid * Soft((e - .024f) / .014f) * (1 - .47f * Sign(dx));
                float color = 1 - .22f * Soft((y - .675f) / .036f) - .13f * Soft((y - .868f) / .021f);
                color += (.081f * Soft((Abs(dx) - .044f) / .018f) * Soft((y - .788f) / .016f)
                    - .075f * Soft((y - .809f) / .009f) * Soft((Abs(dx) - .038f) / .023f)
                    - .06f * Soft((Abs(dx) - .054f) / .022f) * Soft((y - .754f) / .017f)) * Fade((z - .07f) / .035f);
                float neck = Fade((.728f - y) / .046f) * (1 - Fade((z - .088f) / .035f));
                px = (float)mx + (px - (float)mx) * (1 - .85f * neck);
                pz = .037f + (pz - .037f) * (1 - .85f * neck);
                float scalp = Fade((y - .847f) / .031f);
                px -= .054f * dx * scalp;
                py -= .006f * scalp;
                if (!d)
                {
                    px -= .066f * dx * Fade((y - .803f) / .064f);
                    py -= .008f * Fade((y - .875f) / .05f);
                    pz -= .006f * Soft(dx / .083f) * scalp * Fade((z - .042f) / .068f);
                }
                else
                {
                    py += .007f * Fade((.728f - y) / .045f);
                    px += dx * .033f * Soft((y - .762f) / .041f);
                }
                py += .0025f * Soft((y - .706f) / .017f) * Fade((z - .066f) / .035f);
                colors[i] = new Vec(color);
                face[i] = World((px, py, pz));
            }
            b.Add(face, n.Select(r.TransformRow).ToArray(), uv, shown, colors, Role+"0", 1);
            foreach (int k in new[] { 2, 3 })
            {
                var eye = Rig.Geo[k];
                var points = new Vec[eye.Points.Length];
                var map = new UV[points.Length];
                float cx = 0, cy = 0, cz = 0;
                foreach (var point in eye.Points)
                {
                    cx += (float)point.X;
                    cy += (float)point.Y;
                    cz += (float)point.Z;
                }
                cx /= points.Length;
                cy /= points.Length;
                cz /= points.Length;
                for (int i = 0; i < points.Length; i++)
                {
                    float x = (float)eye.Points[i].X - cx, y = (float)eye.Points[i].Y - cy, z = (float)eye.Points[i].Z - cz;
                    map[i] = new((x - gaze.U * .00034) * 28 + .5 - (d ? 0 : 28 * (k == 2 ? .0011 : -.00165)),
                        (y - (gaze.V * .000224 - .0002)) * -28 + .5);
                    float curve = 1 - .21f * Min(1, x / .014f * (x / .014f));
                    y *= (float)(1 - .98 * blink) * curve;
                    y -= (float)(.0011 * blink) * curve;
                    z -= (float)(.003 * blink);
                    points[i] = World((x + cx, y + cy, z + cz));
                }
                b.Add(points, eye.Normals.Select(r.TransformRow).ToArray(), map, eye.Faces, (1, .86, .84), Role + k, 2);
            }
            Mouth(b, World, r.Col(2), mx, my, mz, jaw, smile, hiss, rounding, wide);
            Locks(b, World, r, sway);
        }

        void Mouth(Batch b, Func<Vec, Vec> world, Vec normal, double mx, double my, double mz, double jaw,
            double smile, double hiss, double rounding, double wide)
        {
            bool d = Key == "D";
            double visibility = Smooth((jaw + Max(0, smile) * .24 - .08) / .24);
            double bite = .056 + Min(.45, Max(0, smile) * .17 + jaw * .214 + hiss * .31 + wide * .12 - .05 * rounding);
            var points = Enumerable.Range(0, 6).Select(_ => new Vec[34]).ToArray();
            var colors = Enumerable.Range(0, 6).Select(_ => new Vec[34]).ToArray();
            var normals = Enumerable.Repeat(normal, 34).ToArray();
            for (int i = 0; i < 17; i++)
            {
                double a = At(i, 17, -1, 1);
                double x = a * (1 - .32 * rounding + .18 * wide) * (.0218 + .0049 * smile + .0016 * hiss - .0027 * jaw * (1 - hiss));
                double y = my + smile * .0076 * a * a - .00037 * a * a + .0005;
                double z = mz + .001 + .007 * rounding - (d ? .0105 : .0107) * a * a;
                double curve = Pow(1 - a * a, .66);
                double cupid = Bell((Abs(a) - .255) / .19);
                double height = (.00030 + .014 * jaw + .00068 * Max(smile, 0)) * curve;
                double upper = y + .12 * height + .00065 * cupid;
                double lower = y - height - .00023;
                double side = .72 + .28 * curve - .06 * Pow(Max(0, Cos(20 * a)), 4);
                var ivory = (new Vec(.14, .046, .034) + new Vec(.655, .651, .583) * visibility) * side;
                double outer = (.0031 + .0014 * cupid + (d ? .00065 : 0)) * curve;
                double edge = lower - (.00275 + (d ? .001 : 0)) * curve;
                void Strip(int k, double y0, double y1, double z0, double z1, Vec c0, Vec c1)
                {
                    points[k][i] = world((x + mx, y0, z + z0));
                    points[k][i+17] = world((x + mx, y1, z + z1));
                    colors[k][i] = c0;
                    colors[k][i+17] = c1;
                }
                Strip(0, upper, lower, .0011, .0011, (.106, .034, .026), (.185, .041, .042));
                Strip(1, upper - .018 * height, upper - height * bite * (1 - .49 * a * a), .00125, .0015, ivory * .62, ivory);
                Strip(2, lower + height * jaw * .164, lower, .0016, .0014, (.29, .085, .089), (.255, .058, .048));
                Strip(3, upper + outer, upper, .0001, .0019, Lip * .845, Lip * .628);
                Strip(4, lower, edge, .00185, .0025, Lip * .805, Lip * 1.104);
                Strip(5, edge, lower - (.0053 + (d ? .0012 : 0)) * curve, .0025, -.002, Lip * 1.104, Lip * .773);
            }
            for (int j = 0; j < points.Length; j++) b.Grid(points[j], 17, colors[j], m: j < 3 ? 2 : 0, n: normals);
        }
    }
}
