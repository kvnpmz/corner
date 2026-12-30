using System.Text.Json.Nodes;
using static Gia.Model;

namespace Gia;

/// The original decimated coupe body and the materials used to cut and paint it.
public static partial class Shell
{
    public static readonly Vec Pink = new(.960, .571, .582);
    public static readonly IReadOnlyDictionary<string, CarMaterial> Materials = new Dictionary<string, CarMaterial>
    {
        ["paint"] = new(Pink, "plaster", 40),
        ["glass"] = new("24304a", "flat", 41),
        ["trim"] = new("29232e", "grain", 42),
        ["tyre"] = new("1d1c24", "grain", 43),
        ["rim"] = new("978e90", "metal", 44),
        ["caliper"] = new("e08337", "grain", 45),
        ["lens"] = new("f9e7c8", "flat", 46),
        ["tail"] = new("de2932", "flat", 47),
        ["chrome"] = new("d9c7b8", "metal", 48),
        ["amber"] = new("ff893c", "flat", 49),
        ["disc"] = new("55525f", "metal", 50),
        ["cavity"] = new("0e0c19", "flat", 51),
        ["lamp"] = new("fff3ce", "flat", 52),
        ["plate"] = new("ffffff", "plate", 53),
        ["gold"] = new("e4aa5e", "metal", 54),
        ["underbody"] = new("1c1721", "flat", 55)
    };

    public static CarMaterial Material(string name) => Materials[name];

    internal static double[] Steps(double start, double stop, int count)
    {
        double step = (stop - start) / (count - 1);
        double[] result = new double[count];
        for (int i = 0; i < count - 1; i++) result[i] = start + i * step;
        result[^1] = stop;
        return result;
    }

    /// Assemble separate moving panels, windows, wheels and brakes from the decimated body.
    public static (Dictionary<string, Mesh> Parts, Dictionary<string, Vec> Pivots, JsonObject Info) Exterior()
    {
        var (polys, info) = Source();
        Dictionary<string, Mesh> parts = [];
        Dictionary<string, Vec> pivots = [];
        var body = parts["body"] = new();
        HashSet<int> ducts =
        [
            2430, 2431, 2459, 2478, 2479, 2480, 2492, 2495, 2496, 2506, 2513, 2516, 2519,
            2524, 2525, 2526, 2528, 2555, 2558, 2559, 2569,
            2456, 2457, 2460, 2477, 2481, 2493, 2494, 2497, 2507, 2508, 2509, 2510, 2511,
            2515, 2523, 2544, 2570, 2571, 2572, 2582, 2585, 2592
        ];
        Emit(body, ducts.Order().Select(i => polys[i]).ToList(), "cavity");
        polys = polys.Where((_, i) => !ducts.Contains(i)).ToList();
        foreach (var (side, suffix) in Bones.Sides)
        {
            foreach (var axle in Axles.Keys)
            {
                polys = Arch(body, polys, side, axle);
                string key = axle + "_" + suffix;
                Vec center = Wheel(parts["wheel_" + key] = new(), parts["brake_" + key] = new(), side, axle);
                pivots["wheel_" + key] = pivots["brake_" + key] = center;
            }
            polys = Door(body, parts["door_" + suffix] = new(), parts["glass_" + suffix] = new(), polys, side);
            pivots["door_" + suffix] = pivots["glass_" + suffix] = new(side * .916, .775, .722);
        }
        polys = Hatch(body, parts["boot"] = new(), parts["glass_boot"] = new(), polys);
        pivots["boot"] = pivots["glass_boot"] = new(0, 1.364, -.736);
        polys = Screens(body, parts["glass_fixed"] = new(), polys);
        polys = Fascia(body, polys);
        polys = Stamp(body, polys, "underbody", [(Y, .236)]);
        Emit(body, polys, "paint");
        return (parts, pivots, info);
    }
}
