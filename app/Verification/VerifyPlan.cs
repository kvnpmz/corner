using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.Data;

namespace Gia;

public static partial class Verification
{
    public static readonly string[] Groups=["standard","episode","release"];
    public static readonly string[] Before=["standard","episode"];
    public static readonly string[] Standard=["direction-ready","review-direction-verify","review-production-gates",
        "review-production-models","video-normal","video-deep"];
    static readonly string[] Hooks=["check","check_stems","crossings","floor","review","landmarks","check_eyes","check_mouth"];
    static readonly string[] TestNames=["test_preflight","smoke","gates","exhaustive"];

    public static string[] ParseGroups(string? text)
    {
        if (string.IsNullOrWhiteSpace(text) || text.Trim()=="all") return [..Groups];
        string[] tokens=text.Replace('+',',').Split(',',StringSplitOptions.TrimEntries|StringSplitOptions.RemoveEmptyEntries);
        var unknown=tokens.Except(Groups).ToArray();
        if (tokens.Length==0 || unknown.Length>0)
            throw Failure.Usage("--only takes standard, episode and/or release, comma separated"+
                (unknown.Length>0 ? ". Unknown group "+string.Join(", ",unknown) : ""));
        return Groups.Where(tokens.Contains).ToArray();
    }

    /// Inspect the authored declarations without calling the film or its tests.
    internal static (string Source,string Code,string[] Names) Declarations(Context ctx)
    {
        string path=Files.Inside(ctx.Film,"checks.lua");
        if (!File.Exists(path)) return ("","",[]);
        var (clean,_,_)=LuaSyntax.Parse(path);
        var matches=Regex.Matches(clean,@"(?:\bfunction\s+[a-zA-Z_]\w*\s*\.\s*(\w+)\s*\(|\b(\w+)\s*=\s*function\s*\()");
        return (File.ReadAllText(path).ReplaceLineEndings("\n"),clean,matches.Select(match=>match.Groups[1].Success ?
            match.Groups[1].Value : match.Groups[2].Value).Distinct().Order(StringComparer.Ordinal).ToArray());
    }

    internal static string? Table(string text,string code,string name)
    {
        var field=Regex.Match(code,@"\b"+Regex.Escape(name)+@"\s*=\s*(?:array\s*)?\{");
        if (!field.Success) return null;
        int start=field.Index+field.Length,depth=1;
        for (int i=start;i<code.Length;i++)
        {
            if (code[i]=='{') depth++;
            if (code[i]=='}' && --depth==0) return text[start..i];
        }
        throw Failure.Refuse($"checks.lua has an unfinished {name} table");
    }

    public static JsonObject Own(Context ctx)
    {
        var (_,clean,names)=Declarations(ctx);
        var tests=names.Where(s=>s.StartsWith("test_") || TestNames.Contains(s)).ToArray();
        var rules=new[]{"properties","constraints","frames","check_frame","check_stems","inputs"}
            .Where(k=>Regex.IsMatch(clean,@"\b"+k+@"\s*[=(]")).Select(_=>"checks.lua").Distinct().ToArray();
        return Object(new {tests,rules,hooks=Hooks.Where(names.Contains)});
    }

    internal static IEnumerable<(string Name,bool Missing,bool Required)> Extra(Context ctx)
    {
        var (source,code,names)=Declarations(ctx);
        var declared=new SortedDictionary<string,bool>(StringComparer.Ordinal);
        foreach (string name in names.Where(s=>s.StartsWith("review_"))) declared.Add(name[7..],true);
        if (Table(source,code,"reviews") is string list)
        {
            foreach (var token in list.Split(',',StringSplitOptions.RemoveEmptyEntries|StringSplitOptions.TrimEntries))
            {
                var match=Regex.Match(token,"^(?:[\"']([a-zA-Z_]\\w*)[\"']|([a-zA-Z_]\\w*)\\s*=\\s*(true|false))$");
                if (!match.Success) throw Failure.Refuse("Use reviews = {name=true} in checks.lua and supply review_name");
                string key=match.Groups[1].Success ? match.Groups[1].Value : match.Groups[2].Value;
                declared[key]=match.Groups[3].Value!="false";
            }
        }
        foreach (var (name,required) in declared)
        {
            if (Contracts.Reviews.Contains(name.Replace('_','-'))) throw Failure.Refuse("Keep the six required reviews unchanged");
            yield return (name,!names.Contains("review_"+name),required);
        }
    }

    public static JsonObject Plan(Context ctx,string[] groups,bool candidateBuild=false)
    {
        int n=ctx.Episode!.Value;
        Contracts.Validate(ctx,n);
        if (groups.Length==0 || groups.Except(Groups).Any()) throw Failure.Usage("Unknown verification group");
        string number=n.ToString(),candidate=$"films/{n}/out/candidate.mp4";
        bool have=Files.Regular(ctx.PathTo(candidate)),standard=groups.Contains("standard"),
            episode=groups.Contains("episode"),release=groups.Contains("release");
        var steps=new List<JsonObject>();
        var notes=new List<string>();
        string? needed=have ? null : "needs "+candidate;
        void Add(string group,string name,string[] argv,string? prefix=null,string? skip=null,JsonObject? blocked=null,bool movie=false)
        {
            var step=Object(new {group,name,kind=name=="preflight" ? "preflight" : "command",argv,prefix,skip,blocked});
            if (movie) step["movie_review"]=true;
            steps.Add(step);
        }
        void ReviewCheck(string group,string name)
        {
            bool movie=name is "delivery-encode" or "direction-candidate" or "production-screen";
            if (movie && !release) return;
            string[] args=name switch
            {
                "direction-verify"=>["verify-direction"],
                "production-gates"=>["gates"],
                "production-models"=>["models"],
                "delivery-encode"=>["delivery",candidate],
                "direction-candidate"=>["rendered",candidate],
                "production-screen"=>["screen",candidate],
                _=>throw Failure.Refuse("Unknown required review "+name)
            };
            Add(group,"review-"+name,["gia","build",number,..args],skip:movie ? needed : null,movie:movie);
        }
        Add(groups[0],"direction-ready",["gia","build",number,"ready"]);
        string[] tests=Own(ctx).A("tests").Strings();
        if (standard)
        {
            Add("standard","video-normal",["gia","check",number,"--force"],$"PASS films/{n} ");
            Add("standard","video-deep",["gia","check",number,"--deep","--force"],$"PASS films/{n} ");
            foreach (string test in TestNames.Where(tests.Contains))
                Add("standard",test,["gia","build",number,"test",test]);
        }
        if (episode)
        {
            foreach (string test in tests.Except(TestNames))
                Add("episode",test,["gia","build",number,"test",test]);
            foreach (string name in Contracts.Reviews) ReviewCheck("episode",name);
            foreach (var (name,missing,required) in Extra(ctx))
            {
                if (!release && !(missing && required)) continue;
                var blocked=missing && required ? Object(new {key="review-missing",level="fail",message=$"Restore checks.review_{name} in checks.lua"}) : null;
                Add("episode","review-"+name,["gia","build",number,"test","review_"+name,candidate],
                    skip:blocked!=null ? null : missing ? "absent" : needed,blocked:blocked,movie:true);
            }
        }
        else if (standard)
            foreach (string name in new[]{"direction-verify","production-gates","production-models"}) ReviewCheck("standard",name);
        if (release)
        {
            if (have && !episode) Add("release","direction-candidate",["gia","build",number,"rendered",candidate],movie:true);
            Add("release","preflight",[]);
            Add("release","engine-check",["gia","build",number,"engine-check",candidate],skip:needed,movie:true);
            if (episode)
            {
                var engine=steps[^1];
                steps.RemoveAt(steps.Count-1);
                steps.Insert(steps.FindIndex(s=>s.S("name")=="review-delivery-encode"),engine);
                if (candidateBuild) steps.Insert(steps.Count-1,Object(new
                {
                    group="release",name="candidate-sidecar",kind="command",argv=new[]{"gia","build",number,"sidecar"},
                    prefix=(string?)null,skip=(string?)null,blocked=(JsonObject?)null
                }));
            }
        }
        string[] early=["direction-ready","review-direction-verify","review-direction-candidate"];
        if (steps.Select(s=>s.S("name")).ToHashSet().SetEquals(Standard))
            early=[..early,"review-production-gates","review-production-models"];
        int Priority(JsonObject step)
        {
            if (step["blocked"]!=null) return -1;
            int rank=System.Array.IndexOf(early,step.S("name"));
            return rank<0 ? early.Length : rank;
        }
        var ordered=steps.OrderBy(Priority).ToArray();
        for (int i=0;i<ordered.Length;i++) ordered[i]["index"]=i+1;
        foreach (string file in Directory.EnumerateFiles(ctx.Film,"*.lua"))
            if (Regex.IsMatch(Path.GetFileNameWithoutExtension(file),@"^tests?(?:_.*)?$|_tests?$"))
                notes.Add($"{Path.GetFileName(file)} looks like a test. Export its test_ functions from checks.lua so they run.");
        return Object(new {steps=ordered,notes,candidate,have_candidate=have,groups});
    }
}
