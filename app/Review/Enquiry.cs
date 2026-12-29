using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

/// One exact prompt, response format and ordering of heard samples.
public sealed record HearingQuestion(string Prompt,Recording[] Clips,string Order,string Effort,JsonObject Schema)
{
    public const string Model = "gpt-6.3-astra";
    public const string Instructions = "You evaluate audio recordings. Answer only from what you hear in the attached audio. "+
        "If no audio reached you or you cannot hear it, say so plainly instead of guessing.";
    public const string Developer = "There are no tools in this conversation. Reply directly with your answer.";

    public string Key { get; } = Files.Digest(Data.Array(new object[]
        { Model,Effort,Instructions,Developer,Prompt,Schema,Clips.Select(c => c.Sha256) }).ToJsonString());

    public bool Complete(JsonObject answer)
    {
        if (answer["arrived"] is not JsonValue v || !v.TryGetValue<bool>(out bool arrived) ||
            !arrived || !answer["heard"].IsString()) return false;
        return Schema.O("properties")["choice"] is not JsonObject field ||
            answer["choice"].IsString() && field.A("enum").Strings().Contains(answer.S("choice"));
    }
}

/// Ask in both choice orders or rotate the recordings so position alone can never produce a verdict.
public sealed partial class Enquiry
{
    public const string Same = "no audible difference",Unsure = "cannot tell",Takes = "ABCDEF";
    static readonly string[] Ordinals = "first second third fourth fifth sixth".Split();
    static readonly string[] Metadata = ["reused","at","seconds","waits","input_tokens","output_tokens"];

    public string Ask { get; }
    public Recording[] Clips { get; }
    public string Effort { get; }
    public bool Identical { get; }
    public List<HearingQuestion> Questions { get; } = [];

    [GeneratedRegex(@"\b(?:the (first|second|third|fourth|fifth|sixth) (?:recording|take|clip|version|file|audio)|(?:recording|take|clip|version|audio) #?([1-6]))\b",RegexOptions.IgnoreCase)]
    private static partial Regex Numbered();

    [GeneratedRegex(@"(""[^""]*""|“[^”]*”)")]
    private static partial Regex Quoted();

    [GeneratedRegex(@"Audio #(\d+)")]
    private static partial Regex Label();

    [GeneratedRegex(@"\b([ABCDEF]) \((?:take )?\1\)")]
    private static partial Regex Repeated();

    public Enquiry(string ask,Recording[] clips,string[]? choices=null,string effort="medium")
    {
        Ask = string.Join(' ',ask.Split((char[]?)null,StringSplitOptions.RemoveEmptyEntries));
        Clips = clips;
        Effort = effort;
        if (Ask.Length == 0) throw Failure.Usage("--ask needs a question");
        if (effort is not ("low" or "medium" or "high")) throw Failure.Usage("--effort must be low, medium or high");
        if (clips.Length < 1 || clips.Length > Takes.Length || clips.Sum(c => c.Seconds) > Recording.Longest)
            throw Failure.Usage($"compare up to {Takes.Length} recordings and {Recording.Longest} s in total");
        if (choices != null && (clips.Length > 1 || choices.Distinct().Count() < 2))
            throw Failure.Usage("--choices takes two or more answers about one recording");
        int distinct = clips.Select(c => c.Sha256).Distinct().Count();
        Identical = clips.Length > 1 && distinct == 1;
        if (distinct > 1 && distinct < clips.Length)
            throw Failure.Usage("some of these recordings are the same audio, list each take once");
        if (Identical) return;
        const string point = "What you hear at the point the question is about, ";
        if (clips.Length == 1)
        {
            if (choices == null) Add(Ask,"A","Your answer, as short as the question allows.");
            else foreach (var options in new[] {choices,choices.Reverse().ToArray()})
                Add(Ask+" Choose from "+string.Join(" or ",options.Select(c => $"\"{c}\""))+".","A",
                    point+"in one short sentence.",[..options,Unsure]);
            return;
        }
        string ring = new(Takes.Take(clips.Length).OrderBy(c => clips[c-'A'].Sha256,StringComparer.Ordinal).ToArray());
        string[] labels = Enumerable.Range(1,clips.Length).Select(n => $"Audio #{n}").ToArray();
        bool which = Regex.IsMatch(Ask,@"\bwhich\b",RegexOptions.IgnoreCase);
        var (lettered,named) = Lettered();
        for (int i=0; i<ring.Length; i++)
        {
            string order = ring[i..]+ring[..i];
            string names = named ? string.Concat(labels.Zip(order,(label,c) => $"{label} is take {c}. ")) : "";
            string prompt = string.Join(labels.Length == 2 ? " and " : ", ",labels)+" are separate recordings. "+names+lettered;
            Add(prompt,order,which ? point+"recording by recording, in one short sentence." :
                "Your answer, as short as the question allows, naming recordings by number.", which ? [..labels,Same] : null);
        }
    }

    (string,bool) Lettered()
    {
        string[] parts = Quoted().Split(Ask);
        bool named = false;
        for (int i=0; i<parts.Length; i+=2)
        {
            parts[i] = Numbered().Replace(parts[i],m =>
            {
                int number = m.Groups[1].Success ? Array.IndexOf(Ordinals,m.Groups[1].Value.ToLowerInvariant()) :
                    int.Parse(m.Groups[2].Value)-1;
                return number < Clips.Length ? $"take {Takes[number]}" : m.Value;
            });
            named |= Regex.IsMatch(parts[i],$@"\b[{Takes[..Clips.Length]}]\b");
        }
        return (string.Concat(parts),named);
    }

    void Add(string prompt,string order,string heard,string[]? choices=null)
    {
        var fields = Data.Object(new
        {
            arrived = new {type="boolean",description="Whether the attached audio reached you."},
            heard = new {type="string",description=heard}
        });
        if (choices != null) fields["choice"] = Data.Object(new {type="string",@enum=choices});
        var schema = Data.Object(new {type="object",additionalProperties=false,required=fields.Keys(),properties=fields});
        Questions.Add(new(prompt,order.Select(c => Clips[c-'A']).ToArray(),order,Effort,schema));
    }

    static string Local(string text,string order) => Repeated().Replace(Label().Replace(text,m =>
        int.TryParse(m.Groups[1].Value,out int i) && i > 0 && i <= order.Length ? order[i-1].ToString() : m.Value),"$1");

    public JsonObject Report(IReadOnlyDictionary<string,JsonObject> records)
    {
        var rows = Questions.Select(q =>
        {
            var record = records[q.Key];
            var answer = record.O("answer");
            string choice = Local(answer.S("choice"),q.Order);
            var row = Data.Object(new {order=q.Order,heard=Local(answer.S("heard"),q.Order),choice=choice.Length > 0 ? choice : null});
            foreach (string key in Metadata) row[key] = record[key]?.DeepClone();
            return row;
        }).ToArray();
        var tally = rows.Select(row => row.S("choice")).Where(c => c.Length > 0).GroupBy(c => c)
            .OrderByDescending(g => g.Count()).ToDictionary(g => g.Key,g => g.Count());
        string? verdict = Identical ? "identical samples" : tally.Count == 1 ? tally.Keys.First() : null;
        return Data.Object(new
        {
            question=Ask,model=HearingQuestion.Model,effort=Effort,verdict,tally,answers=rows,
            takes=Clips.Select((c,i) => new {id=Takes[i].ToString(),source=c.Source,seconds=Math.Round(c.Seconds,3),sha256=c.Sha256})
        });
    }
}
