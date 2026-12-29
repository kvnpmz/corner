using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.Data;

namespace Gia;

/// Keep one line per round that ran a real check, so old findings can be traced after reports change.
public static partial class Attempts
{
    public const string Name = "attempts.jsonl", Gates = "review-production-gates";

    [GeneratedRegex(@", \d+ edge crossings, deepest at \([^)]*\)")]
    private static partial Regex Detail();

    [GeneratedRegex(@"\d+(?:\.\d+)?")]
    private static partial Regex Numbers();

    public static JsonObject? Sweep(Context ctx)
    {
        try
        {
            var report = Files.Load(ReviewFiles.Check(ctx,"clearance.json")).Obj();
            string cut = Files.Inside(ctx.Out,"direction.json");
            return File.Exists(cut) && report.S("direction") == Files.Sha(cut) ? report : null;
        }
        catch (Exception e) when (ReviewFiles.Missing(e)) { return null; }
    }

    static string? Commit(Context ctx)
    {
        if (!Directory.Exists(ctx.PathTo(".git")) && !File.Exists(ctx.PathTo(".git"))) return null;
        string part = Path.GetRelativePath(ctx.Root,ctx.Film);
        try
        {
            if (Repository.Git(ctx,"--no-optional-locks","status","--porcelain","-uno","--",part).Trim().Length > 0) return null;
            string id = Repository.Git(ctx,"log","-1","--format=%H","--",part).Trim();
            return id.Length == 0 ? null : id;
        }
        catch (Exception e) when (ReviewFiles.Missing(e)) { return null; }
    }

    static JsonObject Found(JsonObject report)
    {
        var cases = report.A("cases").Select(Data.Obj).Select(row =>
        {
            string[] fields = ["kind","first","second","on","worst","value","allow"];
            var obj = Object(fields.ToDictionary(k => k,k => row[k]));
            obj["text"] = Detail().Replace(row.S("text"),"");
            return obj;
        });
        return Object(new
        {
            figures = report.O("figures").ToDictionary(p => p.Key,p => p.Value.Obj()["frames"]),
            pairs = report.A("declared").Select(Data.Obj).Select(p => new object[] {p.S("first"),p.S("second"),p.A("allow")[1].Num()}),
            left_out = report["skipped"],floor = report["floor"],cases
        });
    }

    public static JsonArray Rounds(Context ctx) => ReviewFiles.Records(ReviewFiles.Check(ctx,Name));

    public static JsonObject? Record(Context ctx,JsonObject report)
    {
        static bool Reused(JsonObject s) => s["reused"] is { } reused && (reused.IsString() ? reused.Str().Length != 0 :
            reused is JsonValue flag && flag.TryGetValue<bool>(out bool yes) ? yes : true);
        var fresh = report.A("steps").Select(Data.Obj).Where(s => s.S("status") is "pass" or "fail" && !Reused(s) &&
            (s.S("log").Length > 0 || s.S("name") is "preflight" or "evidence")).ToArray();
        var broken = fresh.FirstOrDefault(s => s.S("status") == "fail");
        if (broken == null && (report["failed"] != null || fresh.All(s => s.S("name") is "direction-ready" or "preflight"))
            || ReviewFiles.Released(ctx)) return null;
        JsonObject? failed = null;
        if (broken != null)
        {
            var told = broken["excerpt"] is JsonArray excerpt ? excerpt.Strings() : [];
            if (told.Length == 0) told = (broken["findings"] as JsonArray ?? []).Select(Data.Obj)
                .Where(f => f.S("level") == "fail").Select(f => f.S("message")).ToArray();
            if (told.Length == 0) told = [broken.S("reason","None")];
            failed = Object(new {check = broken.S("name"),lines = told.Take(8)
                .Select(t => t.StartsWith("FAIL ",StringComparison.Ordinal) ? t[5..] : t).Select(t => t[..Math.Min(300,t.Length)])});
        }
        string cut = Files.Inside(ctx.Out,"direction.json"),film = Cut.At(ctx,"candidate").MoviePath;
        var swept = fresh.Any(s => s.S("name") == Gates) ? Sweep(ctx) : null;
        var warnings = fresh.SelectMany(s => (s["findings"] as JsonArray ?? []).Select(Data.Obj)
            .Where(f => f.S("level") == "warn").Select(f => new {check=s.S("name"),message=f.S("message")}));
        using var claim = Locks.Take(ctx,"attempts-"+ctx.Episode,wait:-1);
        var row = Object(new
        {
            round = Rounds(ctx).Select(r => r.Obj().I("round")).DefaultIfEmpty().Max()+1,ended = report["ended"],
            result = report["result"],groups = report["groups"],commit = Commit(ctx),
            cut = File.Exists(cut) ? Files.Sha(cut) : null,
            movie = report.A("groups").Strings().Contains("release") && File.Exists(film) ? Files.Sha(film) : null,
            ran = fresh.Select(s => s.S("name")).Where(s => s != "evidence"),reused = report.I("reused"),
            failed,warnings,clearance = swept == null ? null : Found(swept)
        });
        ReviewFiles.Append(ctx,Name,row);
        return row;
    }

    static string Ending(JsonObject item,JsonObject now)
    {
        string first = item.S("first"),second = item.S("second");
        if (item.S("kind") is "crossing" or "empty")
        {
            var pair = now.A("declared").Select(Data.Obj).FirstOrDefault(p =>
                (p.S("first"),p.S("second")) == (first,second) || (p.S("first"),p.S("second")) == (second,first));
            if (pair == null) return "That pair is not checked any more.";
            double allowed = pair.A("allow")[1].Num();
            if (item.S("kind") == "crossing" && allowed >= item.N("value") && item.N("value") > item.N("allow"))
                return $"Up to {1000*allowed:G6} mm is allowed there now.";
            return "The pair is still checked and clear now.";
        }
        var skipped = now.O("skipped");
        if (skipped.ContainsKey(first)) return $"{first} is left out of that check now, {skipped.S(first).TrimEnd('.')}.";
        return now.O("figures").ContainsKey(first) ? "Clear now." : $"{first} is not in the film any more.";
    }

    /// Identify how each past problem ended, preserving lost coverage and relaxed allowances.
    public static JsonArray Settled(JsonArray rows,JsonObject index,JsonObject now)
    {
        Dictionary<(string,string,string?),JsonObject> found = [];
        static (string,string,string?) Key(JsonObject c) => (c.S("kind"),c.S("first"),c.S("second"));
        static (string,string,string?) Warning(JsonObject w) => (w.S("check"),Numbers().Replace(w.S("message"),"#"),null);
        var openCases = now.A("cases").Select(c => Key(c.Obj())).ToHashSet();
        var openWarnings = (index["warnings"] as JsonArray ?? []).Select(w => Warning(w.Obj())).ToHashSet();
        var passed = index.A("passed").Strings().ToHashSet();
        const string missing = "That check is not part of the run any more.";
        foreach (var row in rows.Select(Data.Obj))
        {
            void Note((string,string,string?) key,string what,string how)
            {
                int first = found.TryGetValue(key,out var seen) ? seen.I("first") : row.I("round");
                found[key] = Object(new {first,last=row.I("round"),cut=row["cut"],movie=row["movie"],commit=row["commit"],what,how});
            }
            var cases = (row["clearance"] as JsonObject)?.A("cases") ?? [];
            foreach (var item in cases.Select(Data.Obj))
                if (!openCases.Contains(Key(item))) Note(Key(item),item.S("text"),Ending(item,now));
            if (row["failed"] is JsonObject failed && !(failed.S("check") == Gates && cases.Count > 0))
            {
                string check = failed.S("check"),line = failed.A("lines").Strings().FirstOrDefault() ?? "no message";
                Note((check,Numbers().Replace(line,"#"),null),$"{check}: {line}",passed.Contains(check) ? "That check passes now." : missing);
            }
            foreach (var warning in row.A("warnings").Select(Data.Obj))
            {
                string check = warning.S("check");
                if (!openWarnings.Contains(Warning(warning))) Note(Warning(warning),$"{check}: {warning.S("message")}",
                    passed.Contains(check) ? "Not reported any more." : missing);
            }
        }
        return Data.Array(found.Values.OrderBy(s => s.I("last")).ThenBy(s => s.I("first")));
    }

    public static string Count(int rows) => $"{rows} round{(rows == 1 ? "" : "s")} of checks";

    public static string Describe(JsonObject row)
    {
        string text = $"{row.I("round")} • {row.S("ended")} • ";
        if (row["failed"] is JsonObject failed)
        {
            var cases = (row["clearance"] as JsonObject)?.A("cases") ?? [];
            string what = cases.Count > 0 ? cases[0].Obj().S("text")+(cases.Count > 1 ? $" and {cases.Count-1} more" : "") :
                failed.A("lines").Strings().FirstOrDefault() ?? "no message";
            return text+$"failed at {failed.S("check")}: {what}";
        }
        int said = row.A("warnings").Count, reused = row.I("reused");
        return text+$"{row.A("ran").Count} checks ran and passed"+(reused == 0 ? "" : $", {reused} were reused")+
               (said == 0 ? "" : $", {said} warning{(said > 1 ? "s" : "")}");
    }
}
