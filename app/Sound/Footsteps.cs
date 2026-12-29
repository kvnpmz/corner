namespace Gia;

public static partial class Footsteps
{
    /// Find the fractional frame where each raised foot arrives at the ground.
    public static (double Frame, string Actor, string Side)[] Contacts(IReadOnlyDictionary<string, double[]> walks, int start = 0)
    {
        List<(double Frame, string Actor, string Side)> cues = [];
        foreach (var (actor, walk) in walks)
        {
            if (!walk.All(double.IsFinite)) throw new Failure($"invalid walk values for {actor}");
            for (int i = 0; i + 1 < walk.Length; i++)
            {
                double a = walk[i], b = walk[i + 1];
                if (a > 0 && b <= 0 || a < 0 && b >= 0)
                    cues.Add((start + i + a / (a - b), actor, a > 0 ? "L" : "R"));
            }
        }
        return cues.OrderBy(c => c.Frame).ThenBy(c => c.Actor, StringComparer.Ordinal).ThenBy(c => c.Side, StringComparer.Ordinal).ToArray();
    }
}
