namespace Gia;

public sealed record ContactPair(string First, float[][] Left, string Second, float[][] Right, double Allow = 0);
public sealed record MeshHit(int Count, double Depth, Vec At, int? Inside, string Measured);
public sealed record Costume(int Triangles, int[][] Loops, int Zero, int Duplicates, double Join, double Sole);

public static partial class MeshChecks
{
    public static float[][] Blocks(Mesh mesh) => mesh.Batches.Values.SelectMany(blocks => blocks).ToArray();

    /// Keep both skin batches with the hand tag, preserving their vertex normals.
    public static float[][] Hands(Mesh mesh, Figure actor) => Hands(mesh, actor.Design.SkinMap);

    public static float[][] Hands(Mesh mesh, string skin)
    {
        var hands = mesh.Batches.TryGetValue(skin, out var list) ? list.Where(IsHand).ToArray() : [];
        if (hands.Length != 2) throw new Failure($"expected two hands in {skin}, found {hands.Length}");
        return hands;

        static bool IsHand(float[] block)
        {
            for (int i = Packed.Stride - 1; i < block.Length; i += Packed.Stride)
                if (block[i] != 5) return false;
            return block.Length != 0;
        }
    }
}
