using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace Gia;

internal static class ReviewFiles
{
    internal static string ServiceHome => Environment.GetEnvironmentVariable("GIA_SERVICE_HOME") is {Length:>0} home
        ? home : Environment.GetFolderPath(Environment.SpecialFolder.UserProfile);

    internal static string Check(Context ctx,string name) => Files.Inside(ctx.Out,"checks",name);

    internal static bool Released(Context ctx) =>
        new[] {"checks/release/state.json","checks/release/approval.json","release/approval.json","release/finished.json"}
            .Any(s => File.Exists(Files.Inside(ctx.Out,s)));

    internal static bool Missing(Exception e) =>
        e is Failure or IOException or InvalidDataException or UnauthorizedAccessException or JsonException or ArgumentException or InvalidOperationException;

    internal static JsonArray Records(string path)
    {
        JsonArray rows = [];
        if (Files.Regular(path))
            foreach (string line in File.ReadLines(path))
                try
                {
                    if (JsonNode.Parse(line) is JsonObject obj) rows.Add(obj);
                }
                catch (JsonException) {}
        return rows;
    }

    /// Keep each answer on a single complete line, even after a preceding write was interrupted.
    internal static void Append(Context ctx,string name,JsonObject row)
    {
        string path = Check(ctx,name);
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        using var claim = Locks.Take(ctx,"record-"+name.Split('.')[0]+"-"+ctx.Episode,wait:-1);
        if (Path.Exists(path) && !Files.Singular(path)) throw Failure.Refuse("Record must be a single local file.");
        using var file = new FileStream(path,FileMode.OpenOrCreate,FileAccess.ReadWrite,FileShare.Read);
        if (file.Length > 0)
        {
            file.Seek(-1,SeekOrigin.End);
            bool torn = file.ReadByte() != '\n';
            if (torn) file.WriteByte((byte)'\n');
        }
        file.Write(Directed.Encode(row));
        file.Flush(true);
        Files.Own(path,ctx.Film);
    }

    internal static string At() => DateTime.UtcNow.ToString("yyyy-MM-ddTHH:mm:ssZ",System.Globalization.CultureInfo.InvariantCulture);

    internal static string Shorten(string text,int width)
    {
        string clean = string.Join(' ',text.Split((char[]?)null,StringSplitOptions.RemoveEmptyEntries));
        if (clean.Length <= width) return clean;
        int n = clean.LastIndexOf(' ',width-6);
        return n > 0 ? clean[..n]+" [...]" : "[...]";
    }
}
