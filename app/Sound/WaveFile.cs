using System.Runtime.InteropServices;
using static Gia.Data;

namespace Gia;

public static partial class Wave
{
    /// Write a stereo float WAV with a sample-count chunk.
    public static void WriteFloat(string path, float[] x, int rate = Sound.Rate) => Write(path, x, rate, 2);

    /// Write a repaired mono take at its original floating-point precision.
    public static void WriteMono(string path, float[] samples) => Write(path, samples, Sound.Rate, 1);

    static void Write(string path, float[] x, int rate, int channels)
    {
        Require(x.Length % channels == 0 && rate > 0, path, "write complete samples at a positive rate");
        using var file = File.Create(path);
        using var writer = new BinaryWriter(file);
        int bytes = checked(x.Length * sizeof(float));
        writer.Write("RIFF"u8);
        writer.Write(checked(50 + bytes));
        writer.Write("WAVEfmt "u8);
        writer.Write(18);
        writer.Write((short)3);
        writer.Write((short)channels);
        writer.Write(rate);
        writer.Write(checked(rate * 4 * channels));
        writer.Write((short)(4*channels));
        writer.Write((short)32);
        writer.Write((short)0);
        writer.Write("fact"u8);
        writer.Write(4);
        writer.Write(x.Length / channels);
        writer.Write("data"u8);
        writer.Write(bytes);
        writer.Write(MemoryMarshal.AsBytes(x.AsSpan()));
    }

    /// Validate a film layer's rate, channels, precision and length without decoding or resampling.
    public static float[] ReadLayer(string path, int samples, bool master = false)
    {
        Require(File.Exists(path), path, "restore the missing layer");
        using var input = File.OpenRead(path);
        using var reader = new BinaryReader(input);
        const string invalid = "invalid rate, depth, count or signal";
        int width = master ? 3 : 4;
        Require(samples > 0 && input.Length >= 44 && reader.ReadBytes(4).AsSpan().SequenceEqual("RIFF"u8)
            && reader.ReadUInt32() == input.Length - 8 && reader.ReadBytes(4).AsSpan().SequenceEqual("WAVE"u8), path, invalid);
        bool format = false;
        float[]? result = null;
        while (input.Position < input.Length)
        {
            Require(input.Length - input.Position >= 8, path, invalid);
            var id = reader.ReadBytes(4).AsSpan();
            long size = reader.ReadUInt32(), end = input.Position + size + size%2;
            Require(end <= input.Length, path, invalid);
            if (id.SequenceEqual("fmt "u8))
            {
                Require(!format && size >= 16, path, invalid);
                int tag = reader.ReadUInt16();
                Require(reader.ReadUInt16() == 2 && reader.ReadInt32() == Sound.Rate
                    && reader.ReadInt32() == Sound.Rate * width * 2 && reader.ReadUInt16() == width * 2
                    && reader.ReadUInt16() == width * 8, path, invalid);
                if (tag == 65534)
                {
                    Require(size >= 40 && reader.ReadUInt16() >= 22 && reader.ReadUInt16() == width * 8 &&
                        reader.ReadUInt32() is 0 or 3, path, invalid);
                    tag = reader.ReadInt32();
                    Require(reader.ReadBytes(12).AsSpan().SequenceEqual((ReadOnlySpan<byte>)
                        [0, 0, 16, 0, 128, 0, 0, 170, 0, 56, 155, 113]), path, invalid);
                }
                Require(tag == (master ? 1 : 3), path, invalid);
                format = true;
            }
            else if (id.SequenceEqual("data"u8))
            {
                Require(format && result == null && size == (long)samples * 2 * width, path, invalid);
                result = new float[checked(samples * 2)];
                if (master)
                {
                    var buffer = new byte[3*32768];
                    for (int i = 0; i < result.Length;)
                    {
                        int bytes = Math.Min(buffer.Length, 3*(result.Length-i));
                        input.ReadExactly(buffer, 0, bytes);
                        for (int j = 0; j < bytes; j += 3)
                        {
                            int value = buffer[j] | (buffer[j+1] << 8) | ((sbyte)buffer[j+2] << 16);
                            result[i++] = value / 8388608f;
                        }
                    }
                }
                else
                {
                    input.ReadExactly(MemoryMarshal.AsBytes(result.AsSpan()));
                    foreach (float value in result)
                        if (!float.IsFinite(value)) throw new Failure($"{path}: {invalid}");
                }
            }
            input.Position = end;
        }
        Require(result != null, path, invalid);
        return result;
    }
}
