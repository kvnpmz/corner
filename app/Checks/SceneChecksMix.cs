using static System.Buffers.Binary.BinaryPrimitives;
using static Gia.Data;

namespace Gia;

public sealed partial class SceneChecks
{
    /// Read the native WAV samples so that integer saturation and out-of-range floats remain detectable.
    public static void CheckMix(string path, int frames)
    {
        int samples = checked(frames*Sound.Spf);
        string expected = $"expected 48 kHz stereo and {samples} samples per channel";
        Require(File.Exists(path),path,expected);
        using var input = File.OpenRead(path);
        using var reader = new BinaryReader(input);
        Require(input.Length >= 44 && reader.ReadBytes(4).AsSpan().SequenceEqual("RIFF"u8)
            && reader.ReadUInt32() == input.Length-8 && reader.ReadBytes(4).AsSpan().SequenceEqual("WAVE"u8),path,expected);
        int width = 0, tag = 0;
        bool seen = false;
        while (input.Position < input.Length)
        {
            Require(input.Length-input.Position >= 8,path,expected);
            var id = reader.ReadBytes(4).AsSpan();
            long bytes = reader.ReadUInt32(), end = input.Position+bytes+bytes%2;
            Require(end <= input.Length,path,expected);
            if (id.SequenceEqual("fmt "u8))
            {
                Require(width == 0 && bytes >= 16,path,expected);
                tag = reader.ReadUInt16();
                int channels = reader.ReadUInt16(), rate = reader.ReadInt32(), perSecond = reader.ReadInt32();
                int align = reader.ReadUInt16(), bits = reader.ReadUInt16();
                width = (bits+7)/8;
                Require(channels == 2 && rate == Sound.Rate && align == 2*width && perSecond == align*rate,
                    path,$"{expected}, got {rate} Hz {channels} channels");
                if (tag == 65534)
                {
                    Require(bytes >= 40 && reader.ReadUInt16() >= 22,path,expected);
                    input.Seek(6,SeekOrigin.Current);
                    tag = reader.ReadInt32();
                    Require(reader.ReadBytes(12).AsSpan().SequenceEqual((ReadOnlySpan<byte>)
                        [0,0,16,0,128,0,0,170,0,56,155,113]),path,expected);
                }
                Require(tag == 1 && bits is 8 or 16 or 24 or 32 or 64 || tag == 3 && bits is 32 or 64,path,expected);
            }
            else if (id.SequenceEqual("data"u8))
            {
                Require(!seen && width > 0 && bytes == (long)samples*width*2,path,expected);
                seen = true;
                ReadSamples(path,input,samples,width,tag);
            }
            input.Position = end;
        }
        Require(seen,path,expected);
    }

    private static void ReadSamples(string path, Stream input, int samples, int width, int tag)
    {
        byte[] chunk = new byte[32768*width];
        for (int first = 0; first < samples*2; first += 32768)
        {
            int length = Math.Min(32768,samples*2-first);
            input.ReadExactly(chunk,0,length*width);
            for (int j = 0; j < length; j++)
            {
                var value = chunk.AsSpan(j*width,width);
                bool bad = (tag,width) switch
                {
                    (1,1) => value[0] is 0 or 255,
                    (1,2) => ReadInt16LittleEndian(value) is short.MinValue or short.MaxValue,
                    (1,3) => (value[0] | (value[1]<<8) | (value[2]<<16)) is 0x800000 or 0x7fffff,
                    (1,4) => ReadInt32LittleEndian(value) is int.MinValue or >= 2_147_483_392,
                    (1,8) => ReadInt64LittleEndian(value) is long.MinValue or long.MaxValue,
                    (3,4) => ReadSingleLittleEndian(value) is not (>= -1 and <= 1),
                    (3,8) => ReadDoubleLittleEndian(value) is not (>= -1 and <= 1),
                    _ => throw new Failure($"{path}: unsupported WAV encoding")
                };
                if (bad) throw new Failure($"{path} invalid or saturated audio at sample {(first+j)/2} channel {j%2}");
            }
        }
    }
}
