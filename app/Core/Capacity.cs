namespace Gia;

public readonly record struct Capacity(int Visible, int Budget)
{
    public static int? Quota(string text)
    {
        var parts = text.Split((char[]?)null, StringSplitOptions.RemoveEmptyEntries);
        if (parts.Length != 2 || !long.TryParse(parts[0], out var amount) || amount <= 0 ||
            !long.TryParse(parts[1], out var period) || period <= 0) return null;
        return (int)Math.Clamp(amount / period, 1, int.MaxValue);
    }

    public static int? Cpus(string text)
    {
        int end = -1, count = 0;
        foreach (var range in text.Trim().Split(','))
        {
            var pair = range.Split('-');
            if (pair.Length > 2 || pair.Any(s => s.Length is 0 or > 9 || !s.All(char.IsAsciiDigit)) ||
                !int.TryParse(pair[0], out var a) || !int.TryParse(pair[^1], out var b) || end >= a || b < a) return null;
            count += b - a + 1;
            end = b;
        }
        return count;
    }

    public int Workers(string policy, int requested = 0, int useful = 6)
    {
        var basis = policy switch { "current" => Visible, "quota" => Budget, _ => throw Failure.Usage("sizing must be current or quota") };
        return Math.Max(1, Math.Min(Math.Min(6, useful), Math.Min(Budget, requested == 0 ? basis / 2 : requested)));
    }

    public static Capacity Detect(int ceiling = 0)
    {
        static string Read(string path)
        {
            try { return File.ReadAllText(path); }
            catch (IOException) { return ""; }
            catch (UnauthorizedAccessException) { return ""; }
        }
        var visible = Cpus(Read("/sys/devices/system/cpu/online")) ?? Environment.ProcessorCount;
        var affinity = Read("/proc/self/status").Split('\n').FirstOrDefault(s => s.StartsWith("Cpus_allowed_list:"));
        var constraints = new List<int?> { visible, ceiling, Cpus(affinity?.Split(':')[1] ?? "") };
        var group = Read("/proc/self/cgroup").Split('\n').FirstOrDefault(s => s.StartsWith("0::/"))?[3..] ?? "/";
        if (!group.Split('/').Contains(".."))
        {
            foreach (var line in Read("/proc/self/mountinfo").Split('\n').Where(l => l.Contains(" - cgroup2 ")))
            {
                var parts = line.Split(' ');
                if (parts.Length < 6) continue;
                var root = parts[3].Replace(@"\040", " ");
                var mount = parts[4].Replace(@"\040", " ");
                if (root != group && !group.StartsWith(root.TrimEnd('/') + "/")) continue;
                for (var here = Path.Combine(mount, group[root.Length..].TrimStart('/')); ; here = Path.GetDirectoryName(here)!)
                {
                    constraints.Add(Quota(Read(Path.Combine(here, "cpu.max"))));
                    constraints.Add(Cpus(Read(Path.Combine(here, "cpuset.cpus.effective"))));
                    if (here == mount) break;
                }
            }
        }
        return new(visible, constraints.Where(n => n > 0).Min() ?? 1);
    }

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
