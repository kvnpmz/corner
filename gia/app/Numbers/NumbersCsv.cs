using System.IO.Compression;
using System.Text;
using System.Text.Json.Nodes;

namespace Gia;

/// Use the original CSV order, quoting, line endings and empty fields for unknown readings.
public static class NumbersCsv
{
    public static JsonObject Row(Dictionary<string,string> data) => Data.Object(data);
    public static List<Dictionary<string,string>> Read(string folder,string file) => SavedNumbers.Read(Files.Inside(folder,file));

    public static string Field(JsonNode? value) => value switch
    {
        null=>"",
        JsonValue v when v.TryGetValue<bool>(out bool b)=>b ? "True" : "False",
        _=>value.ToString()
    };

    public static string Text(IEnumerable<JsonObject> rows,string[]? fields=null)
    {
        var output=new StringBuilder();
        void Line(IEnumerable<string> values)
        {
            bool first=true;
            foreach (string text in values)
            {
                if (!first) output.Append(',');
                first=false;
                if (text.AsSpan().IndexOfAny(",\"\r\n")>=0)
                    output.Append('"').Append(text.Replace("\"","\"\"")).Append('"');
                else output.Append(text);
            }
            output.Append("\r\n");
        }
        using var records=rows.GetEnumerator();
        bool more=records.MoveNext();
        fields??=more ? [..records.Current.Keys()] : throw new CaptureProblem("Missing table headings");
        Line(fields);
        while (more)
        {
            var row=records.Current;
            Line(fields.Select(k=>Field(row[k])));
            more=records.MoveNext();
        }
        return output.ToString();
    }

    static readonly uint[] Checks=Enumerable.Range(0,256).Select(i=>
    {
        uint n=(uint)i;
        for (int j=0;j<8;j++) n=(n&1)==0 ? n>>1 : n>>1 ^ 0xedb88320u;
        return n;
    }).ToArray();

    /// Check the size and CRC of every member before reading one table in memory.
    public static List<Dictionary<string,string>> Native(string path,string member="Table data.csv")
    {
        const int limit=100_000_000;
        if (!NumbersStore.Has(path)) throw new FileNotFoundException("Missing native download",path);
        try
        {
            using var zip=ZipFile.OpenRead(path);
            long size=0;
            foreach (var item in zip.Entries)
            {
                if (item.Length<0 || item.Length>limit-size) throw new InvalidDataException();
                size+=item.Length;
            }
            using var csv=new MemoryStream();
            bool found=false;
            byte[] buffer=new byte[65536];
            foreach (var item in zip.Entries)
            {
                bool keep=item.FullName==member;
                if (keep && found) throw new InvalidDataException();
                found|=keep;
                using var source=item.Open();
                uint crc=uint.MaxValue;
                long count=0;
                int n;
                while ((n=source.Read(buffer))>0)
                {
                    count+=n;
                    if (count>item.Length) throw new InvalidDataException();
                    for (int i=0;i<n;i++) crc=(crc>>8)^Checks[(crc^buffer[i])&255];
                    if (keep) csv.Write(buffer,0,n);
                }
                if (count!=item.Length || ~crc!=item.Crc32) throw new InvalidDataException();
            }
            if (!found) throw new InvalidDataException();
            csv.Position=0;
            using var reader=new StreamReader(csv,new UTF8Encoding(true,true),false);
            return SavedNumbers.Read(reader);
        }
        catch (Exception error) when (error is InvalidDataException or DecoderFallbackException or NotSupportedException)
        {
            throw new CaptureProblem("Invalid download "+Path.GetFileName(path));
        }
    }
}
