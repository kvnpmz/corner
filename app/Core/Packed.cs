using System.Buffers;
using System.Runtime.InteropServices;

namespace Gia;

public static partial class Packed
{
    public const int Stride = 12;

    [LibraryImport("gia_native", EntryPoint = "rgb24")]
    private static unsafe partial int ReadPixels(nuint width, nuint height, byte* rgba, byte* rgb);

    [LibraryImport("gia_native", EntryPoint = "triangles")]
    private static unsafe partial int Expand(
        nuint vertices, nuint faces, double* points, ulong* indices,
        double* uv, double* rgb, double* tags, double tag, int cornerUv,
        int cornerRgb, double soft, double* rotation, double* position,
        double* scratch, float* output);

    /// Flip a bottom-up RGBA frame into top-down RGB and return the minimum luminance.
    public static unsafe int Rgb24(int width, int height, ReadOnlySpan<byte> rgba, Span<byte> rgb)
    {
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(width);
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(height);
        int count = checked(width * height);
        ArgumentOutOfRangeException.ThrowIfLessThan(rgba.Length, checked(4 * count), nameof(rgba));
        ArgumentOutOfRangeException.ThrowIfLessThan(rgb.Length, checked(3 * count), nameof(rgb));
        if (rgba.Overlaps(rgb))
            throw new ArgumentException("The frame and its RGB copy must have separate storage.", nameof(rgb));
        fixed (byte* source = rgba, destination = rgb)
            return ReadPixels((nuint)width, (nuint)height, source, destination);
    }

    /// Expand indexed triangles to positions, normals, UV, colours and a material tag per corner.
    public static unsafe void Triangles(
        ReadOnlySpan<double> points, ReadOnlySpan<ulong> indices, ReadOnlySpan<double> uv,
        ReadOnlySpan<double> rgb, ReadOnlySpan<double> rotation, ReadOnlySpan<double> position,
        Span<float> output, double soft = 0, double tag = 0, ReadOnlySpan<double> tags = default,
        bool cornerUv = false, bool cornerRgb = false)
    {
        int vertices = points.Length / 3;
        int faces = indices.Length / 3;
        if (points.Length % 3 != 0 || indices.Length % 3 != 0)
            throw new ArgumentException("Points and triangles require complete triples.");
        if (rotation.Length != 9 || position.Length != 3)
            throw new ArgumentException("The transform requires a 3 by 3 rotation and XYZ position.");
        if (uv.Length != checked(2 * (cornerUv ? indices.Length : vertices)))
            throw new ArgumentException("Expected two map coordinates per selected element.", nameof(uv));
        if (rgb.Length != checked(3 * (cornerRgb ? indices.Length : vertices)))
            throw new ArgumentException("Expected three colour channels per selected element.", nameof(rgb));
        if (!tags.IsEmpty && tags.Length != vertices)
            throw new ArgumentException("Expected one material tag per vertex.", nameof(tags));
        ArgumentOutOfRangeException.ThrowIfLessThan(output.Length, checked(Stride * indices.Length), nameof(output));
        if (faces == 0) return;
        if (vertices == 0)
            throw new ArgumentException("No points are available for the triangle indices.", nameof(points));

        Span<byte> bytes = MemoryMarshal.AsBytes(output);
        if (bytes.Overlaps(MemoryMarshal.AsBytes(points)) || bytes.Overlaps(MemoryMarshal.AsBytes(indices))
            || bytes.Overlaps(MemoryMarshal.AsBytes(uv)) || bytes.Overlaps(MemoryMarshal.AsBytes(rgb))
            || bytes.Overlaps(MemoryMarshal.AsBytes(rotation)) || bytes.Overlaps(MemoryMarshal.AsBytes(position))
            || bytes.Overlaps(MemoryMarshal.AsBytes(tags)))
            throw new ArgumentException("Packed vertices must have separate storage.", nameof(output));

        double[] scratch = ArrayPool<double>.Shared.Rent(checked((vertices + faces) * 3));
        try
        {
            fixed (double* p = points, map = uv, c = rgb, t = tags, rot = rotation, pos = position, work = scratch)
            fixed (ulong* f = indices)
            fixed (float* dst = output)
            {
                if (Expand((nuint)vertices, (nuint)faces, p, f, map, c, t, tag, cornerUv ? 1 : 0,
                           cornerRgb ? 1 : 0, soft, rot, pos, work, dst) == 0)
                    throw new ArgumentOutOfRangeException(nameof(indices), "A triangle refers to a missing point.");
            }
        }
        finally
        {
            ArrayPool<double>.Shared.Return(scratch);
        }
    }
}
