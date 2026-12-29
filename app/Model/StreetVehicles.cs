using static Gia.Model;

namespace Gia;

public static partial class StreetLife
{
    static Dictionary<string,float[]> Wheel(double r) => Cut("wheel",r == .443 ? 1 : 0,m =>
    {
        Pole(m,(-.082,0,0),(.082,0,0),r,"1c1c29","elm",12);
        Pole(m,(-.088,0,0),(.088,0,0),r*.62,"8b8683","metal",10);
        Pole(m,(-.092,0,0),(.092,0,0),r*.33,Iron,"metal",8);
    });

    public static void Vehicle(Mesh m, string kind, int i) => Place(m,Vehicle(kind,i),O);

    /// Build a car, van, tram or truck once in its own coordinate system.
    public static Dictionary<string,float[]> Vehicle(string kind,int i) => Cut("vehicle/"+kind,(i%18+18)%18,m =>
    {
        bool large = kind is "tram" or "truck", van = kind == "van";
        var (w,h,d) = kind switch
        {
            "tram" => (2.48,3.32,12d), "truck" => (2.44,3.52,9.3), "van" => (1.99,2.38,4.85),
            "car" => (1.77,1.42,3.87), _ => throw new Failure("Choose a tram, truck, van or car")
        };
        int id = (i%18+18)%18;
        string body = van ? "929297" : new[]{"9e3c2f","2f6975","edb83f","465274","e3d1ac","45625c"}[id%6];
        double top = d*.5, cab = large ? 2.06 : d*.62, r = large ? .443 : .32;
        Box(m,0,.4,0,w*.99,.29,d-.052,Iron,"metal");
        Box(m,0,h*.354,0,w,h*.328,d,body);
        Box(m,0,.497,top+.026,w*.99,.123,.089,"433640","metal");
        Box(m,0,h-.071,0,w*.974,.148,d-.11,body);
        if (kind == "truck")
        {
            Box(m,0,h*.59,-1.03,w+.016,h*.818,d-cab+.014,"ccc2a7","ribs");
            foreach (int s in Sides) Box(m,s*w*.505,h*.623,-1.04,.021,.47,d-cab,body);
        }
        if (van)
        {
            Box(m,0,1.59,-.91,w+.012,1.46,d-1.808,body,"metal");
            foreach (int s in Sides)
            {
                Box(m,s*.477,1.6,-top-.023,.823,.65,.031,"27293c","metal");
                Box(m,s*.9,.79,-top-.064,.134,.52,.075,"dd271b","grain");
            }
            Box(m,0,1.35,-top-.041,.029,1.94,.03,Iron);
        }
        double glass = h*.72;
        Box(m,0,glass,top-cab,w*.92,.38*h,.12,"262133","metal");
        foreach (int s in Sides)
        {
            double x = s*(w*.48);
            foreach (double z in new[]{top-.16,top-cab+.12}) Box(m,x,glass,z,.084,h*.46,.118,body);
            Box(m,s*w*.34,h*.39,top+.025,.336,.142,.045,"ffe4a6","grain",-32);
            Box(m,s*w*.335,h*.39,-top-.025,.287,.128,.056,"c62e18");
            foreach (double z in new[]{-top+1,top-.92}) Place(m,Wheel(r),(x,r,z));
            if (large) Place(m,Wheel(r),(x,r,-top+2.13));
            if (kind == "tram")
            {
                Box(m,x*.73,glass,-.91,.09,h*.42,d-2.13,"243343","metal");
                for (int j = 0; j < 8; j++)
                {
                    Box(m,x*1.02,glass,top-2.31-j*1.21,.12,1.36,.092,body);
                    Place(m,Head(3+j%4),(x*.907,glass-.17+j%3*.08,top-2.93-j*1.21),Ry(90*s));
                    Box(m,x*.904,glass-.485+j%3*.08,top-2.93-j*1.21,.182,.421,.36,Coats[j%7],"thread");
                }
            }
            if (kind == "car") Box(m,x*.92,h*.68,-1.21,.12,.51,1.39,"253046","metal");
            Box(m,x*.96,h*.443,-.1,.039,.068,d-.25,Cream);
        }
        Box(m,0,.741,top+.057,.58,.163,.048,Iron,"metal");
        for (int j = 0; j < 4; j++) Box(m,0,h*.375+j*.048,top+.036,.671,.024,.033,Iron,"metal");
        Place(m,Head(id%6),(.38,glass+.026,top-.68),Ry(van ? -34 : -5));
        Box(m,.38,glass-.31,top-.68,.419,.427,.268,Coats[id%9],"thread");
        Box(m,0,.033,0,w+.207,.011,d+.32,"36313b","plaster");
    });
}
