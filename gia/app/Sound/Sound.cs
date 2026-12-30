namespace Gia;

public static partial class Sound
{
    public const int Rate = 48000;
    public const int Fps = 30;
    public const int Spf = Rate / Fps;

    /// Decode a recording to mono samples at 48 kHz.
    public static float[] Raw(string path) => Wave.Decode(path, 1, Rate);
}
