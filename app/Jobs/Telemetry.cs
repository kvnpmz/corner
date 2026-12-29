using System.Diagnostics;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace Gia;

/// Keep bounded observations of waiting and execution without storing recordings or transcripts.
public static class Telemetry
{
    const int Limit=65536;
    public static double Now => (DateTime.UtcNow.Ticks-DateTime.UnixEpoch.Ticks)/(double)TimeSpan.TicksPerSecond;
    public static double Seconds => Stopwatch.GetTimestamp()/(double)Stopwatch.Frequency;

    public static JsonObject Request(Context ctx,string? pool=null,int slots=0)
    {
        var result=Data.Object(Capacity.Plan(ctx.Settings));
        result["version"]=1;
        result["id"]=Guid.NewGuid().ToString("N");
        result["requested"]=Now;
        result["pool"]=pool;
        result["slots"]=slots;
        return result;
    }

    public static JsonObject Durations(double start,double? admitted,double? work,double end,double? queued=null) =>
        Data.Object(new
        {
            queue_seconds=queued==null ? 0 : Math.Round((admitted ?? end)-queued.Value,6),
            execution_seconds=work==null ? 0 : Math.Round(end-work.Value,6),
            total_seconds=Math.Round(end-start,6)
        });

    static string Name(Context ctx,string run,string suffix)
    {
        if (run.Length!=32 || !run.All(char.IsAsciiHexDigit)) throw Failure.Refuse("Invalid run identifier");
        return Files.Inside(Locks.Folder(ctx),"run-"+run+suffix);
    }

    public static void Cancel(Context ctx,string run)
    {
        string path=Name(ctx,run,".stop");
        Files.Write(path,"");
    }

    public static bool Cancelled(Context ctx,string run) => File.Exists(Name(ctx,run,".stop"));

    static readonly Lock Gate=new();
    public static void Append(string path,object data,int limit=int.MaxValue,int maximum=int.MaxValue)
    {
        var bytes=Encoding.UTF8.GetBytes(JsonSerializer.Serialize(data,Files.Json)+"\n");
        if (bytes.Length>maximum) return;
        lock (Gate)
        {
            Directory.CreateDirectory(Path.GetDirectoryName(path)!);
            if (File.Exists(path) && !Files.Singular(path)) throw Failure.Refuse("Invalid event log "+path);
            using var output=new FileStream(path,FileMode.Append,FileAccess.Write,FileShare.ReadWrite);
            if (output.Length<limit) output.Write(bytes);
        }
    }

    public static void Note(Context ctx,string run,string stage,object details)
    {
        try
        {
            var row=Data.Object(details);
            row["stage"]=stage;
            row["at"]=Now;
            Append(Name(ctx,run,".jsonl"),row,Limit,1024);
        }
        catch (Exception e) when (e is Failure or IOException or UnauthorizedAccessException) {}
    }

    public static JsonArray Collect(Context ctx,string run,bool finish=false)
    {
        var rows=new JsonArray();
        try
        {
            string path=Name(ctx,run,".jsonl");
            if (finish) File.Delete(Name(ctx,run,".stop"));
            if (!Files.Singular(path)) return rows;
            using (var file=File.Open(path,FileMode.Open,FileAccess.Read,FileShare.ReadWrite))
            {
                var bytes=new byte[Math.Min(Limit+1024,file.Length)];
                int count=file.ReadAtLeast(bytes,bytes.Length,throwOnEndOfStream:false);
                foreach (var line in Encoding.UTF8.GetString(bytes,0,count).Split('\n',StringSplitOptions.RemoveEmptyEntries))
                {
                    try
                    {
                        if (JsonNode.Parse(line) is JsonObject row && row["stage"].IsString()) rows.Add(row);
                    }
                    catch (JsonException) {}
                }
            }
            if (finish) File.Delete(path);
        }
        catch (Exception e) when (e is Failure or IOException or UnauthorizedAccessException) {}
        return rows;
    }
}
