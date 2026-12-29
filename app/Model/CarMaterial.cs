namespace Gia;

/// Tint, texture and shader selector used together on one vehicle surface.
public readonly record struct CarMaterial(Paint Colour, string Texture, int Tag)
{
    internal void Box(Mesh m, Vec center, Vec size, Mat? rot = null) =>
        m.Box(center, size, Colour, Texture, spec: Tag, rot: rot);

    internal void Quad(Mesh m, ReadOnlySpan<Vec> p) => m.Quad(p, Colour, Texture, spec: Tag);

    internal void Ball(Mesh m, Vec center, Vec size, int sides = 10) =>
        m.Ball(center, size, Colour, Texture, sides, spec: Tag);

    internal void Tube(Mesh m, ReadOnlySpan<Vec> p, double radius, int sides = 8, double soft = .45,
                       bool cap = true, UV? tile = null) =>
        m.Tube(p, radius, Colour, Texture, sides, soft, Tag, tile, cap: cap);

    internal void Tube(Mesh m, ReadOnlySpan<Vec> p, ReadOnlySpan<double> radius) =>
        m.Tube(p, radius, Colour, Texture, spec: Tag);

    internal void Lathe(Mesh m, Vec origin, ReadOnlySpan<Profile> profile, int sides = 12, double soft = .4) =>
        m.Lathe(origin, profile, Colour, Texture, sides, soft, Tag);
}
