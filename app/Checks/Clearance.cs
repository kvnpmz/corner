using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using People = System.Collections.Generic.IReadOnlyDictionary<string, (Gia.Pose Pose, Gia.Mesh Mesh)>;

namespace Gia;

/// Combine the film's own contact pairs with the crew's hand, face and prop checks.
public static partial class Clearance
{
    [GeneratedRegex(@"\btest_\w+", RegexOptions.CultureInvariant)]
    private static partial Regex TestName();

    /// Warn for every visible but unmeasured cast member who lacks a reason or a named test.
    public static string[] Unexplained(JsonObject report, JsonObject reasons, Func<string, bool> tested)
    {
        List<string> warnings = [];
        var skipped = report.O("skipped");
        foreach (string who in report.O("visible").Keys().Where(skipped.ContainsKey).Order(StringComparer.Ordinal))
        {
            if (!reasons.ContainsKey(who))
                warnings.Add($"{who} is on screen and nothing measures their feet and seams. Name the test in checks.unaudited or say why none is needed.");
            foreach (Match test in TestName().Matches(reasons.S(who)))
                if (!tested(test.Value))
                    warnings.Add($"checks.unaudited leaves {who} to {test.Value}, and there is no function {test.Value} in checks.lua.");
        }
        return warnings.ToArray();
    }

    static string[] Warnings(Play play, JsonObject report)
    {
        bool Exists(string test) => play.Lua.Present("checks") && play.Lua.Has("checks", test);
        return [.. Unexplained(report, play.Checks.O("unaudited"), Exists),
                .. play.Crew.Unchecked(play.Staging.Painters.ToHashSet(StringComparer.Ordinal))];
    }

    static ClearanceStage Stage(Play play)
    {
        bool checks = play.Lua.Present("checks");
        bool ground = checks && play.Lua.Has("checks", "floor");
        bool authored = checks && play.Lua.Has("checks", "crossings");
        bool automatic = play.Crew.Used();

        IEnumerable<ContactPair> Pairs(int frame, People people)
        {
            if (authored)
                foreach (var pair in play.Staging.Crossings(frame, people)) yield return pair;
            if (automatic)
                foreach (var pair in play.Crew.Crossings(play, frame, people)) yield return pair;
        }

        (ClearanceStage Stage, IDisposable Owner) Open()
        {
            var worker = new Play(play.Context, play.Show);
            try { return (Stage(worker), worker); }
            catch
            {
                worker.Dispose();
                throw;
            }
        }

        return new(play.Frames, play.Cast.ToDictionary(x => x.Key, x => (FigureDesign?)x.Value.Design),
            f => play.Cut[f].A("visible").Strings(), play.Person)
        {
            Floor = ground ? 0 : play.Checks.N("floor"),
            Ground = ground ? play.Staging.Floor : null,
            Crossings = authored || automatic ? Pairs : null,
            Skip = play.Checks.O("unaudited").ToDictionary(x => x.Key, x => x.Value.Str()),
            Open = Open
        };
    }

    /// Measure a selection in memory for rehearsal or every frame for a production check.
    public static (JsonObject Report, string[] Warnings) Survey(Play play, IReadOnlyList<int>? frames = null,
        int? workers = null, CancellationToken cancel = default)
    {
        var report = MeshChecks.Sweep(Stage(play), frames, workers ?? Capacity.Count(play.Context), cancel);
        return (report, Warnings(play, report));
    }

    /// Return raw overlap in millimetres, including every steady grip on the selected frame.
    public static JsonArray Contacts(Play play, int frame)
    {
        var people = Stage(play).PeopleAt(frame);
        List<ContactPair> pairs = [];
        if (play.Crew.Used()) pairs.AddRange(play.Crew.Crossings(play, frame, people, raw: true));
        if (play.Lua.Present("checks") && play.Lua.Has("checks", "crossings"))
            pairs.AddRange(play.Staging.Crossings(frame, people));
        var rows = new JsonArray();
        foreach (var (first, left, second, right, allow) in pairs)
        {
            var hit = MeshChecks.Penetration(left, right);
            rows.Add(new JsonObject
            {
                ["pair"] = $"{first} / {second}", ["mm"] = MeshChecks.Rounded(1000 * (hit?.Depth ?? 0), 2),
                ["at"] = hit?.At.ToJson(), ["give"] = MeshChecks.Rounded(1000 * allow, 2)
            });
        }
        return rows;
    }

    /// Record the clearance report before returning a verdict, including a failed one.
    public static JsonObject Run(Play play, string? reuse = null, bool fresh = false, Action<string>? log = null,
                                 CancellationToken cancel = default)
    {
        cancel.ThrowIfCancellationRequested();
        string folder = Files.Inside(play.Context.Out, "checks");
        string path = Files.Inside(folder, "clearance.json");
        string receipt = Files.Inside(play.Context.Out, "direction.json");
        string direction = Files.Sha(receipt);
        JsonObject record;
        string[] warnings;
        if (!fresh && !string.IsNullOrEmpty(reuse) && File.Exists(path) && Files.Sha(path) == reuse)
        {
            record = Files.Load(path).Obj();
            warnings = Warnings(play, record);
            log?.Invoke("REUSE clearance");
        }
        else
        {
            var (report, notes) = Survey(play, cancel: cancel);
            record = MeshChecks.Summary(report);
            warnings = notes;
        }
        cancel.ThrowIfCancellationRequested();
        if (Files.Sha(receipt) != direction) throw new Failure("The edit changed during clearance. Run the check again.");
        record["direction"] = direction;
        Directed.Publish(folder, new Dictionary<string, byte[]> { ["clearance.json"] = Directed.Encode(record) });
        foreach (string warning in warnings) log?.Invoke("WARN " + warning);
        var cases = record.A("cases");
        if (cases.Count != 0)
        {
            foreach (var item in cases.Take(5)) log?.Invoke("FAIL clearance " + item.Obj().S("text"));
            string more = cases.Count > 5 ? $", {cases.Count - 5} more in checks/clearance.json" : "";
            string plural = cases.Count > 1 ? "s" : "";
            throw new Failure($"clearance found {cases.Count} problem{plural}{more}. Fix the meshes or declare floor, crossings or unaudited in checks.lua.");
        }
        log?.Invoke("PASS clearance " + record.S("headline"));
        return record;
    }
}
