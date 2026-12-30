using System.Text.Json;

namespace Gia;

public sealed class Settings
{
    readonly Dictionary<string, string> entries = new(StringComparer.Ordinal);
    public string Text(string key, string fallback = "") => entries.GetValueOrDefault(key, fallback);
    public int Number(string key, int fallback = 0) => entries.TryGetValue(key, out var s)
        ? int.TryParse(s, out var value) ? value : throw Failure.Usage($"{key} must be an integer")
        : fallback;

    public Settings(string path)
    {
        string section = "";
        foreach (var raw in File.ReadLines(path))
        {
            var line = raw.Trim();
            if (line.Length == 0 || line[0] == '#') continue;
            if (line[0] == '[' && line[^1] == ']') { section = line[1..^1] + "."; continue; }
            var pair = line.Split('=', 2, StringSplitOptions.TrimEntries);
            if (pair.Length != 2 || string.IsNullOrEmpty(pair[0]) || pair[1].Length == 0)
                throw Failure.Usage($"Bad setting in {path}: {line}");
            var value = pair[1];
            if (value[0] == '"')
                value = value.Length>=2 && value[^1]=='"' && !value.AsSpan(1,value.Length-2).ContainsAny('"','\\') &&
                    !value.AsSpan(1,value.Length-2).ContainsAnyInRange('\0','\x1f')
                    ? value[1..^1] : JsonSerializer.Deserialize<string>(value)!;
            if (!entries.TryAdd(section + pair[0], value)) throw Failure.Usage($"Repeated setting {section}{pair[0]}");
        }
    }
}
