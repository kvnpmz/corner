using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

public static partial class Repairs
{

    public static string Fill(string template,Context ctx,int? n)
    {
        string name=n?.ToString() ?? "N";
        return template.Replace("{n}",name).Replace("{slot}","films/"+name).Replace("{root}",ctx.Root);
    }

    public static Repair[] Match(string text)
    {
        string normalized=Regex.Replace(text,@"(?:[\w./-]*/)?(?:episodes/part\d+|\bnext|films/\d+(?:/out)?)/","SLOT/");
        return Catalogue.Where(entry=>entry.Patterns.Any(p=>Regex.IsMatch(normalized,p,
            RegexOptions.IgnoreCase|RegexOptions.Multiline|RegexOptions.CultureInvariant,TimeSpan.FromSeconds(1)))).ToArray();
    }

    public static Repair[] Lookup(string query) => ByKey.TryGetValue(query.Trim(),out var entry) ? [entry] : Match(query);

    public static int? Episode(string text)
    {
        foreach (string pattern in new[]{@"\bep=(\d+)\b",@"(?:corner-release|gia release) (\d+)\b",
            @"\b(?:gia|corner) \w+ (\d+)\b",@"(?<![A-Za-z0-9])(?:part|films/)(\d+)(?!\d)",@"\bPart (\d+)\b"})
            if (Regex.Match(text,pattern) is { Success:true } found && int.TryParse(found.Groups[1].Value,out int n)) return n;
        return null;
    }

    public static string? Digest(string text) => Regex.Match(text.ToLowerInvariant(),@"(?<![0-9a-f])([0-9a-f]{64})(?![0-9a-f])")
        is {Success:true} found ? found.Groups[1].Value : null;
}

public static partial class Recovery
{
    public static string? Trouble(JsonObject now)
    {
        if (now.S("wiring").Length==0 || now["delivery"]!=null) return null;
        if (!now.B("known")) return "contract-unknown";
        return Repairs.Match(now.S("wiring")).FirstOrDefault(r=>r.Probe is "engine" or "wrapper")?.Key ?? "wiring-changed";
    }

    /// Recommend a safe command for this film or explain why a decision belongs to the owner.
    public static (string[] Fixes,string Note,string Stop) Advise(Context ctx,string key,JsonObject? now,string[]? fixes=null,bool live=false)
    {
        if (!Repairs.ByKey.TryGetValue(key,out var entry)) return (fixes ?? [],"","");
        string Fill(string text) => Repairs.Fill(text,ctx,now?.I("episode"));
        string[] commands=(fixes ?? entry.Fixes).Select(Fill).ToArray();
        string note=Fill(entry.Note), stop=Fill(entry.Stop);
        if (now==null) return (commands,note,stop);
        if (Running(now) && (!entry.Anytime || key=="job-running"))
        {
            var job=now.O("job");
            return ([job.S("command")],Jobs.Describe(job)+". This command joins it. Let it finish first.","");
        }
        bool resume=key is "release-started" or "delivery-incomplete";
        if (now.S("state")=="releasing" && (!entry.Anytime || resume))
        {
            var (command,why)=CarryOn(now);
            if (command.Length==0) return ([],"",why);
            if (key=="card-unfinished" && now["delivery"]==null)
                return ([command],note+" An approval leaves the card open for editing. The same command carries on afterwards.","");
            if (live && stop=="" && !resume)
                stop=$"tell the owner that {Fill(entry.Title)}. Leave the film, its folder and its records exactly as they are.";
            return stop.Length>0 ? ([],"",stop+Reopen(now)) : ([command],why,"");
        }
        if (entry.Anytime) return (commands,note,stop);
        if (now.S("state")=="released") return ([now.S("next")],"The film is released. Nothing is waiting for a repair.","");
        if (now.S("state")!="production") return ([now.S("next")],"","");
        if (!now.B("known"))
        {
            var other=Repairs.ByKey["contract-unknown"];
            return ([],Fill(other.Cause)+".",Fill(other.Stop));
        }
        return (commands,note,stop);
    }
}
