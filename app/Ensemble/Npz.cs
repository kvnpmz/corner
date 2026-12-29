using System.Runtime.InteropServices;
using System.Text;
using System.Text.RegularExpressions;
using System.IO.Compression;

namespace Gia;

/// Load the named, row-major arrays in one of the workshop's compressed model files.
public sealed class Npz
{
    readonly Dictionary<string, Npy> arrays = new(StringComparer.Ordinal);

    public Npz(string path)
    {
        using var zip = ZipFile.OpenRead(path);
        foreach (var entry in zip.Entries)
        {
            if (!entry.FullName.EndsWith(".npy", StringComparison.Ordinal)) continue;
            using var stream = entry.Open();
            string key = entry.FullName[..^4];
            if (!arrays.TryAdd(key, Npy.Read(stream, entry.Length)))
                throw new InvalidDataException($"Repeated array {key} in {path}");
        }
    }

    public static Npz Load(string path) => new(path);
    public Npy this[string key] => arrays.TryGetValue(key, out var value) ? value : throw new InvalidDataException($"Missing model array {key}");
    public IEnumerable<string> Keys => arrays.Keys;
    public bool ContainsKey(string key) => arrays.ContainsKey(key);
}

public sealed class Npy
{
    public string Dtype { get; }
    public int[] Shape { get; }
    public int Count { get; }
    readonly int itemSize;
    readonly byte[] data;

    Npy(string dtype, int[] shape, byte[] bytes, int size)
    {
        Dtype = dtype;
        Shape = shape;
        data = bytes;
        itemSize = size;
        Count = data.Length / itemSize;
    }

    /// Decode NumPy versions one through three without evaluating Python source or object payloads.
    public static Npy Read(Stream stream, long length)
    {
        if (!BitConverter.IsLittleEndian) throw new PlatformNotSupportedException("Model arrays need a little-endian machine.");
        using var reader = new BinaryReader(stream, Encoding.ASCII, true);
        if (!reader.ReadBytes(6).AsSpan().SequenceEqual(new byte[] { 0x93, 78, 85, 77, 80, 89 }))
            throw new InvalidDataException("Invalid NumPy signature.");
        int major = reader.ReadByte(), minor = reader.ReadByte();
        if (major is < 1 or > 3 || minor != 0) throw new InvalidDataException($"Unsupported NumPy version {major}.{minor}");
        int headerSize = major == 1 ? reader.ReadUInt16() : reader.ReadInt32();
        if (headerSize is < 1 or > 1048576) throw new InvalidDataException("Invalid NumPy header length.");
        string header = (major == 3 ? Encoding.UTF8 : Encoding.Latin1).GetString(reader.ReadBytes(headerSize));
        string Field(string name, string pattern)
        {
            var match = Regex.Match(header, $"'{name}'\\s*:\\s*{pattern}");
            return match.Success ? match.Groups[1].Value : throw new InvalidDataException($"Cannot read NumPy {name}.");
        }
        if (Field("fortran_order", "(True|False)") != "False")
            throw new InvalidDataException("Convert the array to row-major order.");
        string dtype = Field("descr", "'([^']+)'");
        string dims = Field("shape", @"\(([0-9, ]*)\)");
        int[] shape = dims.Split(',', StringSplitOptions.TrimEntries | StringSplitOptions.RemoveEmptyEntries).Select(int.Parse).ToArray();
        int size = dtype switch
        {
            "|u1" or "|i1" or "|b1" => 1,
            "<i2" or "<u2" => 2,
            "<f4" or "<i4" or "<u4" => 4,
            "<f8" or "<i8" or "<u8" => 8,
            _ when dtype.StartsWith("<U", StringComparison.Ordinal) && int.TryParse(dtype.AsSpan(2), out int chars) && chars > 0 => checked(chars * 4),
            _ when dtype.StartsWith("|S", StringComparison.Ordinal) && int.TryParse(dtype.AsSpan(2), out int bytes) && bytes > 0 => bytes,
            _ => throw new InvalidDataException($"Unsupported NumPy data type {dtype}.")
        };
        int count = shape.Aggregate(1, (total, n) => checked(total * n));
        int byteCount = checked(size * count);
        if ((long)byteCount + headerSize + (major == 1 ? 10 : 12) != length)
            throw new InvalidDataException("NumPy data size does not match the array dimensions.");
        var data = GC.AllocateUninitializedArray<byte>(byteCount);
        stream.ReadExactly(data);
        return new Npy(dtype, shape, data, size);
    }

    void ExpectWidth(int n)
    {
        if (Shape.Length == 0 || Shape[^1] != n) throw new InvalidDataException($"Expected rows of {n} values.");
    }

    public string[] Strings()
    {
        Encoding decoder = Dtype[..2] switch
        {
            "<U" => Encoding.UTF32,
            "|S" => Encoding.UTF8,
            _ => throw new InvalidDataException($"Expected text in place of {Dtype}.")
        };
        var result = new string[Count];
        for (int i = 0; i < Count; i++) result[i] = decoder.GetString(data, i * itemSize, itemSize).TrimEnd('\0');
        return result;
    }

    public byte[] Bytes() => data.ToArray();
    public double[] Doubles() => Dtype switch
    {
        "<f8" => MemoryMarshal.Cast<byte, double>(data.AsSpan()).ToArray(),
        "<f4" => System.Array.ConvertAll(Singles(), v => (double)v),
        _ => System.Array.ConvertAll(Longs(), v => (double)v)
    };

    public float[] Singles() => Dtype == "<f4" ? MemoryMarshal.Cast<byte, float>(data.AsSpan()).ToArray() :
        System.Array.ConvertAll(Doubles(), v => (float)v);

    public long[] Longs()
    {
        if (Dtype == "<i8") return MemoryMarshal.Cast<byte, long>(data.AsSpan()).ToArray();
        var result = new long[Count];
        for (int i = 0; i < Count; i++)
        {
            int at = i * itemSize;
            result[i] = Dtype switch
            {
                "|u1" or "|b1" => data[at],
                "|i1" => (sbyte)data[at],
                "<i2" => BitConverter.ToInt16(data, at),
                "<u2" => BitConverter.ToUInt16(data, at),
                "<i4" => BitConverter.ToInt32(data, at),
                "<u4" => BitConverter.ToUInt32(data, at),
                "<u8" => checked((long)BitConverter.ToUInt64(data, at)),
                _ => throw new InvalidDataException($"Expected integers in place of {Dtype}.")
            };
        }
        return result;
    }

    public int[] Integers() => System.Array.ConvertAll(Longs(), n => checked((int)n));

    public Vec[] Vectors()
    {
        ExpectWidth(3);
        return Dtype == "<f8" ? MemoryMarshal.Cast<byte, Vec>(data.AsSpan()).ToArray()
            : MemoryMarshal.Cast<double, Vec>(Doubles().AsSpan()).ToArray();
    }

    public Face[] Faces()
    {
        ExpectWidth(3);
        return Dtype == "<i8" ? MemoryMarshal.Cast<byte, Face>(data.AsSpan()).ToArray()
            : MemoryMarshal.Cast<long, Face>(Longs().AsSpan()).ToArray();
    }

    public UV[] UVs()
    {
        ExpectWidth(2);
        return Dtype == "<f8" ? MemoryMarshal.Cast<byte, UV>(data.AsSpan()).ToArray()
            : MemoryMarshal.Cast<double, UV>(Doubles().AsSpan()).ToArray();
    }
}
