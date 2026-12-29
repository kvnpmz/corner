using static Gia.Rotation;

namespace Gia;

public static partial class Players
{
    /// Pose one of the first cast members with a jacket, seated legs and both hands visible.
    public static (Batch Batch, Dictionary<string, RawMap> Maps) Specimen(string key)
    {
        var actor = new Actor(key);
        var b = new Batch();
        Vec h = new(.04, 1.11, .02);
        Vec shoulder = new(.07, 1.13, -.035);
        var turn = Euler(3, 9, 0);
        actor.Head(b, h, Euler(-4, 13), .09, .18, .09, .15, (4, -1.5), .12, .06, .05, .08);
        Wardrobe.Torso(b, actor, h, turn, jacket: true);
        Wardrobe.Seated(b, actor, (.03, .554, -.06), Euler(0, 11));
        foreach (int side in new[] { 1, -1 })
        {
            var start = shoulder + turn * new Vec(side*.168, -.18, 0);
            var elbow = start + turn * new Vec(side*.092, -.255, .084);
            var wrist = elbow + turn * new Vec(-side*.116, .068, .231);
            Wardrobe.Arm(b, key, start, elbow, wrist, Euler(72, -24*side, -4*side), "grip", side, jacket: true);
        }
        return (b, actor.Maps);
    }
}
