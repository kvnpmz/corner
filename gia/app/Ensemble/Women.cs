using static Gia.Model;
using static System.Math;

namespace Gia;

public static class Women
{
    public static void Dress(Mesh m, Figure figure, Pose p)
    {
        bool claire = figure.Key == "C";
        string locks = figure.Key + "locks", silk = claire ? "b52a44" : "188987", hem = claire ? "641431" : "0d4f60";
        using (m.At(p.H, p.R["head"]))
        {
            if (claire)
            {
                m.Ball((0,.105,-.102), (.078,.073,.073), "c88473", locks, 12, .8, 3);
                m.Tube([(-.06,.117,-.062), (0,.157,-.043), (.061,.12,-.068)], .007, "dba65e", "metal", 7, .6, 8);
            }
            for (int i = -1; i <= 1; i += 2)
            {
                for (int h = 0; h < 3; h++)
                    m.Tube([(-.023,.103 + h * .011,.055), (.024 * i,.09 + h * .012,.085),
                        (.061 * i,.072 + h * .011,.078), (.082 * i,.048 + h * .01,.046),
                        (.085 * i,.041 + h * .006,-.02), (.063 * i,.054,-.09)],
                        [.008,.012,.014,.01,.012,.001], h == 1 ? "f9d4c7" : "bb998a", locks, 5, .46, 3, cap: false);
                if (!claire) m.Ball((.056 * i,-.04,-.067), (.062,.145,.082), "d9bac3", locks, 10, .77, 3);
                double[] width = claire ? [.015,.02,.017,.012,.008,.001] : [.03,.035,.03,.03,.031,.02];
                m.Tube([(.029 * i,.12,.064), (.063 * i,.096,.073), (.079 * i,.055,.064), (.078 * i,.011,.061),
                    (.073 * i,-.041,.064), (.081 * i,-.108,.042)], width, "dbb094", locks, 7, .64, 3);
                m.Tube([(.032 * i,.122,.05), (.069 * i,.101,.063), (.089 * i,.078,.034), (.086 * i,.029,.028),
                    (.079 * i,-.044,.048)], [.018,.021,.017,.008,.001], "d79a87", locks, 7, .51, 3);
                m.Tube([(.085 * i,-.042,.02), (.087 * i,-.082,.026)], .002, "f6b448", "metal", 5, .6, 8);
                m.Ball((.087 * i,-.084,.025), (.007,.012,.007), "fff1bc", "metal", 6, .6, 8);
            }
        }
        var shoulder = p.S;
        var c = p.C;
        using (m.At(shoulder, c))
        {
            var lip = Array.ConvertAll(Figure.Neckband(0), q => q * .001);
            var bell = Array.ConvertAll(lip, q => new Vec(1.45,.54,1.26) * q + new Vec(0,-.009,-.008));
            m.Rings([bell, lip], silk, "cloth", .7, 8);
            m.Tube([.. lip, lip[0]], .004, "e2b270", "metal", 5, .4, 8, cap: false);
            m.Ball((0,-.009,.169), (.009,.014,.007), "ffe7a4", "metal", 8, .52, 8);
        }
        static Vec[] Hoop(Vec o, Mat r, double w, double h)
        {
            var ring = new Vec[20];
            for (int i = 0; i < 20; i++)
            {
                double a = i * PI / 10;
                ring[i] = o + r.TransformRow(new Vec(w * Sin(a), 0, h * Cos(a)));
            }
            return ring;
        }
        var rotation = p.R["root"];
        var hip = p.P["root"] + rotation * new Vec(0,.02,.044);
        var waist = Mix(hip, shoulder, .43) + c * new Vec(0,0,.015);
        var band = Hoop(waist, c, .148, .117);
        Vec[][] chest =
        [
            band,
            Hoop(shoulder + c * new Vec(0,-.19,.03), c, .152, .11),
            Hoop(shoulder + c * new Vec(0,-.096,.061), c, .178, .101),
            Hoop(shoulder + c * new Vec(0,.006,.042), c, .179, .108),
            Hoop(shoulder + c * new Vec(0,.045,.045), c, .168, .1),
            Hoop(shoulder + c * new Vec(0,.054,.048), c, .086, .069),
            Hoop(shoulder + c * new Vec(0,.035,.052), c, .05, .04)
        ];
        m.Rings(chest, silk, "cloth", .77, 8, (1.65, 1.32));
        m.Rings([Array.ConvertAll(band, q => q - c.Col(1) * .024 + (q - waist) * .06),
            Array.ConvertAll(band, q => q + c.Col(1) * .01 + (q - waist) * .06)], hem, "rib", .7, 8);
        foreach (var (s, side) in Bones.Sides)
        {
            Vec sh = p.P["upperarm01." + side], el = p.P["lowerarm01." + side], w = p.P["wrist." + side];
            Vec k = p.P["lowerleg01." + side], foot = p.P["foot." + side];
            m.Tube([sh - .044 * s * c.Col(0), sh, Mix(sh,el,.34), el, Mix(el,w,.45), w],
                [.062,.067,.055,.044,.042,.031], silk, "cloth", 9, .76, 8);
            m.Tube([Mix(el,w,.933), Mix(el,w,.96)], .034, "e7aa56", "metal", 8, .5, 8);
            m.Tube([k, Mix(k,foot,.44), foot], [.062,.06,.034], "663842", "cloth", 8, .7, 8);
            using var place = m.At(foot, p.R["foot." + side]);
            m.Ball((0,-.045,.055), (.053,.047,.121), "241529", "elm", 9, .56, 8);
            m.Ball((0,-.013,-.013), (.054,.048,.064), "301626", "elm", 8, .56, 8);
        }
        Vec knees = (p.P["lowerleg01.L"] + p.P["lowerleg01.R"]) * .5;
        Vec feet = (p.P["foot.L"] + p.P["foot.R"]) * .5;
        Vec up = (hip - knees).Unit, front = rotation.Col(2), across = rotation.Col(0);
        Vec[] Cloth(Vec o, Vec u, double r, double h)
        {
            var z = across.Cross(u).Unit;
            var ring = new Vec[20];
            for (int i = 0; i < ring.Length; i++)
            {
                double a = i * PI / 10;
                double pleat = 1 + .046 * Cos(8 * a + .1 * Sin(p.T * 6));
                ring[i] = o + (pleat * r * Sin(a)) * across + (pleat * h * Cos(a)) * z;
            }
            return ring;
        }
        double flare = p.Flare, span = Abs((p.P["foot.L"] - p.P["foot.R"]).Dot(front)) * flare;
        var bottom = Cloth(Mix(knees, feet, .58), knees - feet, .26 + .04 * flare, .18 + .285 * span + .039 * flare);
        Vec[][] skirt =
        [
            bottom,
            Cloth(Mix(knees,feet,.45), knees - feet, .25 + .04 * flare, .18 + .285 * span + .048 * flare),
            Cloth(knees, up + (knees - feet).Unit, .23 + .038 * flare, .158 + .226 * span + .04 * flare),
            Cloth(Mix(hip,knees,.62), up, .22 + .022 * flare, .131 + .047 * flare),
            Cloth(Mix(hip,knees,.27), up, .214, .144),
            Hoop(hip, rotation, .207, .156),
            Hoop(Mix(hip,waist,.55), c, .179, .133),
            band
        ];
        m.Rings(skirt, silk, "cloth", .58, 8, (3,3));
        m.Rings([bottom, Array.ConvertAll(bottom, q => q + (knees - feet).Unit * .016)], hem, "rib", .5, 8);
    }
}
