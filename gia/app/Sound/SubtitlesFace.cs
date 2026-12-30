using System.Runtime.InteropServices;
using System.Text;

namespace Gia;

/// Shape and rasterise a local font with the same Linux text stack as the approved films.
public sealed unsafe partial class FilmFont : IDisposable
{
    const string FreeType = "libfreetype.so.6";
    const string Raqm = "libraqm.so.0";

    [StructLayout(LayoutKind.Sequential)]
    struct Glyph
    {
        public uint Index;
        public int AdvanceX, AdvanceY, OffsetX, OffsetY;
        public uint Cluster;
        public nint Face;
    }

    [StructLayout(LayoutKind.Sequential)]
    struct FaceInfo
    {
        public nint Faces, Index, Flags, StyleFlags, Glyphs, Family, Style;
        public int Sizes;
        public nint Strikes;
        public int Maps;
        public nint Charmaps, ClientData, Finalizer, Left, Bottom, Right, Top;
        public ushort Units;
        public short Ascent, Descent, Height, MaxAdvance, MaxHeight, Underline, Thickness;
        public nint Slot;
    }

    [StructLayout(LayoutKind.Sequential)]
    struct Bitmap
    {
        public nint Library, Kind;
        public uint Format;
        public nint AdvanceX, AdvanceY;
        public int Left, Top, Height, Width, Pitch;
        public byte* Buffer;
        public ushort Grays;
        public byte Mode;
    }

    [LibraryImport(FreeType)] private static partial int FT_Init_FreeType(out nint library);
    [LibraryImport(FreeType)] private static partial int FT_Done_FreeType(nint library);
    [LibraryImport(FreeType, StringMarshalling = StringMarshalling.Utf8)]
    private static partial int FT_New_Face(nint library, string filename, nint index, out nint face);
    [LibraryImport(FreeType)] private static partial int FT_Done_Face(nint face);
    [LibraryImport(FreeType)] private static partial int FT_Set_Pixel_Sizes(nint face, uint width, uint height);
    [LibraryImport(FreeType)] private static partial uint FT_Get_Char_Index(nint face, nuint code);
    [LibraryImport(FreeType)] private static partial int FT_Load_Glyph(nint face, uint index, int flags);
    [LibraryImport(FreeType)] private static partial int FT_Get_Glyph(nint slot, out nint glyph);
    [LibraryImport(FreeType)] private static partial int FT_Glyph_To_Bitmap(ref nint glyph, int mode, nint origin, byte destroy);
    [LibraryImport(FreeType)] private static partial void FT_Done_Glyph(nint glyph);
    [LibraryImport(FreeType)] private static partial int FT_Stroker_New(nint library, out nint stroker);
    [LibraryImport(FreeType)] private static partial void FT_Stroker_Set(nint stroker, nint radius, int cap, int join, nint miter);
    [LibraryImport(FreeType)] private static partial int FT_Glyph_StrokeBorder(ref nint glyph, nint stroker, byte inside, byte destroy);
    [LibraryImport(FreeType)] private static partial void FT_Stroker_Done(nint stroker);
    [LibraryImport(Raqm)] private static partial nint raqm_create();
    [LibraryImport(Raqm)] private static partial void raqm_destroy(nint layout);
    [LibraryImport(Raqm)] private static partial int raqm_set_text_utf8(nint layout, byte* text, nuint length);
    [LibraryImport(Raqm)] private static partial int raqm_set_freetype_face(nint layout, nint face);
    [LibraryImport(Raqm)] private static partial int raqm_layout(nint layout);
    [LibraryImport(Raqm)] private static partial Glyph* raqm_get_glyphs(nint layout, out nuint count);

    sealed record Mask(int Left, int Top, int Width, int Height, byte[] Pixels);
    readonly Dictionary<(uint Index, int Stroke), Mask> bitmaps = [];
    readonly Dictionary<string, (Glyph[] Glyphs, double Width)> layout = new(StringComparer.Ordinal);
    readonly Lock sync = new();
    nint library, face, stroker;

    public int PixelSize { get; }
    internal bool Basic { get; init; }

    public FilmFont(string path, int size)
    {
        Data.Require(OperatingSystem.IsLinux() && IntPtr.Size == 8, "lettering", "use 64-bit Linux with FreeType and Raqm");
        Data.Require(File.Exists(path), "lettering", "restore " + path);
        Data.Require(size > 0, "lettering", "choose a positive font size");
        PixelSize = size;
        try
        {
            Check(FT_Init_FreeType(out library));
            Check(FT_New_Face(library, path, 0, out face));
            Check(FT_Set_Pixel_Sizes(face, 0, (uint)size));
            Check(FT_Stroker_New(library, out stroker));
        }
        catch
        {
            Dispose();
            throw;
        }
    }

    static void Check(int code)
    {
        if (code != 0) throw new Failure($"Cannot draw this font, FreeType returned {code}");
    }

    (Glyph[] Glyphs, double Width) Shape(string text)
    {
        ObjectDisposedException.ThrowIf(face == 0, this);
        if (text.Length == 0) return ([], 0);
        if (layout.TryGetValue(text, out var saved)) return saved;
        if (Basic)
        {
            var letters = text.EnumerateRunes().Select(letter => new Glyph
            {
                Index = FT_Get_Char_Index(face, (nuint)letter.Value), AdvanceX = LabelAdvance(letter) << 6
            }).ToArray();
            if (layout.Count >= 4096) layout.Clear();
            return layout[text] = (letters, letters.Sum(g => (long)g.AdvanceX) / 64d);
        }
        nint line = raqm_create();
        if (line == 0) throw new Failure("Cannot initialise Raqm");
        try
        {
            byte[] utf8 = Encoding.UTF8.GetBytes(text);
            fixed (byte* ptr = utf8)
            {
                if (raqm_set_text_utf8(line, ptr, (nuint)utf8.Length) == 0
                    || raqm_set_freetype_face(line, face) == 0 || raqm_layout(line) == 0)
                    throw new Failure($"Cannot shape {text}");
                var raw = raqm_get_glyphs(line, out nuint count);
                if (raw == null) throw new Failure($"Cannot draw {text}");
                var glyphs = new ReadOnlySpan<Glyph>(raw, checked((int)count)).ToArray();
                if (layout.Count >= 4096) layout.Clear();
                return layout[text] = (glyphs, glyphs.Sum(g => (long)g.AdvanceX) / 64d);
            }
        }
        finally { raqm_destroy(line); }
    }

    /// Return the horizontal advance in pixels, including kerning and ligatures.
    public double Width(string text)
    {
        lock (sync) return Shape(text).Width;
    }

    public bool Drawable(Rune rune)
    {
        lock (sync)
        {
            ObjectDisposedException.ThrowIf(face == 0, this);
            return Rune.IsWhiteSpace(rune) || FT_Get_Char_Index(face, (nuint)rune.Value) != 0;
        }
    }

    Mask Raster(uint index, int stroke)
    {
        if (bitmaps.TryGetValue((index, stroke), out var mask)) return mask;
        Check(FT_Load_Glyph(face, index, stroke > 0 ? 8 : 0));
        Check(FT_Get_Glyph(((FaceInfo*)face)->Slot, out nint glyph));
        try
        {
            if (stroke > 0)
            {
                FT_Stroker_Set(stroker, checked(stroke * 64), 1, 0, 0);
                Check(FT_Glyph_StrokeBorder(ref glyph, stroker, 0, 1));
            }
            Check(FT_Glyph_To_Bitmap(ref glyph, 0, 0, 1));
            var image = (Bitmap*)glyph;
            int w = image->Width, h = image->Height;
            var pixels = new byte[checked(w * h)];
            if (w != 0 && h != 0)
            {
                Data.Require(image->Mode == 2, "lettering", "use a scalable, greyscale outline font");
                for (int y = 0; y < h; y++)
                    new ReadOnlySpan<byte>(image->Buffer + y * image->Pitch, w).CopyTo(pixels.AsSpan(y * w));
            }
            if (bitmaps.Count >= 2048) bitmaps.Clear();
            return bitmaps[(index, stroke)] = new(image->Left, image->Top, w, h, pixels);
        }
        finally { FT_Done_Glyph(glyph); }
    }

    /// Draw a row into an eight-bit opacity mask from its left baseline.
    public void Draw(Span<byte> pixels, int width, int x, int baseline, string text, int stroke = 0, int fractionX = 0, int fractionY = 0)
    {
        Data.Require(width > 0 && pixels.Length % width == 0 && stroke >= 0, "lettering", "supply complete rows and a nonnegative stroke");
        int height = pixels.Length / width;
        lock (sync)
        {
            int penX = fractionX, penY = -fractionY;
            foreach (var g in Shape(text).Glyphs)
            {
                var mask = Raster(g.Index, stroke);
                int left = x + ((penX + g.OffsetX + 32) >> 6) + mask.Left;
                int top = baseline - ((penY + g.OffsetY + 32) >> 6) - mask.Top;
                penX += g.AdvanceX;
                penY += g.AdvanceY;
                int first = Math.Max(0, -left), limit = Math.Min(mask.Width, width - left);
                for (int v = Math.Max(0, -top); v < Math.Min(mask.Height, height - top); v++)
                    for (int u = first; u < limit; u++)
                    {
                        int at = (v + top) * width + u + left;
                        int a = mask.Pixels[v * mask.Width + u];
                        pixels[at] = (byte)(a + ((255 - a) * pixels[at] + 127) / 255);
                    }
            }
        }
    }

    public void Dispose()
    {
        lock (sync)
        {
            if (stroker != 0) { FT_Stroker_Done(stroker); stroker = 0; }
            if (face != 0) { FT_Done_Face(face); face = 0; }
            if (library != 0) { FT_Done_FreeType(library); library = 0; }
        }
        GC.SuppressFinalize(this);
    }

    ~FilmFont() { Dispose(); }
}
