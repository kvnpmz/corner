using System.Buffers;
using System.Runtime.InteropServices;

namespace Gia;

/// Painted triangles in drawing order, gathered by texture.
public partial class Mesh
{
    [ThreadStatic] static BatchScope? active;
    readonly bool native;
    public Dictionary<string, List<float[]>> Batches { get; } = new(StringComparer.Ordinal);
    public bool Wired { get; set; }
    public Vec Pos { get; set; }
    public Mat Rot { get; set; } = Mat.Identity;

    public Mesh() : this(true) { }
    public Mesh(bool native) => this.native = native;

    /// Count native batches on this drawing thread and optionally force the managed path.
    public static BatchScope Measure(bool portable = false) => new(portable);

    public sealed class BatchScope : IDisposable
    {
        readonly BatchScope? previous;
        internal bool Portable { get; }
        public int NativeBatches { get; internal set; }
        bool disposed;

        internal BatchScope(bool portable)
        {
            previous = active;
            Portable = portable || previous?.Portable == true;
            active = this;
        }

        public void Dispose()
        {
            if (disposed) return;
            if (!ReferenceEquals(this, active)) throw new InvalidOperationException("Finish mesh measurements in order on the drawing thread.");
            if (previous != null) previous.NativeBatches += NativeBatches;
            active = previous;
            disposed = true;
        }
    }

    /// Draw at a position and rotation relative to the enclosing frame.
    public Placement At(Vec pos = default, Mat? rot = null)
    {
        var placement = new Placement(this);
        Pos += Rot * pos;
        if (rot is Mat r) Rot *= r;
        return placement;
    }

    public readonly struct Placement : IDisposable
    {
        readonly Mesh mesh;
        readonly Vec pos;
        readonly Mat rot;

        internal Placement(Mesh mesh) => (this.mesh, pos, rot) = (mesh, mesh.Pos, mesh.Rot);
        public void Dispose() => (mesh.Pos, mesh.Rot) = (pos, rot);
    }

    /// Append a complete world-space batch in twelve-float vertex order.
    public void Append(string tex, float[] vertices)
    {
        if (vertices.Length % Packed.Stride != 0) throw new ArgumentException("Incomplete vertex.", nameof(vertices));
        if (!Batches.TryGetValue(tex, out var blocks))
            Batches.Add(tex, blocks = []);
        blocks.Add(vertices);
    }

    /// Join the submitted batches for each texture without changing the original blocks.
    public Dictionary<string, float[]> Pack()
    {
        var packed = new Dictionary<string, float[]>(Batches.Count, StringComparer.Ordinal);
        foreach (var (texture, blocks) in Batches)
        {
            int total = 0;
            foreach (var block in blocks) total = checked(total + block.Length);
            var joined = GC.AllocateUninitializedArray<float>(total);
            int offset = 0;
            foreach (var block in blocks)
            {
                block.CopyTo(joined, offset);
                offset += block.Length;
            }
            packed.Add(texture, joined);
        }
        return packed;
    }

    static bool Corners(int size, int points, int corners, bool perCorner, string field)
    {
        if (!perCorner && size == points) return false;
        if (size == corners) return true;
        throw new ArgumentException($"Expected {points} values at points or {corners} at corners.", field);
    }

    /// Add indexed triangles with point or corner maps, colours and optional explicit normals.
    public void Add(ReadOnlySpan<Vec> p, ReadOnlySpan<Face> f, ReadOnlySpan<UV> uv, Paint c,
                    string tex = "grain", double soft = 0, Tags spec = default, ReadOnlySpan<Vec> n = default,
                    bool cornerUv = false, bool cornerNormals = false)
    {
        int count = checked(f.Length * 3);
        cornerUv = Corners(uv.Length, p.Length, count, cornerUv, nameof(uv));
        bool cornerRgb = c.Values is { } rgb && Corners(rgb.Length, p.Length, count, c.PerCorner, nameof(c));
        cornerNormals = !n.IsEmpty && Corners(n.Length, p.Length, count, cornerNormals, nameof(n));
        bool negative = MemoryMarshal.Cast<Face, long>(f).ContainsAnyExceptInRange(0L, (long)int.MaxValue);
        using var fixedIndices = new MeshBuffer<Face>(negative ? f.Length : 0);
        if (negative)
        {
            var indices = fixedIndices.Span;
            for (int i = 0; i < f.Length; i++)
            {
                var (a, b, d) = f[i];
                indices[i] = new(Index(a, p.Length), Index(b, p.Length), Index(d, p.Length));
            }
            f = indices;
        }
        Submit(p, f, uv, c.Solid, c.Values, tex, soft, spec, n, cornerUv, cornerRgb, cornerNormals);
    }

    static int Index(long value, int count)
    {
        if (value < 0) value += count;
        if ((ulong)value >= (ulong)count) throw new ArgumentOutOfRangeException(nameof(value), "Missing point.");
        return (int)value;
    }

    /// Split all quads along the first diagonal, discarding only zero-area halves.
    public void Add(ReadOnlySpan<Vec> p, ReadOnlySpan<Quad> f, ReadOnlySpan<UV> uv, Paint c,
                    string tex = "grain", double soft = 0, Tags spec = default, ReadOnlySpan<Vec> n = default,
                    bool cornerUv = false, bool cornerNormals = false) =>
        AddQuads(p, f, uv, c.Solid, c.Values, tex, soft, spec, n, cornerUv, c.PerCorner, cornerNormals);

    void AddQuads(ReadOnlySpan<Vec> p, ReadOnlySpan<Quad> f, ReadOnlySpan<UV> uv, Vec solid, ReadOnlySpan<Vec> rgb,
                  string tex, double soft, Tags spec, ReadOnlySpan<Vec> n, bool cornerUv, bool cornerRgb, bool cornerNormals)
    {
        int count = checked(f.Length * 4);
        cornerUv = Corners(uv.Length, p.Length, count, cornerUv, nameof(uv));
        cornerRgb = !rgb.IsEmpty && Corners(rgb.Length, p.Length, count, cornerRgb, nameof(rgb));
        cornerNormals = !n.IsEmpty && Corners(n.Length, p.Length, count, cornerNormals, nameof(n));

        int limit = checked(f.Length * 6);
        using var triangles = new MeshBuffer<Face>(limit / 3);
        using var maps = new MeshBuffer<UV>(cornerUv ? limit : 0);
        using var colours = new MeshBuffer<Vec>(cornerRgb ? limit : 0);
        using var directions = new MeshBuffer<Vec>(cornerNormals ? limit : 0);
        var faces = triangles.Span;
        int used = 0;
        for (int half = 0; half <= 1; half++)
            for (int i = 0; i < f.Length; i++)
            {
                var q = f[i];
                int a = Index(q.A, p.Length);
                int b = Index(half == 0 ? q.B : q.C, p.Length);
                int d = Index(half == 0 ? q.C : q.D, p.Length);
                if (!((p[b] - p[a]).Cross(p[d] - p[a]).Length > 1e-12)) continue;
                faces[used] = new(a, b, d);
                if (cornerUv) Half(uv, maps.Span, i, half, used);
                if (cornerRgb) Half(rgb, colours.Span, i, half, used);
                if (cornerNormals) Half(n, directions.Span, i, half, used);
                used++;
            }
        if (cornerUv) uv = maps.Span[..(3 * used)];
        if (cornerRgb) rgb = colours.Span[..(3 * used)];
        if (cornerNormals) n = directions.Span[..(3 * used)];
        Submit(p, faces[..used], uv, solid, rgb, tex, soft, spec, n, cornerUv, cornerRgb, cornerNormals);

        static void Half<T>(ReadOnlySpan<T> src, Span<T> dst, int i, int half, int used)
        {
            dst[used * 3] = src[i * 4];
            dst[used * 3 + 1] = src[i * 4 + 1 + half];
            dst[used * 3 + 2] = src[i * 4 + 2 + half];
        }
    }

    void Submit(ReadOnlySpan<Vec> p, ReadOnlySpan<Face> f, ReadOnlySpan<UV> uv, Vec solid, ReadOnlySpan<Vec> rgb,
                string tex, double soft, Tags spec, ReadOnlySpan<Vec> n, bool cornerUv, bool cornerRgb, bool cornerNormals)
    {
        if (spec.Values is { } tags && tags.Length != p.Length)
            throw new ArgumentException("Supply a material tag for every point.", nameof(spec));

        int count = checked(f.Length * 3);
        Mat rotation = Rot;
        Vec position = Pos;
        Rigid? rigid = this as Rigid;
        var output = rigid is null ? GC.AllocateUninitializedArray<float>(checked(count * Packed.Stride)) : null;
        if (native && n.IsEmpty && f.Length >= 128 && output is not null && active?.Portable != true)
        {
            using var colours = new MeshBuffer<Vec>(rgb.IsEmpty ? p.Length : 0);
            if (rgb.IsEmpty)
            {
                colours.Span.Fill(solid);
                rgb = colours.Span;
            }
            Packed.Triangles(MemoryMarshal.Cast<Vec, double>(p), MemoryMarshal.Cast<Face, ulong>(f),
                MemoryMarshal.Cast<UV, double>(uv), MemoryMarshal.Cast<Vec, double>(rgb),
                MemoryMarshal.Cast<Mat, double>(new ReadOnlySpan<Mat>(in rotation)),
                MemoryMarshal.Cast<Vec, double>(new ReadOnlySpan<Vec>(in position)), output, soft,
                spec.Value, spec.Values, cornerUv, cornerRgb);
            if (active != null) active.NativeBatches++;
            Append(tex, output);
            return;
        }

        using var normals = new MeshBuffer<Vec>(n.IsEmpty ? checked(p.Length + f.Length) : 0);
        var face = normals.Span;
        var point = Span<Vec>.Empty;
        if (n.IsEmpty)
        {
            point = face[f.Length..];
            face = face[..f.Length];
            for (int i = 0; i < f.Length; i++)
            {
                var a = p[f[i][0]];
                face[i] = (p[f[i][1]] - a).Cross(p[f[i][2]] - a).Unit;
            }
            if (soft != 0)
            {
                point.Clear();
                for (int k = 0; k < 3; k++)
                    for (int i = 0; i < f.Length; i++) point[f[i][k]] += face[i];
                for (int i = 0; i < point.Length; i++) point[i] = point[i].Unit;
            }
        }
        Vertex[]? prepared = rigid is null ? null : new Vertex[count];
        var indices = MemoryMarshal.Cast<Face, long>(f);
        for (int i = 0; i < count; i++)
        {
            int j = checked((int)indices[i]);
            Vec direction = !n.IsEmpty ? n[cornerNormals ? i : j]
                : soft == 0 ? face[i / 3] : Model.Mix(face[i / 3], point[j], soft);
            var vertex = new Vertex(p[j], direction, uv[cornerUv ? i : j],
                rgb.IsEmpty ? solid : rgb[cornerRgb ? i : j], spec.Values?[j] ?? spec.Value);
            if (prepared is not null) prepared[i] = vertex;
            else vertex.Write(output.AsSpan(i * Packed.Stride, Packed.Stride), in rotation, position);
        }
        if (rigid is not null) rigid.Store(tex, prepared!);
        else Append(tex, output!);
    }

    internal readonly record struct Vertex(Vec P, Vec N, UV Map, Vec Colour, double Tag)
    {
        public void Write(Span<float> dst, in Mat rot, Vec pos)
        {
            Vec p = rot.TransformRow(P) + pos;
            Vec n = rot.TransformRow(N);
            dst[0] = (float)p.X;
            dst[1] = (float)p.Y;
            dst[2] = (float)p.Z;
            dst[3] = (float)n.X;
            dst[4] = (float)n.Y;
            dst[5] = (float)n.Z;
            dst[6] = (float)Map.U;
            dst[7] = (float)Map.V;
            dst[8] = (float)Colour.X;
            dst[9] = (float)Colour.Y;
            dst[10] = (float)Colour.Z;
            dst[11] = (float)Tag;
        }
    }
}

internal readonly ref struct MeshBuffer<T> where T : unmanaged
{
    readonly T[]? data;
    public Span<T> Span { get; }

    public MeshBuffer(int size)
    {
        if (size == 0) return;
        data = ArrayPool<T>.Shared.Rent(size);
        Span = data.AsSpan(0, size);
    }

    public void Dispose()
    {
        if (data is not null) ArrayPool<T>.Shared.Return(data);
    }
}
