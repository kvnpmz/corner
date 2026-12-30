using System.Collections.Concurrent;
using static Gia.Model;
using static System.Math;

namespace Gia;

/// Painted pedestrians and traffic, anchored to local coordinates.
public static partial class StreetLife
{
    public const string Iron = "333042", Cream = "ffe3b4";
    static readonly string[] Coats = ["af452d","17616d","e3b04b","813246","415a7f","ac8668","64814f","f7e9ce","43395c"];
    static readonly string[] Hair = ["432226","26161d","653a22","b68148","211823","9e6541","666060"];
    static readonly string[] Skin = ["c8754d","a76243","e09967","ea966d","824531","b67358","f2ad76"];
    static readonly int[] Sides = [-1,1];
    static readonly ConcurrentDictionary<(string,int),Dictionary<string,float[]>> Pieces = new();

    public static Dictionary<string,PaintMap> Maps()
    {
        var paint = new Painter(2044);
        var data = Art.Read(Files.Inside(Program.Home,"library","tex","corrugated.png"));
        var maps = new Dictionary<string,PaintMap> { ["ribs"] = paint.Mineral(data,128,.125) };
        const int n = 96;
        foreach (string name in new[]{"skinwash","thread"})
        {
            var wash = paint.Wash(n,l:.084)*paint.Wash(n,l:.054);
            if (name == "thread")
                for (int i = 0; i < wash.Data.Length; i++)
                    wash.Data[i] = (float)(wash.Data[i]*(i%n%13 < 2 || i/n%14 < 2 ? .82 : 1.06));
            maps[name] = wash.Rgb();
        }
        return maps;
    }

    public static void Box(Mesh m, double x,double y,double z,double w,double h,double d,string c,string t="plaster",
                           double tag=-18, Mat? rot=null,double scale=1) => m.Box((x,y,z),(w,h,d),c,t,scale,tag,rot:rot);
    public static void Pole(Mesh m,Vec a,Vec b,double r,string c=Iron,string t="metal",int s=6) =>
        m.Tube([a,b],r,c,t,s,.07,-18);
    public static void Pole(Mesh m,Vec a,Vec b,double[] r,string c=Iron,string t="metal",int s=6) =>
        m.Tube([a,b],r,c,t,s,.07,-18);
    static string Cloth(int i) => Coats[(i+i/9*2)%9];

    static Dictionary<string,float[]> Cut(string kind,int id,Action<Mesh> build) =>
        Pieces.GetOrAdd((kind,id),_ => { var m = new Mesh(); build(m); return m.Pack(); });

    /// Place a cached figure or vehicle, transforming normals by the inverse transpose.
    public static void Place(Mesh m, IReadOnlyDictionary<string,float[]> pack, Vec at, Mat? rot = null)
    {
        Vec p = m.Pos + m.Rot*at;
        Mat r = rot.HasValue ? m.Rot*rot.Value : m.Rot;
        var x = r.R1.Cross(r.R2);
        double det = x.Dot(r.R0);
        if (det == 0) throw new Failure("street: placement has no inverse");
        var invT = new Mat(x,r.R2.Cross(r.R0),r.R0.Cross(r.R1))/det;
        foreach (var (tex,vertices) in pack)
        {
            var v = (float[])vertices.Clone();
            for (int i = 0; i < v.Length; i+=Packed.Stride)
            {
                var point = r.TransformRow(new(v[i],v[i+1],v[i+2]))+p;
                var normal = invT.TransformRow(new(v[i+3],v[i+4],v[i+5])).Unit;
                v[i] = (float)point.X; v[i+1] = (float)point.Y; v[i+2] = (float)point.Z;
                v[i+3] = (float)normal.X; v[i+4] = (float)normal.Y; v[i+5] = (float)normal.Z;
            }
            m.Append(tex,v);
        }
    }

    static Dictionary<string,float[]> Head(int i) => Cut("head",i,m =>
    {
        string skin = Skin[i%7], hair = i == 9 ? "ab7838" : Hair[i%7];
        m.Lathe(O,new Profile[]{(-.121,.023,.038,0,.046),(-.104,.059,.074,0,.021),(-.065,.082,.088,0,.015),
            (-.015,.09,.102),(.048,.087,.097),(.092,.069,.076),(.106,0,0)},skin,"skinwash",10,.08,-18);
        foreach (int s in Sides)
            foreach (var (x,y,z,w,h,c,tilt) in new[]{
                (.035,.017,.097,.053,.012,hair,9),(.056,.018,.089,.023,.008,hair,-14),
                (.034,.002,.098,.043,.015,"643324",5),(.033,.001,.100,.032,.009,"f7d8bc",4),
                (.03,.001,.102,.011,.012,"261520",0),(.041,-.009,.096,.029,.004,"8a4837",-3),
                (.048,-.024,.091,.032,.008,skin,19),(.089,-.024,0d,.024,.056,skin,7)})
                Box(m,s*x,y,z,w,h,.009,c,"skinwash",rot:Ry(s*17)*Rz(s*tilt));
        Pole(m,(0,.012,.094),(0,-.04,.123),[.009,.017],skin,"skinwash",5);
        Box(m,0,-.048,.112,.03,.006,.012,"652f24","skinwash");
        Box(m,0,-.071,.105,.058,.009,.006,"512226","skinwash");
        Box(m,.003,-.079,.103,.039,.006,.007,"bc6544","skinwash");
        m.Ball((0,.066,-.012),(.103,.064,.117),hair,"locks",8,.02,-18);
        for (int j = 0; j < 12; j++)
        {
            double a = 2*PI*j/12;
            double y = .04-.05*(1-Cos(a))-(i%6 == 0 && Cos(a) < .5 ? .17 : 0);
            Pole(m,(.056*Sin(a),.103+.013*Sin(j*15),.057*Cos(a)),
                (.097*Sin(a+.17),y+.011*Sin(1.7*j),.11*Cos(a)),[.051,.016],hair,"locks",5);
        }
        foreach (int s in Sides)
        {
            Box(m,.047*s,-.024,.091,.041,.009,.01,"bd714f","skinwash",rot:Ry(21*s)*Rz(17*s));
            Box(m,.031*s,.007,.104,.042,.004,.006,"552729","skinwash",rot:Ry(12*s)*Rz(5*s));
            Box(m,.033*s,.001,.106,.014,.011,.005,"3c1b1c","skinwash");
            Box(m,.032*s,.003,.109,.004,.004,.002,"f4d2a9","skinwash");
            for (int j = 0; j < 3; j++)
                Pole(m,(.029*s,.094-.009*j,.051+.007*j),(s*(.072+j*.008),.05-.013*j,.077-.011*j),[.025,.007],hair,"locks",5);
        }
        if (i == 7)
            m.Lathe(O,new Profile[]{(.036,.106),(.096,.108),(.104,.132),(.169,.127),(.178,.01)},"ede3c8","cloth",9,spec:-18);
    });

    static Dictionary<string,float[]> Torso(int i) => Cut("torso",i,m =>
    {
        m.Lathe(O,new Profile[]{(-.072,.164,.123),(.13,.142,.106),(.38,.189,.127),(.478,.21,.108),(.528,.075,.071)},
            Cloth(i),"thread",8,.09,-18,(2,1.8));
        Pole(m,(0,.472,0),(0,.61,.01),.067,Skin[i%7],"skinwash");
        foreach (int s in Sides)
            Box(m,.056*s,.457,.106,.093,.154,.022,i%2 != 0 ? Cream : Iron,"thread",rot:Rz(-s*32));
        Box(m,0,.032,0,.332,.044,.248,Iron,"elm");
        if (i == 7)
        {
            Box(m,0,.113,.123,.268,.58,.023,"ece6cd","thread");
            Box(m,0,.035,.145,.317,.052,.02,"a33829","thread");
        }
    });

    static Dictionary<string,float[]> Arm(int i,int s) => Cut(s < 0 ? "arm-" : "arm+",i,m =>
    {
        Pole(m,O,(.043*s,-.284,-.015),[.074,.056],Cloth(i),"thread");
        Pole(m,(.043*s,-.284,-.015),(.061*s,-.512,.081),[.057,.043],Cloth(i),"thread");
        m.Ball((.061*s,-.554,.088),(.038,.067,.051),Skin[i%7],"skinwash",6,.07,-18);
        if (i != 0) return;
        foreach (int j in Sides) Pole(m,(.061*s,-.555,.088),(.072*s,-.692,.09+j*.086),.008);
        Box(m,.072*s,-.822,.09,.168,.307,.27,s > 0 ? "dea95e" : "337677","thread");
        Box(m,.072*s,-.72,.09,.171,.023,.271,"faf0cf","thread");
    });

    static Dictionary<string,float[]> Shoe(int i) => Cut("shoe",i%3,m =>
    {
        Box(m,0,-.038,.053,.124,.10,.257,i%3 != 0 ? "332129" : "e6c596","elm");
        Box(m,0,-.077,.053,.13,.027,.262,"291e29","elm");
    });

    static Dictionary<string,float[]> Pants(int i,bool upper) => Cut(upper ? "upper" : "lower",i%3,m =>
    {
        string c = new[]{"393449","6a5240","354860"}[i%3];
        Pole(m,O,-Y,upper ? [.098,.073] : [.074,.06],c,"thread",7);
    });

    static void Leg(Mesh m,int i,Vec hip,Vec foot)
    {
        Vec dz = foot-hip;
        Vec k = (hip+foot)*.5 + new Vec(0,dz.Z,-dz.Y).Unit*Sqrt(Max(0,.436*.436-dz.LengthSquared/4));
        foreach (var (a,t,up) in new[]{(hip,k,true),(k,foot,false)})
        {
            Vec d = t-a;
            Place(m,Pants(i,up),a,Align(-d)*new Mat(X,Y*d.Length,Z));
        }
        Place(m,Shoe(i),foot);
    }

    /// Advance the hips continuously while keeping each foot planted between swings.
    public static void Walker(Mesh m,int i,double f,Vec at,double angle=0,bool still=false,double period=32,
                              Func<double,double>? sideways=null)
    {
        if ((uint)i >= 255 || !(period > 0)) throw new Failure("expected a walker ID in 0..254 and a positive period");
        double size = .935+.034*(i%5), stride = 1.14+.097*(i%4), phase = f/period+.381*i;
        double shift = sideways?.Invoke(f) ?? 0, travel = still ? 0 : size*stride*f/period;
        var starts = m.Batches.ToDictionary(x => x.Key,x => x.Value.Count);
        var turn = Ry(angle);
        using var placement = m.At(at+turn*new Vec(shift,0,travel),turn*size);
        double hip = still ? .908 : .909+.021*Cos(4*PI*phase);
        Place(m,Torso(i),(0,hip,0));
        Place(m,Head(i),(0,hip+.662,.022),Ry(still ? 12*Sin(.03*f) : 11*Sin(.063*f+i))*Rx(still ? 6 : 0));
        foreach (int s in Sides)
        {
            double dx = 0, h = 0, dz = .074*s;
            if (!still)
            {
                double u = phase+(s < 0 ? .5 : 0);
                u -= Floor(u);
                double swing = Motion.Ease(u,.5,1);
                dz = stride*(.25-u+swing);
                h = .128*Max(0,-Sin(u*2*PI));
                if (sideways != null)
                {
                    double mid = f+period*(.25-u);
                    dx = ((1-swing)*sideways(mid)+swing*sideways(mid+period)-shift)/size;
                }
            }
            Leg(m,i,(.091*s,hip,0),(.091*s+dx,.0905+h,dz));
            Place(m,Arm(i,s),(.183*s,hip+.426,0),Rx(51*dz));
        }
        foreach (var (key,blocks) in m.Batches)
            for (int j = starts.GetValueOrDefault(key); j < blocks.Count; j++)
                for (int k = 11; k < blocks[j].Length; k+=Packed.Stride) blocks[j][k] = -81-i;
        m.Lathe((.131,.004,-.113),new Profile[]{(0,.21,.343),(.001,0,0)},"766454","plaster",9,spec:-18);
    }
}
