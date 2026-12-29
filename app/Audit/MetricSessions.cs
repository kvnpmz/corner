using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.SessionSources;

namespace Gia;

public static partial class Metrics
{
    static readonly string[] Roles=["plan","prod","helper"];

    /// Classify only the opening words, excluding audits and references to another film.
    public static string? Kickoff(string? text,int n,string series="GIA")
    {
        string head=Short(text ?? "",240);
        const RegexOptions opts=RegexOptions.IgnoreCase | RegexOptions.CultureInvariant;
        bool Starts(string pattern) => Regex.IsMatch(head,pattern,opts);
        string show=$@"\b(?:corner|gia|{Regex.Escape(series)})\b", part=$@"\bpart ?{n}\b";
        if (Starts(@"^audit\b")) return null;
        var action=Regex.Match(head,$@"^(?:let.?s )?(plan|make|produce|implement)\b.{{0,40}}{show}.{{0,12}}{part}",opts);
        if (action.Success) return action.Groups[1].Value.Equals("plan",StringComparison.OrdinalIgnoreCase) ? "plan" : "prod";
        if (Starts($@"^(?:continue|i approve) (?:the {show},? )?{part}.*(?:{show}|SHA-256)")) return "prod";
        if (!Starts(part) || !Starts($@"{show}|PROMPT\.md|PLAN_NEXT\.md|brief\.md")) return null;
        if (!Starts(@"^(?:read|follow|work)\b")) return "helper";
        return head.Contains("PLAN_NEXT.md",StringComparison.Ordinal) ? "plan" :
            head.Contains("PROMPT.md",StringComparison.Ordinal) || head.Contains("brief.md",StringComparison.Ordinal) ? "prod" : "helper";
    }

    /// Identify direct sessions as well as every backend restart recorded by the workspace.
    public static Dictionary<int,JsonObject> Productions(Context ctx,int[] parts)
    {
        var starts=new Dictionary<string,double>();
        var all=parts.Distinct().ToDictionary(n=>n,_=>Parts.SessionReaders.Keys.ToDictionary(k=>k,
            _=>Roles.ToDictionary(k=>k,_=>new List<string>())));
        if (all.Count==0) return [];
        string series=ctx.Settings.Text("series.name","GIA");
        foreach (var (backend,reader) in Parts.SessionReaders)
            foreach (var row in reader.Openings(ctx))
            {
                if (row.Start.HasValue) starts[row.Id]=row.Start.Value;
                foreach (var (n,groups) in all)
                {
                    string? kind=Kickoff(row.Prompt,n,series) ?? Kickoff(row.Name,n,series);
                    if (kind==null) continue;
                    groups[backend][kind].Add(row.Id);
                    foreach (var (source,id) in row.Threads ?? []) groups[source][kind].Add(id);
                }
            }
        var result=new Dictionary<int,JsonObject>();
        foreach (var (n,groups) in all)
        {
            var item=new JsonObject();
            foreach (var (backend,kinds) in groups)
            {
                var members=new JsonObject();
                foreach (var (kind,list) in kinds)
                {
                    var ids=list.Distinct(StringComparer.Ordinal);
                    if (backend!="goose") ids=ids.OrderBy(id=>starts.GetValueOrDefault(id)).ThenBy(id=>id,StringComparer.Ordinal);
                    members[kind]=Data.Array(ids.ToArray());
                }
                item[backend]=members;
            }
            result[n]=item;
        }
        return result;
    }

    public static JsonObject Registry(Context ctx)
    {
        string file=Source(ctx,"sessions");
        if (!File.Exists(file)) return new JsonObject { ["episodes"]=new JsonObject() };
        if (!Files.Regular(file)) throw Failure.Missing("Restore the session registry as a regular file");
        return new SessionRegistry(File.ReadAllText(file)).Parse();
    }

    internal static string[] Ids(JsonObject entry,string backend) => entry.O("sessions").O(backend)["prod"] switch
    {
        null=>[],
        var v when v.IsString()=>[v.Str()],
        var v=>v.Strings()
    };
}
