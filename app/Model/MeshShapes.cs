using System.Runtime.InteropServices;

namespace Gia;

public partial class Mesh
{
    /// Lay out a single face anticlockwise as seen from the front.
    public void Quad(ReadOnlySpan<Vec> p, Paint c, string tex = "grain", UV? tile = null, UV ofs = default,
                     double spec = 0, ReadOnlySpan<UV> uv = default)
    {
        if (p.Length != 4) throw new ArgumentException("A quad needs four points.", nameof(p));
        Span<UV> map = stackalloc UV[4];
        if (uv.IsEmpty) MapFace(map, tile ?? UV.One, ofs);
        Add(p, [new Quad(0, 1, 2, 3)], uv.IsEmpty ? map : uv, c, tex, spec: spec);
    }

    static void MapFace(Span<UV> map, UV tile, UV ofs)
    {
        map[0] = ofs;
        map[1] = new(tile.U + ofs.U, ofs.V);
        map[2] = tile + ofs;
        map[3] = new(ofs.U, tile.V + ofs.V);
    }

    /// Draw six faces with texture scale measured in repeats per metre.
    public void Box(Vec center, Vec size, Paint c, string tex = "grain", double scale = 1, double spec = 0,
                    UV ofs = default, Mat? rot = null)
    {
        var (x, y, z) = size * .5;
        Span<Vec> p = stackalloc Vec[]
        {
            new(-x,-y,z), new(x,-y,z), new(x,y,z), new(-x,y,z),
            new(-x,-y,-z), new(x,-y,-z), new(x,y,-z), new(-x,y,-z)
        };
        for (int i = 0; i < p.Length; i++) p[i] = (rot is Mat r ? r.TransformRow(p[i]) : p[i]) + center;
        ReadOnlySpan<Quad> q =
        [
            new(0,1,2,3), new(5,4,7,6), new(4,0,3,7),
            new(1,5,6,2), new(3,2,6,7), new(4,5,1,0)
        ];
        var d = size * scale;
        Span<UV> uv = stackalloc UV[24];
        MapFace(uv, new(d.X, d.Y), ofs);
        MapFace(uv[8..], new(d.Z, d.Y), ofs);
        MapFace(uv[16..], new(d.X, d.Z), ofs);
        for (int i = 0; i < 24; i += 8) uv.Slice(i, 4).CopyTo(uv[(i + 4)..]);
        Add(p, q, uv, c, tex, spec: spec, cornerUv: true);
    }

    /// Skin a stack of closed rings, preserving the texture seam at each wrap.
    public void Rings(Vec[][] p, Paint c, string tex = "grain", double soft = .4, double spec = 0,
                      UV? tile = null, UV ofs = default, double[]? v = null)
    {
        if (p.Length == 0) throw new ArgumentException("Supply at least one ring.", nameof(p));
        int sides = p[0].Length;
        using var points = new MeshBuffer<Vec>(checked(p.Length * sides));
        for (int i = 0; i < p.Length; i++)
        {
            if (p[i].Length != sides) throw new ArgumentException("Rings must have equal width.", nameof(p));
            p[i].CopyTo(points.Span[(i * sides)..]);
        }
        Rings(points.Span, sides, c, tex, soft, spec, tile, ofs, v);
    }

    public void Rings(Vec[,] p, Paint c, string tex = "grain", double soft = .4, double spec = 0,
                      UV? tile = null, UV ofs = default, double[]? v = null)
    {
        if (p.Length == 0) throw new ArgumentException("Empty rings.", nameof(p));
        Rings(MemoryMarshal.CreateReadOnlySpan(ref p[0, 0], p.Length), p.GetLength(1), c, tex, soft, spec, tile, ofs, v);
    }

    public void Rings(ReadOnlySpan<Vec> p, int sides, Paint c, string tex = "grain", double soft = .4,
                      double spec = 0, UV? tile = null, UV ofs = default, double[]? v = null) =>
        Skin(p, sides, c, tex, soft, spec, tile ?? UV.One, ofs, v);

    void Skin(ReadOnlySpan<Vec> p, int sides, Paint c, string tex, double soft, double spec,
              UV tile, UV ofs, ReadOnlySpan<double> v, bool caps = false)
    {
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(sides);
        if (p.Length % sides != 0) throw new ArgumentException("Incomplete ring.", nameof(p));
        int bands = p.Length / sides;
        var f = Model.RingFaces(bands, sides);
        var uv = Model.RingUV(bands, sides, v);
        using var tiled = new MeshBuffer<UV>(tile == UV.One && ofs == default ? 0 : uv.Length);
        if (!tiled.Span.IsEmpty)
        {
            for (int i = 0; i < uv.Length; i++) tiled.Span[i] = uv[i] * tile + ofs;
            uv = tiled.Span;
        }
        ReadOnlySpan<Vec> rgb = c.Values;
        int extra = caps ? 1 : 0;
        bool repeat = !c.PerCorner && !rgb.IsEmpty && rgb.Length == bands - 2 * extra;
        using var colours = new MeshBuffer<Vec>(repeat ? p.Length : 0);
        if (repeat)
        {
            for (int i = 0; i < bands; i++)
                colours.Span.Slice(i * sides, sides).Fill(rgb[Math.Clamp(i - extra, 0, rgb.Length - 1)]);
            rgb = colours.Span;
        }
        AddQuads(p, f, uv, c.Solid, rgb, tex, soft, spec, default, true, c.PerCorner, false);
    }

    /// Lathe a profile around Y. A power below one squares the outline.
    public void Lathe(Vec origin, ReadOnlySpan<Profile> profile, Paint c, string tex = "grain", int sides = 12,
                      double soft = .4, double spec = 0, UV? tile = null, UV ofs = default, double[]? v = null,
                      double phase = 0, double power = 1)
    {
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(sides);
        using var angles = new MeshBuffer<UV>(sides);
        Circle(angles.Span, phase, power);
        using var points = new MeshBuffer<Vec>(checked(profile.Length * sides));
        int index = 0;
        foreach (var ring in profile)
            foreach (var (x, z) in angles.Span)
                points.Span[index++] = new Vec(x * ring.Rx + ring.X, ring.Height, z * ring.Rz + ring.Z) + origin;
        Rings(points.Span, sides, c, tex, soft, spec, tile, ofs, v);
    }

    public void Lathe(Vec origin, double[][] profile, Paint c, string tex = "grain", int sides = 12,
                      double soft = .4, double spec = 0, UV? tile = null, UV ofs = default, double[]? v = null,
                      double phase = 0, double power = 1)
    {
        using var rows = new MeshBuffer<Profile>(profile.Length);
        for (int i = 0; i < profile.Length; i++) rows.Span[i] = profile[i];
        Lathe(origin, rows.Span, c, tex, sides, soft, spec, tile, ofs, v, phase, power);
    }

    internal static void Circle(Span<UV> values, double phase = 0, double power = 1)
    {
        for (int i = 0; i < values.Length; i++)
        {
            var (x, z) = Math.SinCos(i * 2.0 * Math.PI / values.Length + phase);
            values[i] = power == 1 ? new(x, z) : new(Signed(x, power), Signed(z, power));
        }

        static double Signed(double a, double exponent) => Math.Sign(a) * Math.Pow(Math.Abs(a), exponent);
    }

    /// Sweep a circle along the line while carrying its reference direction forward.
    public void Tube(ReadOnlySpan<Vec> pts, double r, Paint c, string tex = "grain", int sides = 8, double soft = .45,
                     double spec = 0, UV? tile = null, Vec? reference = null, bool cap = true) =>
        Tube(pts, [r], c, tex, sides, soft, spec, tile, reference, cap);

    public void Tube(ReadOnlySpan<Vec> pts, ReadOnlySpan<double> r, Paint c, string tex = "grain", int sides = 8,
                     double soft = .45, double spec = 0, UV? tile = null, Vec? reference = null, bool cap = true)
    {
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(sides);
        ArgumentOutOfRangeException.ThrowIfLessThan(pts.Length, 2, nameof(pts));
        if (r.Length != 1 && r.Length != pts.Length) throw new ArgumentException("Supply one radius per ring.", nameof(r));
        int bands = checked(pts.Length + (cap ? 2 : 0));
        using var points = new MeshBuffer<Vec>(checked(bands * sides));
        using var angles = new MeshBuffer<UV>(sides);
        using var arc = new MeshBuffer<double>(bands);
        Circle(angles.Span);
        TubeRings(pts, r, angles.Span, reference ?? Vec.UnitZ, points.Span[(cap ? sides : 0)..], arc.Span[(cap ? 1 : 0)..]);
        if (cap)
        {
            points.Span[..sides].Fill(pts[0]);
            points.Span[^sides..].Fill(pts[^1]);
            arc.Span[0] = 0;
            arc.Span[^1] = 1;
        }
        Skin(points.Span, sides, c, tex, soft, spec, tile ?? UV.One, default, arc.Span, cap);
    }

    internal static void TubeRings(ReadOnlySpan<Vec> line, ReadOnlySpan<double> r, ReadOnlySpan<UV> circle,
                                   Vec pole, Span<Vec> points, Span<double> arc)
    {
        Vec previous = default;
        int index = 0;
        arc[0] = 0;
        for (int j = 0; j < line.Length; j++)
        {
            Vec next = default;
            if (j + 1 < line.Length)
            {
                Vec delta = line[j + 1] - line[j];
                double length = delta.Length;
                arc[j + 1] = arc[j] + length;
                next = delta / (length + 1e-12);
            }
            var rotation = Model.Align((previous + next).Unit, pole);
            Vec x = rotation.Col(0);
            pole = rotation.Col(2);
            double radius = r.Length == 1 ? r[0] : r[j];
            foreach (var (s, c) in circle) points[index++] = line[j] + radius * (s * x + c * pole);
            previous = next;
        }
        double scale = Math.Max(1e-7, arc[line.Length - 1]);
        for (int i = 1; i < line.Length; i++) arc[i] /= scale;
    }

    /// Draw a sphere or an egg with three radii.
    public void Ball(Vec p, double r, Paint c, string tex = "grain", int sides = 10, double soft = .75, double spec = 0) =>
        Ball(p, new Vec(r), c, tex, sides, soft, spec);

    public void Ball(Vec p, Vec r, Paint c, string tex = "grain", int sides = 10, double soft = .75, double spec = 0)
    {
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(sides);
        int count = sides / 2 + 2;
        using var rows = new MeshBuffer<Profile>(count);
        double step = Math.PI / (count - 1);
        for (int i = 0; i < count; i++)
        {
            var (s, co) = Math.SinCos(i == count - 1 ? Math.PI / 2 : i * step - Math.PI / 2);
            rows.Span[i] = new(r.Y * s, r.X * co, r.Z * co);
        }
        Lathe(p, rows.Span, c, tex, sides, soft, spec);
    }
}
