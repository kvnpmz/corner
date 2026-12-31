using System.Text.Json;
using System.Text.Json.Nodes;

namespace Gia;

public static class Kept
{
    static readonly AsyncLocal<int> Forcing=new();

    sealed class Force : IDisposable
    {
        public Force() => Forcing.Value++;
        public void Dispose() => Forcing.Value--;
    }

    public static IDisposable? RequireFresh(bool force) => force ? new Force() : null;
    public static bool Fresh => Forcing.Value!=0 || !string.IsNullOrEmpty(Environment.GetEnvironmentVariable("GIA_FRESH"));
    public static string Digest(object value) => Directed.Digest(Directed.Encode(value));

    /// Name a measuring program by the actual bytes it runs.
    public static JsonObject Program(params string[] files)
    {
        var result = new JsonObject();
        foreach (var file in files) result[file] = Files.Sha(file);
        return result;
    }

    static JsonObject Read(string path)
    {
        if (!File.Exists(path)) return [];
        try
        {
            var record = Files.Load(path).Obj();
            if (record["answers"] is JsonObject known && record.S("checksum") == Digest(known)) return known;
        }
        catch (Exception error) when (error is IOException or JsonException or Failure or ArgumentException) { }
        return [];
    }

    /// Ask only about new items and keep every answer needed for this batch, plus the most recent unused ones.
    public static (JsonNode[] Answers,int Misses) Answers(Context ctx,string kind,object judge,
        IReadOnlyList<JsonNode> items,Func<int[],IEnumerable<JsonNode>> ask,int most=2000,bool fresh=false)
    {
        if (!Directions.Identifier(kind) || most < 0) throw new Failure("Invalid measurement cache name or limit");
        string path = Files.Inside(ctx.Out,"cache",kind+".json");
        var keys = items.Select(item => Digest(new object[] { judge,item })).ToArray();
        var known = Read(path);
        var needed = new Dictionary<string,JsonNode>(StringComparer.Ordinal);
        if (!fresh && !Fresh)
            foreach (string key in keys) if (known[key] is { } answer) needed[key] = answer;
        var missing = Enumerable.Range(0,keys.Length).Where(i => !needed.ContainsKey(keys[i])).ToArray();
        if (kind == "heard") missing = missing.DistinctBy(i => keys[i]).ToArray();
        if (Resources.RunId is string run)
            Telemetry.Note(ctx,run,"cache",new {kind,hits=keys.Count(needed.ContainsKey),misses=missing.Length});
        if (missing.Length > 0)
        {
            var replies = ask(missing).ToArray();
            if (replies.Length != missing.Length || replies.Any(x => x == null))
                throw new Failure($"{kind} returned an incomplete batch of measurements");
            for (int i=0; i<missing.Length; i++) needed[keys[missing[i]]] = replies[i];
            var kept = new JsonObject();
            foreach (var (key,answer) in known.Where(p => !needed.ContainsKey(p.Key)).TakeLast(most))
                kept[key] = answer?.DeepClone();
            foreach (var (key,answer) in needed) kept[key] = answer.DeepClone();
            Files.Save(path,new { answers = kept, checksum = Digest(kept) });
        }
        return (keys.Select(k => needed[k].DeepClone()).ToArray(),missing.Length);
    }
}
