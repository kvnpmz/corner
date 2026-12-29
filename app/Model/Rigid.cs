namespace Gia;

/// Prepare a part once in local doubles and apply its placement before rounding to floats.
public sealed class Rigid : Mesh
{
    readonly List<(string Texture, Vertex[] Vertices)> parts = [];

    internal void Store(string tex, Vertex[] vertices)
    {
        if (Pos != Vec.Zero || Rot != Mat.Identity)
            throw new InvalidOperationException("Prepare a rigid part at the local origin.");
        parts.Add((tex, vertices));
    }

    /// Draw each stored batch in its original submission order.
    public void Draw(Mesh m)
    {
        if (ReferenceEquals(m, this)) throw new ArgumentException("Cannot draw a rigid part into itself.", nameof(m));
        var rotation = m.Rot;
        var position = m.Pos;
        foreach (var (tex, vertices) in parts)
        {
            if (m is Rigid rigid) rigid.Store(tex, vertices);
            else
            {
                float[] output = GC.AllocateUninitializedArray<float>(checked(Packed.Stride * vertices.Length));
                for (int i = 0; i < vertices.Length; i++)
                    vertices[i].Write(output.AsSpan(i * Packed.Stride, Packed.Stride), in rotation, position);
                m.Append(tex, output);
            }
        }
    }
}
