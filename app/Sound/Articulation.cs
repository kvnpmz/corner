using System.Text.Json.Nodes;
using static Gia.Data;

namespace Gia;

public static class Articulation
{
    /// Place each trimmed voice on the sample clock and measure its four mouth controls.
    public static Dictionary<string, double[][]> Speech(ScenePlan plan, Func<JsonObject, float[]> read)
    {
        int frames = plan.Frames;
        var art = new Dictionary<string, double[][]>(StringComparer.Ordinal);
        foreach (string actor in plan.Setup.Actors.Keys())
        {
            var rows = new double[frames][];
            for (int i = 0; i < frames; i++) rows[i] = new double[4];
            art.Add(actor, rows);
        }
        var previous = new Dictionary<string, int>();
        foreach (var item in plan.Events)
        {
            var line = item.Obj();
            string id = line.S("id"), actor = line.S("speaker");
            int start = line.I("start"), end = line.I("end");
            int a = line["startSample"].Int(), b = line["endSample"].Int();
            Require(art.TryGetValue(actor, out var rows), id, "name a speaker in this film");
            Require(a >= 0 && a < b && b <= (long)frames * Sound.Spf && start == a / Sound.Spf &&
                end == (b - 1) / Sound.Spf + 1, id, "reconform sample boundaries");
            Require(previous.GetValueOrDefault(actor) <= start, id, "avoid same-speaker overlap");
            previous[actor] = end;
            var take = read(line);
            Require(take.Length == line.I("samples") && take.Length == b - a, id, "reconform trimmed samples");
            int offset = a % Sound.Spf;
            var shapes = Sound.Shapes(offset == 0 ? take : [..new float[offset], ..take]);
            Require(shapes.Length == end - start, id, "fix the mouth track duration");
            shapes.CopyTo(rows!, start);
        }
        return art;
    }
}
