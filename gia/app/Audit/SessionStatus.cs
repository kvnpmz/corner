using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

public static partial class Status
{
    static partial void FindAgent(Context ctx,int n,ref JsonObject? result)
    {
        try
        {
            string series=Regex.Escape(ctx.Settings.Text("series.name","GIA"));
            string show=$@"(?:corner|gia|{series})";
            var primary=new Regex($@"(make|produce)\s+(the\s+)?{show},?\s*(—|-)?\s*part\s*{n}\b",RegexOptions.IgnoreCase | RegexOptions.CultureInvariant);
            var loose=new Regex($@"{show}.*part\s*{n}\b",RegexOptions.IgnoreCase | RegexOptions.CultureInvariant);
            var names=new Dictionary<string,string>();
            foreach (var row in CodexSessions.Index(ctx)) names[row.Id]=row.Prompt;
            (string Path,string Id,string Name)? user=null,match=null,title=null;
            var cutoff=DateTime.UtcNow.AddHours(-48);
            foreach (var file in CodexSessions.Rollouts(ctx).Select(p=>new FileInfo(p))
                         .Where(f=>f.LastWriteTimeUtc>=cutoff).OrderByDescending(f=>f.LastWriteTimeUtc)
                         .ThenByDescending(f=>f.FullName,StringComparer.Ordinal).Take(80))
            {
                string path=file.FullName,id=CodexSessions.Id(path);
                string name=names.GetValueOrDefault(id,""),first=CodexSessions.First(path);
                bool plan=first.TrimStart().StartsWith("plan ",StringComparison.OrdinalIgnoreCase);
                if (!plan && primary.IsMatch(first)) { user=(path,id,name); break; }
                if (!plan && loose.IsMatch(first)) match??=(path,id,name);
                if (loose.IsMatch(name) && !name.TrimStart().StartsWith("plan",StringComparison.OrdinalIgnoreCase)) title??=(path,id,name);
            }
            if ((user ?? match ?? title) is not { } found) return;
            var s=SessionSources.Reader("codex").Summarize(found.Path,[]);
            result=Data.Object(new { session=found.Id,thread_name=found.Name,
                age=s["last_activity"].IsNumber() ? Jobs.Age(s.N("last_activity")) : "unknown",
                turns=s.I("turns"),calls=s.I("calls"),input_M=s.N("input_M"),compactions=s.I("compactions"),
                waiting=s.S("last_event")=="task_complete",last_event=s.S("last_event"),assistant_lines=s.A("assistant_lines"),
                last_tool_call=s.S("last_tool_call") });
        }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException or Failure) { }
    }
}
