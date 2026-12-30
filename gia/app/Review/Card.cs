using System.Globalization;
using System.Text;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

/// Keep a film's written facts separate from the facts supplied by its approval.
public static partial class Card
{
    public const int Limit = 15;
    public static readonly string[] Written = ["Story","Cast","Wardrobe","Ending",Worth.Label];
    public static readonly string[] Generated = ["Master","SHA-256","Source commit","Script","Frames","Duration"];
    static readonly Dictionary<string,string> Known = Written.Concat(Generated).ToDictionary(k => k,StringComparer.OrdinalIgnoreCase);

    [GeneratedRegex(@"^# Part ([1-9][0-9]*)(?:\s*•\s*(.*))?$")]
    private static partial Regex Header();

    [GeneratedRegex(@"^([^•:]+?)\s*[•:]\s*(.*)$")]
    private static partial Regex Line();

    [GeneratedRegex(@"\{\{|\}\}|\b(?:TODO|TBD|SOURCE_COMMIT)\b")]
    private static partial Regex Unfinished();

    public static string Heading(Context ctx,int n,string title) => $"# Part {n} • {ctx.Settings.Text("series.name")} • {title}";

    public static string Starter(Context ctx,int n,string? title = null) =>
        Heading(ctx,n,string.IsNullOrEmpty(title) ? "TODO" : title)+"\n"+
        string.Concat(Written.Select(k => $"{k} • TODO\n"));

    public static (string Title,Dictionary<string,string> Facts,string[] Wrong) Read(Context ctx,string text,int n)
    {
        var lines = text.ReplaceLineEndings("\n").Split('\n').Select((s,i) => (Number:i+1,Text:s.Trim())).Where(p => p.Text.Length > 0).ToArray();
        var seen = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        Dictionary<string,string> facts = [];
        List<string> wrong = [];
        string title = "";
        var head = Header().Match(lines.Length == 0 ? "" : lines[0].Text);
        if (!head.Success || head.Groups[1].Value != n.ToString(CultureInfo.InvariantCulture))
            wrong.Add($"the first line must be \"{Heading(ctx,n,"title")}\"");
        else
        {
            string series = ctx.Settings.Text("series.name");
            title = string.Join(" • ",head.Groups[2].Value.Split('•',StringSplitOptions.TrimEntries|StringSplitOptions.RemoveEmptyEntries)
                .Where(s => s != series && s != "The Corner"));
            if (title.Length == 0 || Unfinished().IsMatch(title)) wrong.Add("the title is missing");
        }
        foreach (var (number,value) in lines.Skip(1))
        {
            var line = Line().Match(value);
            if (!line.Success)
            {
                wrong.Add($"line {number} is not \"Label • fact\"");
                continue;
            }
            string raw = line.Groups[1].Value, fact = line.Groups[2].Value;
            string label = Known.GetValueOrDefault(raw,raw);
            if (!seen.Add(label)) wrong.Add($"{label} appears twice");
            else if (!Generated.Contains(label))
            {
                facts[label] = fact;
                if (fact.Length == 0 || Unfinished().IsMatch(fact)) wrong.Add($"{label} is unfinished");
                else if (label == Worth.Label) wrong.AddRange(Worth.Unclear(fact));
            }
        }
        string[] missing = Written.Except(facts.Keys).ToArray();
        if (missing.Length > 0) wrong.Add("nothing says "+string.Join(", ",missing));
        int room = Limit-1-Generated.Length;
        if (facts.Count > room) wrong.Add($"{facts.Count} facts, keep the {room} that matter so the released card stays within {Limit} lines");
        return (title,facts,wrong.ToArray());
    }

    public static string[] Problems(Context ctx,int n)
    {
        try
        {
            var text = File.ReadAllText(Files.Inside(ctx.Film,"card.md"),new UTF8Encoding(false,true));
            var (_,facts,errors) = Read(ctx,text,n);
            var wrong = errors.ToList();
            bool Trouble() => wrong.Any(s => s.Contains(Worth.Label,StringComparison.Ordinal));
            if (!Trouble()) wrong.AddRange(Worth.Missing(ctx,n,facts[Worth.Label]));
            if (Trouble()) wrong.Add(Worth.Advice(ctx,n));
            return wrong.ToArray();
        }
        catch (Exception e) when (e is IOException or UnauthorizedAccessException or DecoderFallbackException or Failure)
        {
            return [$"it cannot be read, {e.Message}"];
        }
    }

    public static Dictionary<string,string> MovieFacts(Context ctx,int n,string sha,string commit)
    {
        int frames = Files.Load(Files.Inside(ctx.Out,"checks","checks.json")).Obj()["frames"].Int();
        double seconds = frames/30d;
        string duration = FormattableString.Invariant($"{(int)(seconds/60)}:{seconds%60:00.000}");
        string[] values = [$"masters/part{n}.mp4",sha,commit,$"films/{n}/script.md",$"{frames} at 30 fps",duration];
        return Generated.Zip(values).ToDictionary();
    }

    public static string Final(Context ctx,string text,int n,IReadOnlyDictionary<string,string> own)
    {
        var (title,facts,wrong) = Read(ctx,text,n);
        if (wrong.Length != 0) throw Failure.Refuse($"films/{n}/card.md is not finished: "+string.Join(". ",wrong));
        return Heading(ctx,n,title)+"\n"+string.Concat(own.Concat(facts).Select(p => $"{p.Key} • {p.Value}\n"));
    }
}
