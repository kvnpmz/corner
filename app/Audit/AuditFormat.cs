using System.Globalization;
using System.Text.RegularExpressions;

namespace Gia;

public static partial class AuditReport
{
    public static string Listed<T>(IEnumerable<T> items) =>
        string.Join(", ",items) is { Length: >0 } text ? text : "—";
    static string Count(int n,string word) => $"{n} {word}" + (n == 1 ? "" : "s");
    static string At(double t,string format="HH:mm") => DateTimeOffset.FromUnixTimeSeconds((long)Math.Floor(t))
        .ToLocalTime().ToString(format,CultureInfo.InvariantCulture);
    static string Mins(double seconds,int places=1) => seconds == 0 ? "0" : (seconds / 60).ToString("F"+places,CultureInfo.InvariantCulture);
    static string Big(double n) => n >= 1e6 ? $"{n / 1e6:F2}M" : $"{n:N0}";
    static string Part(double n,double whole) => n != 0 && whole > 0 ? $"{Big(n)} · {100*n/whole:F0}%" : "0";

    static string Cut(string text,int width)
    {
        int i = text.IndexOf("<turn-context>",StringComparison.Ordinal);
        text = Regex.Replace((i < 0 ? text : text[..i]).Replace('|','/'),@"\s+"," ").Trim();
        if (text.Length <= width) return text;
        int end = text.LastIndexOf(' ',Math.Max(0,width-2));
        return end < 1 ? "…" : text[..end]+" …";
    }

    /// Lay out a report table with numerical columns aligned on the right.
    public static string Table(string[] head,IEnumerable<string[]> rows)
    {
        var body = rows.ToArray();
        string Line(string[] cells) => "| "+string.Join(" | ",cells)+" |";
        string[] rule = [..head.Select((_,i) =>
            i > 0 && body.Count(r => Regex.IsMatch(r[i],@"^(?:[*$~+-]*[\d—]|$)"))*2 > body.Length ? "---:" : "---")];
        return string.Join('\n',new[] { Line(head),Line(rule) }.Concat(body.Select(Line)));
    }
}
