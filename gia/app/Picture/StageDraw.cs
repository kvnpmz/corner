using Silk.NET.OpenGL;

namespace Gia;

public sealed unsafe partial class Stage
{
    sealed record Piece(string Texture, int Mode, uint Array, uint Points, uint Indices, uint Count);
    readonly Dictionary<Batch, (int Revision, List<Piece> Parts)> geometry = [];

    /// Prepare the indexed draw calls once per batch revision.
    public void Bake(Batch batch)
    {
        CheckThread();
        if (geometry.TryGetValue(batch, out var old))
        {
            if (old.Revision == batch.Revision) return;
            Release(batch);
        }
        List<Piece> parts = [];
        geometry[batch] = (batch.Revision, parts);
        try
        {
            foreach (var ((texture, mode), (vertices, indices)) in batch.Pack())
            {
                var p = new Piece(texture, mode, gl.GenVertexArray(), gl.GenBuffer(), gl.GenBuffer(), (uint)indices.Length);
                parts.Add(p);
                gl.BindVertexArray(p.Array);
                gl.BindBuffer(BufferTargetARB.ArrayBuffer, p.Points);
                gl.BufferData(BufferTargetARB.ArrayBuffer, (ReadOnlySpan<float>)vertices, BufferUsageARB.StaticDraw);
                gl.BindBuffer(BufferTargetARB.ElementArrayBuffer, p.Indices);
                gl.BufferData(BufferTargetARB.ElementArrayBuffer, (ReadOnlySpan<int>)indices, BufferUsageARB.StaticDraw);
                void Attribute(string name, int width, int start)
                {
                    int i = gl.GetAttribLocation(stage.Id, name);
                    if (i < 0) throw new Failure($"The early drawing shader has no {name}.");
                    gl.EnableVertexAttribArray((uint)i);
                    gl.VertexAttribPointer((uint)i, width, VertexAttribPointerType.Float, false, 11 * sizeof(float), (void*)(start * sizeof(float)));
                }
                Attribute("p", 3, 0);
                Attribute("n", 3, 3);
                Attribute("uv", 2, 6);
                Attribute("c", 3, 8);
            }
            context.Check("preparing the early cast");
        }
        catch
        {
            Release(batch);
            throw;
        }
    }

    public void Draw(Batch batch, Vec offset = default)
    {
        Bake(batch);
        stage.Use();
        Vector("offset", offset);
        gl.Uniform1(stage["interior"], Interior);
        gl.Uniform1(stage["breeze"], (float)Breeze);
        gl.Uniform1(stage["bend"], (float)Bend);
        gl.Uniform1(stage["phase"], (float)Phase);
        foreach (var part in geometry[batch].Parts)
        {
            if (!maps.TryGetValue(part.Texture, out uint texture)) throw new Failure($"Unregistered early texture {part.Texture}.");
            Bind(texture, 0);
            gl.Uniform1(stage["mode"], part.Mode);
            gl.BindVertexArray(part.Array);
            gl.DrawElements(PrimitiveType.Triangles, part.Count, DrawElementsType.UnsignedInt, null);
        }
    }

    public void Release(Batch batch)
    {
        CheckThread();
        if (!geometry.Remove(batch, out var entry)) return;
        foreach (var part in entry.Parts)
        {
            gl.DeleteVertexArray(part.Array);
            gl.DeleteBuffer(part.Points);
            gl.DeleteBuffer(part.Indices);
        }
    }
}
