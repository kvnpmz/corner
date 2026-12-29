using System.Globalization;
using System.Text;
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

    /// Shorten one table cell at the same word or hyphen as the original evidence log.
    public static string Cut(string text,int width)
    {
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(width);
        int mark=text.IndexOf("<turn-context>",StringComparison.Ordinal);
        text=Regex.Replace((mark<0 ? text : text[..mark]).Replace('|','/'),@"[\s\x1c-\x1f]+"," ").Trim();
        if (text.Length<=width) return text;
        var chars=text.EnumerateRunes().ToArray();
        if (chars.Length<=width) return text;
        int last=0,start=0;
        bool Word(int i) => i>=0 && i<chars.Length && (Rune.IsLetterOrDigit(chars[i]) || Rune.IsNumber(chars[i]) || chars[i].Value=='_');
        bool Letter(int i) => Word(i) && !Rune.IsDigit(chars[i]);
        bool Dash(int i) => i>=0 && i<chars.Length && chars[i].Value=='-';
        bool Hyphen(int i) => Letter(i-1) && (Letter(i-2) || Dash(i-2) && Letter(i-3)) &&
            Letter(i+1) && Letter(i+(Dash(i+2) ? 3 : 2));
        int End(int i)
        {
            for (int j=i;j<chars.Length;j++)
            {
                if (chars[j].Value==' ') return j;
                if (!Dash(j)) continue;
                if (j>i && Hyphen(j)) return j+1;
                if (j==0 || !Dash(j+1) || !(Word(j-1) || chars[j-1].Value is '!' or '"' or '\'' or '&' or '.' or ',' or '?')) continue;
                int k=j+2;
                while (Dash(k)) k++;
                if (Word(k)) return j==i ? k : j;
            }
            return chars.Length;
        }
        while (start<width)
        {
            if (chars[start].Value==' ') { start++; continue; }
            int end=End(start);
            if (end-start>width)
            {
                int dash=-1;
                bool preceded=false;
                for (int k=start;k<width;k++)
                    if (!Dash(k)) preceded=true;
                    else if (preceded) dash=k;
                if (dash>=0) end=dash+1;
            }
            if (end>width-2) break;
            last=end;
            start=end;
        }
        if (last==0) return "…";
        int size=0;
        for (int j=0;j<last;j++) size+=chars[j].Utf16SequenceLength;
        return text[..size]+" …";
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
