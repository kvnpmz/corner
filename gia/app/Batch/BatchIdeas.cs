using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.BatchMath;

namespace Gia;

/// Join private captions to the local editor's analysis. Only the comic device goes to the producer.
internal sealed class BatchIdeas(BatchStore store,string? guides=null,string? folder=null)
{
    const string Cache="inspiration.json";

    // The analysis supplies the reversal. Use the caption to find how to set it up, without quoting it.
    static string Setup(string caption)
    {
        string text=caption.ToLowerInvariant();
        if (text.Contains('✅')) return "Let each worsening mistake tick another box on a checklist.";
        if (text.Contains("||")) return "Build a rhythm of small promises. Break it on the final beat.";
        if (text.Contains("instead of")) return "Ask why the expert avoids the very thing he recommends.";
        if (text.Contains("would you rather")) return "Make the choice seem obvious until the price reveals a habit.";
        if (text.Contains("what if")) return "Have one partner act on a suspicion before he checks it.";
        if (text.Contains("only to") || text.Contains(" but ")) return "Let the last detail undo the apparent victory.";
        if (text.Contains('?')) return "Give an innocent question an answer that reveals too much.";
        if (text.Contains(" after ")) return "Open on the consequence and delay showing what earned it.";
        if (text.Contains(" so ")) return "Let a perfectly calm explanation make the problem worse.";
        return "";
    }

    static string Mechanism(JsonObject concept,string caption)
    {
        string why=Space(concept.S("why_it_works"));
        // The index sometimes quotes the original speech in the middle of an explanation.
        why=Regex.Replace(why,"[\"“][^\"”]+[\"”]|(?<!\\w)'[^']+'","a familiar excuse");
        if (why=="" || why.Length>320 || why.Contains('@') || why.Contains("://") ||
            caption.Contains(why,StringComparison.OrdinalIgnoreCase) || why.Contains(caption,StringComparison.OrdinalIgnoreCase)) return "";
        return Space(why+" "+Setup(caption));
    }

    public JsonObject Index()
    {
        string guide=Files.Inside(guides ?? store.Context.PathTo("guides"),"IDEAS.md");
        string csv=store.Context.PathTo("library","instagram","overlays.csv");
        string collection=folder ?? Files.Inside(Path.GetDirectoryName(store.Root)!,"instagram_ideas");
        string json=Files.Inside(collection,"videos","_corner_index","concepts.json");
        static string Hash(string file) => BatchStore.Existing(file)==null ? "" : Files.Sha(file);
        var inputs=Data.Object(new {version=1,guide=Hash(guide),captions=Hash(csv),concepts=Hash(json)});
        var old=store.Load(Cache) ?? [];
        if (old.O("inputs").I("version")!=inputs.I("version")) old=[];
        if (JsonNode.DeepEquals(old["inputs"],inputs)) return old;

        JsonObject ideas=[];
        var ranked=new Dictionary<int,(string Text,bool Used)>();
        bool owned=false;
        if (inputs.S("guide")!="") foreach (string line in File.ReadLines(guide))
        {
            if (line.StartsWith("## ")) { owned=line.Trim()=="## My ideas"; continue; }
            var match=Regex.Match(line,owned ? @"^[-*]\s+(.+)" : @"^(\d+)\.\s+(.+)");
            if (!match.Success) continue;
            string text=match.Groups[^1].Value;
            bool used=Regex.IsMatch(text,@"\(Part \d+",RegexOptions.IgnoreCase);
            if (!owned) ranked[int.Parse(match.Groups[1].Value)]=(text,used);
            else if (!used) ideas[Files.Digest(text)]=Data.Object(new {owned=true,mechanism=text});
        }

        var rows=inputs.S("captions")=="" ? [] : SavedNumbers.Read(csv);
        var captions=rows.Where(r=>r.GetValueOrDefault("id") is {Length:>0})
            .GroupBy(r=>r["id"]).ToDictionary(g=>g.Key,g=>g.Last());
        var concepts=BatchStore.Read(json) as JsonArray ?? [];
        int paired=0;
        foreach (var concept in concepts.OfType<JsonObject>())
        {
            string id=concept.S("id");
            int rank=concept["shortlist_rank"]?.Int() ?? 0;
            if (!captions.TryGetValue(id,out var row)) continue;
            ranked.Remove(rank,out var note);
            paired++;
            string caption=Space(row.GetValueOrDefault("overlay_text",""));
            string example=concept.S("adaptation");
            int fit=concept.I("corner_fit");
            if (note.Used || row.GetValueOrDefault("status")!="ok" || row.GetValueOrDefault("unreadable_flag")!="no" ||
                caption=="" || fit<2 || Regex.IsMatch(example,@"(?i)^(do not adapt|already a film|duplicate gag)")) continue;

            // Some reposts have different words and IDs but the editor has linked the same joke.
            var twin=Regex.Match(concept.S("notes"),@"Same joke as ([\w-]+)",RegexOptions.IgnoreCase);
            string canonical=twin.Success && string.CompareOrdinal(twin.Groups[1].Value,id)<0 ? twin.Groups[1].Value : id;
            string key=Files.Digest("instagram:"+canonical);
            if (ideas.ContainsKey(key)) continue;
            string stamp=Files.Digest(concept.ToJsonString()+"\n"+row.GetValueOrDefault("source_sha256")+"\n"+caption+"\n"+note.Text);
            if (old.O("ideas").O(key).S("stamp")==stamp)
            {
                ideas[key]=old.O("ideas")[key]!.DeepClone();
                continue;
            }
            string mechanism=Mechanism(concept,caption);
            if (mechanism=="") continue;
            ideas[key]=Data.Object(new {stamp,fit,mechanism,kind=concept.S("joke_type"),example,
                caption=Files.Digest(Regex.Replace(caption.ToLowerInvariant(),@"[\W_]+"," ").Trim()),
                guide=note.Text==null ? "" : Files.Digest(note.Text)});
        }
        // Standalone notes still work in studios without the collection.
        foreach (var (text,used) in ranked.Values)
            if (!used) ideas[Files.Digest(text)]=Data.Object(new {mechanism=text,fit=4});
        var index=Data.Object(new {inputs,captions=captions.Count,paired,ideas});
        store.Save(Cache,index);
        return index;
    }

    public static HashSet<string> Used(IEnumerable<JsonObject> previous,Dictionary<int,JsonObject> saved) =>
        previous.SelectMany(b=>b.O("episodes").Select(e=>e.Value.Obj().S("idea")))
            .Concat(saved.Values.Select(r=>(r["intended"] as JsonObject)?.S("idea") ?? "")).Where(id=>id!="").ToHashSet();

    public JsonObject Sample(JsonObject[] previous,Dictionary<int,JsonObject> saved)
    {
        var index=Index().O("ideas");
        var used=Used(previous,saved);
        var offered=previous.SelectMany(b=>b.O("ideas").Keys()).CountBy(id=>id).ToDictionary();
        var stories=saved.SelectMany(k=>new[]{BatchPages.Told(saved,k.Key).S("premise"),
            (k.Value["intended"] as JsonObject)?.S("direction") ?? ""}).Where(s=>s!="").ToArray();
        var plans=new BatchPlans(store);
        var seen=used.Select(k=>index.O(k).S("caption",k)).ToHashSet();
        var devices=used.Select(k=>index.O(k).S("mechanism")).ToHashSet(StringComparer.OrdinalIgnoreCase);
        var kinds=new HashSet<string>();
        JsonObject sample=[];
        foreach (var (id,value) in index.OrderByDescending(k=>k.Value.Obj().B("owned"))
                     .ThenBy(k=>offered.GetValueOrDefault(k.Key)).ThenByDescending(k=>k.Value.Obj().I("fit")))
        {
            var idea=value.Obj();
            if (used.Contains(id) || used.Contains(idea.S("guide")) || !seen.Add(idea.S("caption",id))) continue;
            if (!idea.B("owned") && (!devices.Add(idea.S("mechanism")) || stories.Any(s=>plans.Close(idea.S("example"),s)>.6) ||
                !kinds.Add(idea.S("kind",id)))) continue;
            string field=idea.B("owned") ? "owner_idea" : "mechanism";
            sample[id]=new JsonObject {[field]=idea.S("mechanism")};
            if (sample.Count==4) break;
        }
        return sample;
    }
}
