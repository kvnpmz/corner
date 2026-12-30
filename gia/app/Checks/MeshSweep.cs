using System.Diagnostics;
using System.Text.Json.Nodes;
using People = System.Collections.Generic.IReadOnlyDictionary<string, (Gia.Pose Pose, Gia.Mesh Mesh)>;

namespace Gia;

/// Visible cast, wardrobe and declared contact surfaces for a clearance worker.
public sealed record ClearanceStage(int Frames, IReadOnlyDictionary<string, FigureDesign?> Cast,
    Func<int, IEnumerable<string>> Visible, Func<string, int, (Pose Pose, Mesh Mesh)> Person)
{
    public double Floor { get; init; }
    public Func<string, int, Vec[], double[]>? Ground { get; init; }
    public Func<int, People, IEnumerable<ContactPair>>? Crossings { get; init; }
    public bool IncludeEdges { get; init; }
    public IReadOnlyDictionary<string, string> Skip { get; init; } = new Dictionary<string, string>();
    public Func<(ClearanceStage Stage, IDisposable Owner)>? Open { get; init; }

    public Dictionary<string, (Pose Pose, Mesh Mesh)> PeopleAt(int frame)
    {
        if ((uint)frame >= Frames) throw new Failure($"Frame {frame} outside the edit.");
        return Visible(frame).Distinct().ToDictionary(k => k, k => Person(k, frame));
    }
}

public static partial class MeshChecks
{
    readonly record struct Declared(string First, string Second, double Allow);
    sealed record FrameReport(int Frame, string[] Visible, Dictionary<string, Costume> Figures,
                              List<JsonObject> Problems, List<Declared> Pairs);

    static IEnumerable<(string, double)> Values(Costume measured)
    {
        yield return ("sole", measured.Sole);
        yield return ("join", measured.Join);
        yield return ("zero", measured.Zero);
        yield return ("duplicates", measured.Duplicates);
    }

    static bool Fails(string kind, double value) => kind switch
    {
        "join" => value >= JoinLimit,
        "sole" => value < SoleLimit,
        _ => value != 0
    };

    static JsonObject Problem(string kind, int frame, string first, string second, JsonNode value) =>
        new() { ["kind"] = kind, ["frame"] = frame, ["first"] = first, ["second"] = second, ["value"] = value };

    static void Worst(JsonObject worst, Costume measurement, int frame)
    {
        foreach (var (name, value) in Values(measurement))
        {
            if (worst[name] is JsonArray stored && (name == "sole" ? value >= stored[0].Num() : value <= stored[0].Num())) continue;
            worst[name] = new JsonArray(value, frame);
        }
    }

    static Costume Inspect(ClearanceStage stage, string key, int frame, Pose pose, Mesh mesh)
    {
        var design = stage.Cast.GetValueOrDefault(key) ?? throw new Failure("no ensemble costume maps");
        return Examine(pose, mesh, design, stage.Floor,
            stage.Ground == null ? null : xyz => stage.Ground(key, frame, xyz));
    }

    static FrameReport Frame(ClearanceStage stage, int frame, IReadOnlyDictionary<string, string> skipped)
    {
        var people = stage.PeopleAt(frame);
        Dictionary<string, Costume> figures = [];
        List<JsonObject> problems = [];
        List<Declared> pairs = [];
        foreach (var (key, (pose, mesh)) in people)
        {
            if (skipped.ContainsKey(key)) continue;
            try
            {
                var measured = Inspect(stage, key, frame, pose, mesh);
                figures.Add(key, measured);
                foreach (var (name, value) in Values(measured))
                    if (Fails(name, value)) problems.Add(Problem(name, frame, key, "", value));
            }
            catch (Exception error) when (error is Failure or ArgumentException)
            {
                problems.Add(Problem("costume", frame, key, "", error.Message));
            }
        }
        if (stage.Crossings != null)
            foreach (var (first, left, second, right, allow) in stage.Crossings(frame, people))
            {
                pairs.Add(new(first, second, allow));
                string? missing = left.All(v => v.Length == 0) ? first : right.All(v => v.Length == 0) ? second : null;
                if (missing != null)
                    problems.Add(Problem("empty", frame, first, second, missing));
                else if (Penetration(left, right, stage.IncludeEdges) is { } hit && hit.Depth > allow)
                {
                    var problem = Problem("crossing", frame, first, second, hit.Depth);
                    problem["allow"] = allow;
                    problem["hit"] = Hit(hit);
                    problems.Add(problem);
                }
            }
        return new(frame, people.Keys.ToArray(), figures, problems, pairs);
    }

    static IEnumerable<FrameReport> Measure(ClearanceStage stage, IReadOnlyList<int> frames,
        IReadOnlyDictionary<string, string> skipped, int size, int workers, CancellationToken cancel)
    {
        if (workers <= 1)
        {
            foreach (int f in frames)
            {
                cancel.ThrowIfCancellationRequested();
                yield return Frame(stage, f, skipped);
            }
            yield break;
        }

        (Func<int, FrameReport[]>, IDisposable) Open()
        {
            var (worker, owner) = stage.Open?.Invoke() ?? throw new Failure("Supply a clearance stage for each worker.");
            FrameReport[] Chunk(int start)
            {
                var rows = new FrameReport[Math.Min(size, frames.Count - start)];
                for (int i = 0; i < rows.Length; i++)
                {
                    cancel.ThrowIfCancellationRequested();
                    rows[i] = Frame(worker, frames[start + i], skipped);
                }
                return rows;
            }
            return (Chunk, owner);
        }
        int[] begins = Enumerable.Range(0, (frames.Count + size - 1) / size).Select(i => i * size).ToArray();
        using var pool = new PipelineWorkers<FrameReport[]>(begins, workers, Open, cancel);
        foreach (var chunk in pool.Read())
            foreach (var row in chunk) yield return row;
    }

    /// Check every visible figure and pair, combining worker results in requested frame order.
    public static JsonObject Sweep(ClearanceStage stage, IReadOnlyList<int>? frames = null, int workers = 1,
                                  CancellationToken cancel = default)
    {
        var clock = Stopwatch.StartNew();
        frames ??= Enumerable.Range(0, stage.Frames).ToArray();
        if (workers is < 1 or > 6) throw Failure.Usage("Choose one to six clearance workers");
        var skip = new Dictionary<string, string>(stage.Skip);
        foreach (var (key, design) in stage.Cast)
            if (design == null || string.IsNullOrEmpty(design.HeadMap) || string.IsNullOrEmpty(design.BandMap) ||
                string.IsNullOrEmpty(design.ShoesMap))
                skip.TryAdd(key, "no ensemble costume maps");
        int size = Math.Max(8, (frames.Count + workers * 4 - 1) / (workers * 4));
        workers = Math.Max(1, Math.Min(workers, (frames.Count + size - 1) / size));
        Dictionary<string, List<int>> visible = [], measured = [];
        Dictionary<(string, string), (List<int> On, double Low, double High)> declared = [];
        JsonObject figures = [], seen = [];
        JsonArray problems = [], contacts = [];
        int pairs = 0;
        static void Track(Dictionary<string, List<int>> history, string key, int frame)
        {
            if (!history.TryGetValue(key, out var on)) history.Add(key, on = []);
            on.Add(frame);
        }
        foreach (var row in Measure(stage, frames, skip, size, workers, cancel))
        {
            pairs += row.Pairs.Count;
            foreach (var issue in row.Problems) problems.Add(issue);
            foreach (var key in row.Visible) Track(visible, key, row.Frame);
            foreach (var (first, second, allow) in row.Pairs)
            {
                var id = (first, second);
                if (!declared.TryGetValue(id, out var entry)) entry = ([], allow, allow);
                entry.On.Add(row.Frame);
                declared[id] = (entry.On, Math.Min(entry.Low, allow), Math.Max(entry.High, allow));
            }
            foreach (var (key, value) in row.Figures)
            {
                Track(measured, key, row.Frame);
                if (!figures.ContainsKey(key)) figures[key] = new JsonObject { ["worst"] = new JsonObject() };
                Worst(figures.O(key).O("worst"), value, row.Frame);
            }
        }
        foreach (var (key, sequence) in visible) seen[key] = Data.Array(Spans(sequence));
        foreach (var (key, sequence) in measured)
        {
            figures.O(key)["frames"] = sequence.Count;
            figures.O(key)["on"] = Data.Array(Spans(sequence));
        }
        foreach (var ((first, second), (on, low, high)) in declared)
            contacts.Add(new JsonObject
            {
                ["first"] = first, ["second"] = second, ["on"] = Data.Array(Spans(on)),
                ["allow"] = new JsonArray(low, high)
            });
        return new JsonObject
        {
            ["frames"] = frames.Count, ["figures"] = figures, ["visible"] = seen, ["skipped"] = Data.Object(skip),
            ["pairs"] = pairs, ["declared"] = contacts, ["floor"] = stage.Ground == null ? stage.Floor : "function",
            ["problems"] = problems, ["seconds"] = Rounded(clock.Elapsed.TotalSeconds, 2), ["workers"] = workers
        };
    }

    /// Return each figure's worst wardrobe measurements and all nominated contact failures.
    public static JsonObject Audit(ClearanceStage stage, IReadOnlyList<int>? frames = null, bool strict = true,
        Func<int, People, IEnumerable<(string Actor, string Label, float[][] Left, float[][] Right)>>? pairs = null)
    {
        JsonObject results = [];
        foreach (int frame in frames ?? Enumerable.Range(0, stage.Frames).ToArray())
        {
            var people = stage.PeopleAt(frame);
            foreach (var (key, (pose, mesh)) in people)
            {
                if (!results.ContainsKey(key)) results[key] = new JsonObject
                {
                    ["frames"] = 0, ["worst"] = new JsonObject(), ["issues"] = new JsonArray()
                };
                var info = results.O(key);
                info["frames"] = info.I("frames") + 1;
                try { Worst(info.O("worst"), Inspect(stage, key, frame, pose, mesh), frame); }
                catch (Exception error) when (error is Failure or ArgumentException)
                {
                    info.A("issues").Add(new JsonArray(frame, error.Message));
                }
            }
            if (pairs != null)
                foreach (var (actor, label, left, right) in pairs(frame, people))
                {
                    try { Separate(left, right, frame, label, stage.IncludeEdges); }
                    catch (Exception error) when (error is Failure or ArgumentException)
                    {
                        results.O(actor).A("issues").Add(new JsonArray(frame, label, error.Message));
                    }
                }
        }
        if (!strict) return results;
        List<string> lines = [];
        foreach (var (key, data) in results)
        {
            var worst = data.Obj().O("worst");
            foreach (var name in new[] { "join", "sole", "duplicates", "zero" })
                if (worst[name] is JsonArray entry && Fails(name, entry[0].Num()))
                {
                    int frame = entry[1].Int();
                    lines.Add(Describe(Problem(name, frame, key, "", entry[0].Num()), frame, frame));
                }
            foreach (var issue in data.Obj().A("issues").Take(5).Select(Data.Arr))
                lines.Add(issue.Count > 2 ? $"{key}: {issue[2].Str()}" : $"frame {issue[0].Int()} {key} costume: {issue[1].Str()}");
        }
        if (lines.Count > 0) throw new Failure(string.Join("; ", lines));
        return results;
    }
}
