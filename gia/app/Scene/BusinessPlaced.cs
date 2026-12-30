using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static partial class Business
{
    /// Put the wrists on the nearest table ahead of the seated actor.
    public static void OnTable(Dictionary<string, double[]> rows, IEnumerable<JsonArray> tables)
    {
        var surfaces = tables.Select(Data.Doubles).ToArray();
        var (x, z, hips) = (rows["x"], rows["z"], rows["hips"]);
        foreach (string name in new[] { "lx", "ly", "lz", "rx", "ry", "rz" })
            rows[name] = new double[hips.Length];
        for (int i = 0; i < hips.Length; i++)
        {
            var (sin, cos) = Math.SinCos(Model.Rad(hips[i]));
            double aheadX = x[i] + .45 * sin, aheadZ = z[i] + .45 * cos;
            double height = .75, best = .8;
            foreach (var table in surfaces)
            {
                double near = double.Hypot(aheadX - table[0], aheadZ - table[1]);
                if (near < best)
                {
                    height = table[4];
                    best = near;
                }
            }
            rows["lx"][i] = x[i] + cos * .218 + sin * .31;
            rows["rx"][i] = x[i] - cos * .218 + sin * .31;
            rows["lz"][i] = z[i] - sin * .218 + cos * .31;
            rows["rz"][i] = z[i] + sin * .218 + cos * .31;
            rows["ly"][i] = rows["ry"][i] = height + .06;
        }
    }

    /// Pose a placed actor before the base hook, with both hands in their resting places.
    public static Dictionary<string, double[]> Placed(JsonObject stage, Ground ground, string actor)
    {
        var rows = ground.Rows(actor);
        if (stage.O("rests").O(actor).Any(entry => entry.Value.Str() == "table"))
            OnTable(rows, stage.O("surfaces").Select(entry => entry.Value.Arr()));
        return rows;
    }
}
