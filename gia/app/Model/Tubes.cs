using System.Runtime.InteropServices;

namespace Gia;

/// Uncapped tubes with fixed radii and colours, drawn along moving centre lines.
public sealed class Tubes
{
    readonly record struct Strand(double[] Radius, UV[] Circle);
    readonly Strand[] strands;
    readonly Face[] faces;
    readonly Vec[] colours;
    readonly int width;
    public int Count => strands.Length;

    public Tubes(IEnumerable<(double[] Radius, int Sides, Vec[] Colour)> specs)
    {
        var rows = specs.ToArray();
        strands = new Strand[rows.Length];
        int points = 0, triangles = 0;
        for (int i = 0; i < rows.Length; i++)
        {
            var (radius, sides, colour) = rows[i];
            if (radius.Length < 2 || sides < 1 || colour.Length != radius.Length)
                throw new ArgumentException("Give each tube at least two rings and a colour for each ring.", nameof(specs));
            points = checked(points + radius.Length * sides);
            triangles = checked(triangles + (radius.Length - 1) * sides * 2);
            width = Math.Max(width, radius.Length);
        }

        colours = new Vec[points];
        faces = new Face[triangles];
        int offset = 0, cursor = 0;
        Dictionary<int, UV[]> circles = [];
        for (int i = 0; i < rows.Length; i++)
        {
            var (radius, sides, colour) = rows[i];
            if (!circles.TryGetValue(sides, out var circle))
            {
                circles.Add(sides, circle = new UV[sides]);
                Mesh.Circle(circle);
            }
            strands[i] = new((double[])radius.Clone(), circle);
            for (int j = 0; j < radius.Length; j++) colours.AsSpan(offset + j * sides, sides).Fill(colour[j]);
            var quads = Model.RingFaces(radius.Length, sides);
            foreach (var (a, b, c, d) in quads)
            {
                faces[cursor] = new(a + offset, b + offset, c + offset);
                faces[quads.Length + cursor] = new(a + offset, c + offset, d + offset);
                cursor++;
            }
            cursor += quads.Length;
            offset += radius.Length * sides;
        }
    }

    /// Add every tube in submission order, preserving a separate seam on each strip.
    public void Draw(Mesh m, Vec[][] lines, string tex, double soft, double spec, UV tile)
    {
        if (lines.Length != Count) throw new ArgumentException("Supply one line per tube.", nameof(lines));
        Draw(m, lines, null, tex, soft, spec, tile);
    }

    public void Draw(Mesh m, Vec[,] lines, string tex, double soft, double spec, UV tile)
    {
        if (lines.GetLength(0) != Count || lines.GetLength(1) < width)
            throw new ArgumentException("Supply one complete line per tube.", nameof(lines));
        Draw(m, null, lines, tex, soft, spec, tile);
    }

    void Draw(Mesh m, Vec[][]? rows, Vec[,]? grid, string tex, double soft, double spec, UV tile)
    {
        if (Count == 0) return;
        using var points = new MeshBuffer<Vec>(colours.Length);
        using var arc = new MeshBuffer<double>(width);
        using var map = new MeshBuffer<UV>(checked(faces.Length * 3));
        int offset = 0, cursor = 0;
        for (int i = 0; i < strands.Length; i++)
        {
            var (radius, circle) = strands[i];
            int count = radius.Length, sides = circle.Length;
            ReadOnlySpan<Vec> line = rows is not null ? rows[i].AsSpan(0, count)
                : MemoryMarshal.CreateReadOnlySpan(ref grid![i, 0], count);
            Mesh.TubeRings(line, radius, circle, Vec.UnitZ, points.Span[offset..], arc.Span);
            offset += count * sides;
            int half = (count - 1) * sides * 3;
            for (int j = 0; j < count - 1; j++)
            {
                double v = arc.Span[j], end = v + (arc.Span[j + 1] - v);
                for (int k = 0; k < sides; k++)
                {
                    double u = k / (double)sides, right = u + 1.0 / sides;
                    var chart = map.Span[cursor..];
                    chart[0] = chart[half] = new UV(u, v) * tile;
                    chart[1] = new UV(right, v) * tile;
                    chart[2] = chart[half + 1] = new UV(right, end) * tile;
                    chart[half + 2] = new UV(u, end) * tile;
                    cursor += 3;
                }
            }
            cursor += half;
        }
        m.Add(points.Span, faces, map.Span, colours, tex, soft, spec, cornerUv: true);
    }
}
