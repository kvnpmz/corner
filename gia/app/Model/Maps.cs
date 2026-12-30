using System.Collections.Concurrent;

namespace Gia;

/// Common clothing, skin, walls and wood, in the original painting order.
public static class Maps
{
    static readonly ConcurrentDictionary<string,Lazy<PaintMap>> Library = new();

    internal static void Refresh() => Library.Clear();

    public static PaintMap Read(string name) => Library.GetOrAdd(name,key =>
        new Lazy<PaintMap>(() => Art.Read(Files.Inside(Program.Home,"library","cast",key+".png")))).Value;

    public static Dictionary<string,PaintMap> Study()
    {
        var painter = new Painter();
        PaintMap Mineral(string name, int n, double amount) => painter.Mineral(Read(name),n,amount);
        PaintMap Patch(int x, int y, int w, int h, int n, double amount) =>
            Art.Size(Read("oil").Crop(x,y,w,h),n)*painter.Wash(n,l:amount);
        var maps = new Dictionary<string,PaintMap>
        {
            ["grain"] = painter.Wash(64,l:.074).Rgb(),
            ["flesh"] = Mineral("cotton_jersey",56,.029),
            ["metal"] = Mineral("brushed_concrete",96,.104),
            ["elm"] = Mineral("weathered_plank_siding",144,.208),
            ["cloth"] = Mineral("cotton_jersey",88,.069),
            ["rib"] = Mineral("cotton_jersey",64,.069),
            ["flat"] = new(2,2,Enumerable.Repeat(1f,12).ToArray()),
            ["sleeve"] = Patch(634,633,615,615,65,.086),
            ["shell"] = Patch(0,627,627,627,101,.084),
            ["locks"] = Patch(632,0,617,619,66,.13),
            ["head"] = Art.Size(Read("base"),500),
            ["twill"] = Read("twill"),
            ["paint"] = Patch(0,0,627,627,122,.047)
        };
        var rib = maps["rib"].Data;
        for (int i = 0; i < rib.Length; i++) rib[i] = (float)(rib[i]*(1+.18*Math.Cos((i/3%64)*Math.PI*.5)));
        painter.Wash(246,l:.05);
        painter.Wash(246,l:.05);
        painter.Wash(40,32,.12);
        painter.Wash(40,l:.058);
        maps["panel"] = Mineral("weathered_plank_siding",112,.076);
        maps["plaster"] = Mineral("white_stucco",162,.039);
        return maps;
    }
}
