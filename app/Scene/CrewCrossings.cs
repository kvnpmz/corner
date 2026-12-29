using People = System.Collections.Generic.IReadOnlyDictionary<string, (Gia.Pose Pose, Gia.Mesh Mesh)>;

namespace Gia;

public sealed partial class Crew
{
    /// Pair moving hands with faces and held props, and those props with their holder.
    public IEnumerable<ContactPair> Crossings(Play play, int frame, People people, bool raw = false)
    {
        var painters = play.Staging.Painters;
        float[][] Layers(string key, params string[] textures)
        {
            var batches = people[key].Mesh.Batches;
            return textures.Distinct().Where(batches.ContainsKey).SelectMany(name => batches[name]).ToArray();
        }

        ContactPair Pair(string key, string side, string target, string name, float[][] thing)
        {
            var skin = MeshChecks.Hands(people[key].Mesh, play.Actor(key))[side == "L" ? 0 : 1];
            double give = Give(key, side, target);
            if (!raw)
            {
                var drawn = (float[])skin.Clone();
                for (int i = 0; i < drawn.Length; i += Packed.Stride)
                    for (int axis = 0; axis < 3; axis++)
                        drawn[i + axis] -= (float)give * drawn[i + axis + 3];
                if (MeshChecks.Hits(MeshChecks.Triangles(drawn), MeshChecks.Triangles(thing), true) == 0)
                    return new($"{key}.{side}", [drawn], name, thing);
            }
            return new($"{key}.{side}", [skin], name, thing, give);
        }

        foreach (string key in people.Keys)
        {
            foreach (string side in Arms(key, frame).Keys)
                foreach (string other in people.Keys)
                {
                    var head = Layers(other, play.Actor(other).Design.HeadMap);
                    if (head.Length != 0) yield return Pair(key, side, other, $"{other}'s head", head);
                }
            var held = Grasps(key, frame).Where(g => painters.Contains(g.Name) && Shown(g.Name, frame));
            foreach (var group in held.GroupBy(g => g.Name))
            {
                string name = group.Key;
                var prop = new Mesh();
                play.Staging.DrawProps(prop, frame, new HashSet<string> { name });
                var thing = MeshChecks.Blocks(prop);
                foreach (var (_, side) in group)
                    if (raw || frame % 15 == 0 || !Steady(key, side, name, frame))
                        yield return Pair(key, side, name, name, thing);
                var design = play.Actor(key).Design;
                var head = Layers(key, design.HeadMap);
                var clothes = Layers(key, design.CoatMap, "cloth");
                if (head.Length != 0) yield return new(name, thing, $"{key}'s head", head);
                if (clothes.Length != 0) yield return new(name, thing, $"{key}'s clothes", clothes);
            }
        }
    }
}
