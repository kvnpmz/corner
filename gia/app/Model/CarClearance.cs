namespace Gia;

/// Test the moving coupe parts before ground-contact relief is applied to the tyres.
public static class CarClearance
{
    public static Tri[] Triangles(string name, Controls controls = default, string? tex = null, IEnumerable<int>? tags = null)
    {
        var part = PinkCoupe.Part(name);
        var batches = PinkCoupe.Blocks(name);
        var basis = controls.Rotation(part.Name);
        var selected = tags?.Select(t => (double)t).ToHashSet();
        IEnumerable<float[]> blocks = string.IsNullOrEmpty(tex) ? batches.Values : [batches[tex]];
        List<Vec> points = [];
        foreach (var block in blocks)
            for (int i = 0; i < block.Length; i += Packed.Stride)
            {
                if (selected != null && !selected.Contains(block[i + 11])) continue;
                Vec p = new(block[i], block[i + 1], block[i + 2]);
                points.Add(basis.TransformRow(p) + part.Pivot);
            }
        return MeshChecks.Triangles(System.Runtime.InteropServices.CollectionsMarshal.AsSpan(points));
    }

    public static Vec[] Crossings(Tri[] a, Tri[] b) => MeshChecks.Crossings(a, b, endMargin: 1e-6);
}
