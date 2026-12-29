using System.Diagnostics;
using System.Text.Json;

namespace Gia;

public class Failure(string message, int code = 1, string? next = null) : Exception(message)
{
    public int Code => code;
    public string? Next => next;
    public static Failure Usage(string message) => new(message, 2);
    public static Failure Refuse(string message, string? next = null) => new(message, 3, next);
    public static Failure Missing(string message) => new(message, 4);
}

[System.Text.Json.Serialization.JsonObjectCreationHandling(System.Text.Json.Serialization.JsonObjectCreationHandling.Populate)]
public sealed class Result
{
    public int Code { get; set; }
    public string? Token { get; set; }
    public string? Log { get; set; }
    public string? Run { get; set; }
    public int? Episode { get; set; }
    public int? MaxLines { get; set; }
    internal int LastSection { get; set; }
    public List<string> Summary { get; } = [];
    public List<string> Errors { get; } = [];
    public List<string> Next { get; } = [];
    public Dictionary<string, object?> Artifacts { get; } = [];
    public Dictionary<string, object?> Data { get; } = [];
    public Dictionary<string, object?> Extra { get; } = [];

    public Result Note(string line)
    {
        Summary.Add(line);
        return this;
    }

    public Result Suggest(string hint)
    {
        Next.Add(hint);
        return Note("NEXT " + hint);
    }

    public static Result From(Exception ex)
    {
        var result = new Result { Code = ex is Failure f ? f.Code : 4 }.Note("ERROR: " + ex.Message);
        result.Errors.Add(ex.Message);
        if (ex is Failure { Next: not null } error) result.Suggest(error.Next);
        return result;
    }

    static string Encode(Dictionary<string,object?> payload)
    {
        var bytes = new System.Buffers.ArrayBufferWriter<byte>(2048);
        using var writer = new Utf8JsonWriter(bytes,new JsonWriterOptions { Encoder=Files.Json.Encoder });
        void Item(object? obj)
        {
            switch (obj)
            {
                case null: writer.WriteNullValue(); break;
                case bool b: writer.WriteBooleanValue(b); break;
                case string s: writer.WriteStringValue(s); break;
                case int i: writer.WriteNumberValue(i); break;
                case double d: writer.WriteNumberValue(d); break;
                case IEnumerable<string> strings:
                    writer.WriteStartArray();
                    foreach (string text in strings) writer.WriteStringValue(text);
                    writer.WriteEndArray();
                    break;
                case Dictionary<string,object?> fields:
                    writer.WriteStartObject();
                    foreach (var (key,value) in fields)
                    {
                        writer.WritePropertyName(key);
                        Item(value);
                    }
                    writer.WriteEndObject();
                    break;
                case Dictionary<int,string> codes:
                    writer.WriteStartObject();
                    foreach (var (key,value) in codes) writer.WriteString(key.ToString(),value);
                    writer.WriteEndObject();
                    break;
                case Help.Listing[] list:
                    writer.WriteStartArray();
                    foreach (var entry in list)
                    {
                        writer.WriteStartObject();
                        writer.WriteString("name",entry.name);
                        writer.WriteString("help",entry.help);
                        writer.WriteEndObject();
                    }
                    writer.WriteEndArray();
                    break;
                case Help.Sample[] examples:
                    writer.WriteStartArray();
                    foreach (var entry in examples)
                    {
                        writer.WriteStartObject();
                        writer.WriteString("cmd",entry.cmd);
                        writer.WriteString("does",entry.does);
                        writer.WriteEndObject();
                    }
                    writer.WriteEndArray();
                    break;
                default: JsonSerializer.Serialize(writer,obj,Files.Json); break;
            }
        }
        Item(payload);
        writer.Flush();
        return System.Text.Encoding.UTF8.GetString(bytes.WrittenSpan);
    }

    /// Write the digest and exit status or a single machine-readable result.
    public int Emit(string cmd, bool json, bool quiet, long start, TextWriter output, int limit = 15)
    {
        var secs = Math.Round(Stopwatch.GetElapsedTime(start).TotalSeconds, 2);
        var token = Token ?? Code switch { 0 => "ok", 1 => "fail", 3 => "refused", 5 => "running", _ => "error" };
        bool delivery=cmd=="gia-release";
        if (json)
        {
            var summary=delivery ? Summary.Skip(LastSection).Where(line=>!line.StartsWith("NEXT ",StringComparison.Ordinal)) : Summary;
            var payload = new Dictionary<string, object?>
            {
                ["ok"] = Code == 0, ["result"] = token, ["cmd"] = cmd, ["episode"] = Episode,
                ["secs"] = secs, ["summary"] = summary.Take(15).ToArray(), ["artifacts"] = Artifacts,
                ["errors"] = Errors, ["next"] = Next, ["log"] = Log
            };
            if (Run != null) payload["run"] = Run;
            foreach (var (key, value) in Data) payload[key] = value;
            output.WriteLine(Encode(payload));
            return Code;
        }
        var budget = Math.Max(1, (MaxLines ?? limit) - 1);
        if (!quiet)
        {
            var keep = Summary.Count > budget ? budget - 1 : Summary.Count;
            for (var i = 0; i < keep; i++) output.WriteLine(Summary[i]);
            if (keep < Summary.Count) output.WriteLine($"... {Summary.Count - keep} more lines (use --json)");
        }
        output.Write($"RESULT {token} cmd={cmd} ep={Episode?.ToString() ?? "-"}");
        if (delivery) output.Write($" step={Data.GetValueOrDefault("step") ?? "-"} secs={secs:0.0#}");
        else output.Write($" secs={secs:F1}");
        if (Log != null) output.Write(" log=" + Log);
        foreach (var (key, value) in Extra) output.Write($" {key}={value}");
        if (Run != null) output.Write(" run=" + Run);
        output.WriteLine();
        return Code;
    }
}
