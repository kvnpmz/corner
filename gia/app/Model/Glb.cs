using System.Buffers.Binary;
using System.Text.Json.Nodes;

namespace Gia;

/// The shared binary glTF format for props, vehicles and articulated figures.
public sealed record Glb(JsonObject Document, byte[] Binary)
{
    /// Read one glTF 2.0 scene with an embedded buffer.
    public static Glb Read(string path) => Parse(File.ReadAllBytes(path));

    public static Glb Parse(ReadOnlySpan<byte> raw)
    {
        if (raw.Length < 28 || !raw[..4].SequenceEqual("glTF"u8) || BinaryPrimitives.ReadUInt32LittleEndian(raw[4..]) != 2 ||
            BinaryPrimitives.ReadUInt32LittleEndian(raw[8..]) != raw.Length || !raw.Slice(16,4).SequenceEqual("JSON"u8))
            throw new InvalidDataException("Expected a binary glTF 2.0 scene");
        int n = BinaryPrimitives.ReadInt32LittleEndian(raw[12..]);
        if (n < 2 || n > raw.Length - 28 || n % 4 != 0) throw new InvalidDataException("Bad scene header length");
        var json = JsonNode.Parse(raw.Slice(20,n)).Obj();
        var body = raw[(20+n)..];
        if (!body.Slice(4,4).SequenceEqual("BIN\0"u8) || body.Length-8 != BinaryPrimitives.ReadInt32LittleEndian(body))
            throw new InvalidDataException("Incomplete scene buffer");
        return new Glb(json, body[8..].ToArray());
    }

    /// Restrict an embedded picture or attribute to its declared byte range.
    public byte[] Bytes(int bufferView) => View(bufferView).ToArray();

    ReadOnlySpan<byte> View(int index)
    {
        var v = Document["bufferViews"].Arr()[index].Obj();
        int start = v.I("byteOffset"), count = v["byteLength"].Int();
        if (v.I("buffer") != 0 || start < 0 || count < 0 || start > Binary.Length-count)
            throw new InvalidDataException($"Bad buffer view {index}");
        return Binary.AsSpan(start, count);
    }

    static double Scalar(int type, ReadOnlySpan<byte> data) => type switch
    {
        5120 => (sbyte)data[0], 5121 => data[0],
        5122 => BinaryPrimitives.ReadInt16LittleEndian(data), 5123 => BinaryPrimitives.ReadUInt16LittleEndian(data),
        5125 => BinaryPrimitives.ReadUInt32LittleEndian(data), 5126 => BinaryPrimitives.ReadSingleLittleEndian(data),
        _ => throw new InvalidDataException($"Unknown component type {type}")
    };

    void Fill(JsonObject source, int type, int cols, double[][] rows, int[]? indices = null)
    {
        int index = source["bufferView"].Int();
        var view = View(index);
        int size = type switch { 5120 or 5121 => 1, 5122 or 5123 => 2, 5125 or 5126 => 4,
            _ => throw new InvalidDataException("Unknown component type") };
        int start = source.I("byteOffset"), width = cols*size, stride = Document["bufferViews"]![index].Obj().I("byteStride");
        if (stride == 0) stride = width;
        int count = indices?.Length ?? rows.Length;
        if (stride < width || start < 0 || (count > 0 && (long)start + (count-1L)*stride + width > view.Length))
            throw new InvalidDataException($"Bad stride or range in view {index}");
        for (int i = 0, p = start; i < count; i++, p += stride)
        {
            var row = rows[indices?[i] ?? i];
            for (int j = 0; j < cols; j++) row[j] = Scalar(type,view[(p + size*j)..]);
        }
    }

    /// Retrieve raw components including interleaved and sparse attributes.
    public double[][] Accessor(int index)
    {
        var a = Document["accessors"].Arr()[index].Obj();
        int cols = a.S("type") switch { "SCALAR" => 1, "VEC2" => 2, "VEC3" => 3, "VEC4" => 4, "MAT4" => 16,
            _ => throw new InvalidDataException($"Unsupported attribute shape {a.S("type")}") };
        int type = a["componentType"].Int(), count = a["count"].Int();
        if (count < 0 || (long)count * cols > 32_000_000) throw new InvalidDataException("Bad attribute length");
        var rows = new double[count][];
        for (int i = 0; i < count; i++) rows[i] = new double[cols];
        if (a.ContainsKey("bufferView")) Fill(a,type,cols,rows);
        if (a["sparse"] is JsonObject sparse)
        {
            int patches = sparse["count"].Int();
            if (patches < 0 || patches > count) throw new InvalidDataException("Bad sparse attribute length");
            var input = sparse["indices"].Obj();
            int code = input.I("componentType");
            if (code is not (5121 or 5123 or 5125)) throw new InvalidDataException("Bad sparse index type");
            var temp = new double[patches][];
            for (int i = 0; i < patches; i++) temp[i] = new double[1];
            Fill(input,code,1,temp);
            int[] keys = temp.Select(r => checked((int)r[0])).ToArray();
            for (int i = 0; i < keys.Length; i++)
                if (keys[i] >= count || i > 0 && keys[i] <= keys[i-1]) throw new InvalidDataException("Bad sparse index");
            Fill(sparse["values"].Obj(),type,cols,rows,keys);
        }
        return rows;
    }

    public Vec[] Points(int index) => Accessor(index).Select(a => new Vec(a)).ToArray();
    public UV[] UVs(int index) => Accessor(index).Select(a => new UV(a[0],a[1])).ToArray();

    public Face[] Faces(int index)
    {
        var entries = Accessor(index);
        if (entries.Length % 3 != 0 || entries.Any(row => row.Length != 1)) throw new InvalidDataException("Expected a list of triangle indices");
        var result = new Face[entries.Length / 3];
        for (int i = 0; i < result.Length; i++) result[i] = new((int)entries[3*i][0],(int)entries[3*i+1][0],(int)entries[3*i+2][0]);
        return result;
    }
}
