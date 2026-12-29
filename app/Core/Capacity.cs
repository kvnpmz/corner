using System.Globalization;

namespace Gia;

/// Respect host processor visibility, CPU quota and the operator’s configured ceiling.
public readonly record struct Capacity(int Visible, int Budget)
{
    public static readonly IReadOnlyDictionary<string, Func<Capacity, int>> Sizing =
        new Dictionary<string, Func<Capacity, int>>(StringComparer.Ordinal)
        {
            ["current"] = c => c.Visible / 2,
            ["quota"] = c => c.Budget / 2
        };

    public static int? Quota(string text)
    {
        var fields = text.Split((char[]?)null, StringSplitOptions.RemoveEmptyEntries);
        if (fields.Length != 2 || !Positive(fields[0], out var amount) || !Positive(fields[1], out var period)) return null;
        UInt128 count = amount / period;
        return count == 0 ? 1 : count > int.MaxValue ? int.MaxValue : (int)count;

        static bool Positive(string value, out UInt128 number)
        {
            number = 0;
            return value.Length is >= 1 and <= 20 && value.All(char.IsAsciiDigit) &&
                   UInt128.TryParse(value, NumberStyles.None, CultureInfo.InvariantCulture, out number) && number > 0;
        }
    }

    /// Count a sorted kernel CPU list, accepting individual numbers and disjoint ranges.
    public static int? Cpus(string text)
    {
        int previous = -1, count = 0;
        foreach (var item in text.Trim().Split(','))
        {
            var ends = item.Split('-');
            if (ends.Length > 2 || ends.Any(n => n.Length is < 1 or > 9 || !n.All(char.IsAsciiDigit))) return null;
            int first = int.Parse(ends[0], CultureInfo.InvariantCulture);
            int last = int.Parse(ends[^1], CultureInfo.InvariantCulture);
            if (previous >= first || first > last) return null;
            count += last - first + 1;
            previous = last;
        }
        return count;
    }

    /// Follow each cgroup v2 membership from this process up to its visible mount root.
    public static IEnumerable<string> Cgroups(string membership, string mounts)
    {
        string group = membership.Split('\n').FirstOrDefault(line => line.StartsWith("0::/", StringComparison.Ordinal))?[3..].TrimEnd() ?? "/";
        if (group.Split('/').Contains("..")) yield break;
        foreach (var line in mounts.Split('\n'))
        {
            if (!line.Contains(" - cgroup2 ", StringComparison.Ordinal)) continue;
            var fields = line.Split((char[]?)null, StringSplitOptions.RemoveEmptyEntries);
            if (fields.Length < 6) continue;
            string root = fields[3].Replace(@"\040", " "), mount = fields[4].Replace(@"\040", " ");
            if (!Path.IsPathFullyQualified(root) || !Path.IsPathFullyQualified(mount)) continue;
            string relative = Path.GetRelativePath(root, group);
            if (relative == ".." || relative.StartsWith("../", StringComparison.Ordinal)) continue;
            mount = Path.TrimEndingDirectorySeparator(Path.GetFullPath(mount));
            string path = Path.GetFullPath(relative, mount);
            while (path != mount)
            {
                yield return path;
                path = Path.GetDirectoryName(path)!;
            }
            yield return mount;
        }
    }

    public static Capacity Bound(int? visible, IEnumerable<int?> constraints, int ceiling = 0)
    {
        int available = visible is > 0 ? visible.Value : 1;
        int budget = ceiling > 0 ? Math.Min(ceiling, available) : available;
        foreach (int? n in constraints)
            if (n is > 0) budget = Math.Min(budget, n.Value);
        return new(available, budget);
    }

    public static Capacity Detect(int ceiling = 0)
    {
        if (ceiling is < 0 or > 4096) throw Failure.Usage("cpu_threads must be an integer from 0 to 4096");
        int visible = Cpus(Read("/sys/devices/system/cpu/online")) ?? Environment.ProcessorCount;
        var allowed = Read("/proc/self/status").Split('\n').FirstOrDefault(s => s.StartsWith("Cpus_allowed_list:", StringComparison.Ordinal));
        List<int?> limits = [];
        if (allowed != null) limits.Add(Cpus(allowed[(allowed.IndexOf(':') + 1)..]));
        foreach (var path in Cgroups(Read("/proc/self/cgroup"), Read("/proc/self/mountinfo")))
        {
            limits.Add(Quota(Read(Path.Combine(path, "cpu.max"))));
            limits.Add(Cpus(Read(Path.Combine(path, "cpuset.cpus.effective"))));
        }
        return Bound(visible, limits, ceiling);

        static string Read(string path)
        {
            try { return File.ReadAllText(path); }
            catch (Exception ex) when (ex is IOException or UnauthorizedAccessException) { return ""; }
        }
    }

    public int Workers(string policy = "current", int requested = 0, int useful = 6)
    {
        if (!Sizing.TryGetValue(policy, out var size)) throw Failure.Usage("sizing must be current or quota");
        if (requested is < 0 or > 6) throw Failure.Usage("mesh_workers must be an integer from 0 to 6");
        int target = requested == 0 ? size(this) : requested;
        return Math.Max(1, Math.Min(Math.Min(6, useful), Math.Min(Budget, target)));
    }

    public static int Count(Context ctx, int useful = 6) =>
        Detect(ctx.Settings.Number("limits.cpu_threads")).Workers(ctx.Settings.Text("limits.sizing", "current"),
              ctx.Settings.Number("limits.mesh_workers"), useful);

    public static object Plan(Settings cfg)
    {
        foreach (var (name, max) in new (string, int)[] { ("voice_slots", 64), ("render_slots", 64), ("transcribe_slots", 64),
                     ("cpu_threads", 4096), ("mesh_workers", 6), ("queue_timeout_seconds", 86400) })
        {
            var min = name == "queue_timeout_seconds" ? 1 : 0;
            var value = cfg.Number("limits." + name, min);
            if (value < min || value > max) throw Failure.Usage($"{name} must be an integer from {min} to {max}");
        }
        var capacity = Detect(cfg.Number("limits.cpu_threads"));
        var sizing = cfg.Text("limits.sizing", "current");
        return new
        {
            cpu_budget = capacity.Budget, visible = capacity.Visible, sizing,
            mesh_workers = capacity.Workers(sizing, cfg.Number("limits.mesh_workers")),
            transcribe_slots = cfg.Number("limits.transcribe_slots")
        };
    }
}
