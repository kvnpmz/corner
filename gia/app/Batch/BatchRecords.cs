using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.BatchMath;

namespace Gia;

public sealed record BatchRefresh(List<int> New,List<int> Changed,List<int> Undescribed,List<int> Missing);

/// Tie the plan, measurements and creative description to a particular cut.
public sealed class BatchRecords(BatchStore store)
{
    public static readonly string[] Texts=["premise","caption","opening_picture","at_stake","conflict","setting","escalation"];
    static readonly string[] Optional=["rhyme","notes","confidence","changed_in_production","premise_clear_at","turns","twists","recurring"];

    public string PathFor(int n) => store.PathAt("episodes",$"part{n}.json");
    public JsonObject? Load(int n) => store.Load(PathFor(n));
    public void Save(JsonObject record) => store.Save(PathFor(record.I("part")),record);

    public Dictionary<int,JsonObject> Everything()
    {
        string folder=store.PathAt("episodes");
        SortedDictionary<int,JsonObject> found=[];
        if (Directory.Exists(folder))
            foreach (var file in Directory.EnumerateFiles(folder,"part*.json"))
            {
                var match=Regex.Match(Path.GetFileName(file),@"^part([0-9]+)\.json$");
                if (match.Success && int.TryParse(match.Groups[1].Value,out int n))
                    found[n]=store.Load(file).Obj();
            }
        return new(found);
    }

    public string State(JsonObject? record)
    {
        if (record?["described"] is not JsonObject { Count:>0 } told) return "missing";
        if (told.S("film_sha256")!=record.O("film").S("sha256")) return "out of date";
        return told.I("vocabulary")!=store.Vocabulary ? "old word list" : "current";
    }

    public BatchRefresh Refresh(IEnumerable<int>? parts=null)
    {
        var report=new BatchRefresh([],[],[],[]);
        var known=BatchFilm.Parts(store.Context);
        foreach (int n in parts ?? known)
        {
            if (!known.Contains(n)) { report.Missing.Add(n); continue; }
            var source=new BatchFilm(store.Context,n);
            var old=Load(n) ?? new JsonObject();
            if (!source.Accepts(old)) { report.Missing.Add(n); continue; }
            string? sha=source.Fingerprint();
            if (sha==null) { report.Missing.Add(n); continue; }
            bool same=old.O("film").S("sha256")==sha;
            if (!(same && old.O("measured").I("version")==BatchFilm.Version &&
                  old.O("film").S("state")==source.State && old.S("title")==source.Title))
            {
                var film=Data.Object(new
                {
                    path=store.Shown(source.Movie!),sha256=sha,state=source.State,
                    finished=same ? old.O("film").S("finished") : BatchStore.Iso(source.Finished()!.Value)
                });
                var record=Data.Object(new
                {
                    part=n,title=source.Title,film,measured=source.Measure(),described=old["described"],intended=old["intended"],
                    draft=source.CompareDraft() ?? old["draft"],posts=old["posts"] ?? new JsonObject(),updated=BatchStore.Iso(store.Now)
                });
                Save(record);
                (old.O("film").Count>0 ? report.Changed : report.New).Add(n);
                old=record;
            }
            if (State(old)!="current") report.Undescribed.Add(n);
        }
        return report;
    }

    public string[] Problems(JsonObject data,double? seconds)
    {
        bool partial=data["confidence"]?.ToString()=="partial";
        List<string> found=[];
        var allowed=store.Words.Keys().Concat(Texts).Concat(Optional).ToHashSet();
        foreach (string field in data.Keys())
            if (!allowed.Contains(field)) found.Add($"Unknown field \"{field}\".");
        foreach (var (field,about) in store.Words)
        {
            var value=data[field];
            var values=about.Obj().O("values");
            if (value==null)
            {
                if (!partial && field!="music") found.Add($"\"{field}\" is missing. {about.Obj().S("ask")}");
            }
            else if (!value.IsString() || !values.ContainsKey(value.Str()))
                found.Add($"\"{field}\" is \"{Plain(value)}\". Use one of: {string.Join(", ",values.Keys())}.");
        }
        foreach (string field in Texts)
        {
            var text=data[field];
            if (!partial && (!text.IsString() || string.IsNullOrWhiteSpace(text.Str()))) found.Add($"\"{field}\" is missing.");
            else if (text.IsString() && text.Str().EnumerateRunes().Count() is >260 and var length)
                found.Add($"\"{field}\" is {length} characters long. Keep it under 260.");
        }
        void Moment(string name,JsonNode? value)
        {
            if (!value.IsNumber() || value.Num()<0 || value.Num()>(seconds is >0 ? seconds.Value : 180)+.5)
                found.Add($"\"{name}\" has {Show(value)}. Give a time in seconds inside the film.");
        }
        if (data.ContainsKey("premise_clear_at") || !partial) Moment("premise_clear_at",data["premise_clear_at"]);
        if (data["turns"] is JsonArray turns)
            foreach (var item in turns) Moment("turns",item);
        else if (data["turns"]!=null) found.Add("\"turns\" has to be a list.");
        if (data["twists"]==null && !partial) found.Add("\"twists\" is missing. Use an empty list if there is none.");
        if (data["twists"] is JsonArray twists)
        {
            foreach (var item in twists)
                if (item is not JsonObject twist || string.IsNullOrEmpty(twist["what"]?.ToString()))
                    found.Add("Each entry of \"twists\" needs \"at\" and \"what\".");
                else Moment("twists",twist["at"]);
        }
        else if (data["twists"]!=null) found.Add("\"twists\" has to be a list.");
        if (data.ContainsKey("recurring") && data["recurring"] is not JsonArray) found.Add("\"recurring\" has to be a list.");
        return found.ToArray();
    }

    public JsonObject Describe(int n,JsonObject data,string by)
    {
        var record=Load(n) ?? throw new Failure($"Part {n} has no record yet. Run gia batch learn first.");
        var wrong=Problems(data,record.O("measured")["seconds"]?.Num());
        if (wrong.Length>0) throw new Failure("This description cannot be used yet:\n- "+string.Join("\n- ",wrong));
        record["described"]=Data.Object(new {film_sha256=record.O("film").S("sha256"),vocabulary=store.Vocabulary,by,date=store.Today}).Merge(data);
        record["updated"]=BatchStore.Iso(store.Now);
        Save(record);
        return record;
    }

    public void Plan(int n,JsonObject intended)
    {
        var record=Load(n) ?? new JsonObject
        {
            ["part"]=n,["title"]="",["film"]=new JsonObject(),["measured"]=new JsonObject(),["described"]=null,["draft"]=null
        };
        record["intended"]=intended.DeepClone();
        record["updated"]=BatchStore.Iso(store.Now);
        Save(record);
    }

    public void Unplan(int n)
    {
        var record=Load(n);
        if (record==null) return;
        if (record.O("film").Count==0) File.Delete(PathFor(n));
        else { record["intended"]=null; Save(record); }
    }

    public JsonObject Traits(JsonObject? record)
    {
        JsonObject facts=[];
        if (record?["film"] is not JsonObject {Count:>0} film) return facts;
        foreach (var (field,value) in record.O("measured"))
            if (field!="version" && value is JsonValue) facts[field]=value.DeepClone();
        facts["part"]=record.I("part");
        if (record["described"] is not JsonObject told || told.S("film_sha256")!=film.S("sha256")) return facts;
        foreach (string field in store.Words.Keys().Append("premise_clear_at"))
            if (told[field]!=null) facts[field]=told[field]!.DeepClone();
        if (told.S("confidence")!="partial")
        {
            facts["twists"]=(told["twists"] as JsonArray)?.Count ?? 0;
            facts["turns"]=(told["turns"] as JsonArray)?.Count ?? 0;
            string rhyme=told.S("rhyme");
            facts["has_rhyme"]=rhyme.Length!=0;
            if (record.O("measured")["closing_line"] is JsonObject closing)
            {
                static string Canonical(string text) => string.Join(' ',Regex.Matches(text.ToLowerInvariant()
                    .Replace("’","").Replace("'",""),"[a-z0-9]+").Select(m=>m.Value));
                facts["rhyme_is_last"]=rhyme.Length!=0 && closing.S("speaker")=="Marv" &&
                    Regex.Split(closing.S("text"),@"[.?!]\s*").Select(Canonical)
                        .Any(piece=>Words(piece).Length>2 && Canonical(rhyme).Contains(piece));
            }
        }
        foreach (string thing in new[]{"gun","gunshot","pink coupe","Linda"})
            facts["has_"+thing.Replace(' ','_').ToLowerInvariant()]=(told["recurring"] as JsonArray)?.Any(i=>i?.ToString()==thing)==true;
        facts["has_gunshot"]=facts.B("gunshot") || facts.B("has_gunshot");
        facts.Remove("gunshot");
        return facts;
    }

    public JsonArray Remember(Dictionary<int,JsonObject> saved,Dictionary<int,JsonObject> table,
        IReadOnlyDictionary<(string Site,string Id),JsonObject> known)
    {
        JsonArray moved=[];
        foreach (var (n,record) in saved)
        {
            var old=record["posts"] as JsonObject ?? new JsonObject();
            JsonObject fresh=[];
            foreach (var (site,p) in table.GetValueOrDefault(n) ?? new JsonObject())
            {
                JsonObject entry=[];
                foreach (var key in new[]{"id","url","published","exact_time","state","other_edit"})
                    entry[key]=p![key]?.DeepClone();
                entry["since"]=old.O(site).S("id")==entry.S("id") ? old.O(site).S("since") : store.Today;
                fresh[site]=entry;
            }
            foreach (var (site,before) in old)
            {
                string id=before.Obj().S("id");
                if (fresh[site]==null && !known.ContainsKey((site,id))) fresh[site]=before?.DeepClone();
                else if (fresh.O(site).S("id")!=id)
                    moved.Add(Data.Object(new {part=n,platform=site,before=id,now=fresh.O(site)["id"]}));
            }
            if (JsonNode.DeepEquals(fresh,old)) continue;
            record["posts"]=fresh;
            Save(record);
        }
        return moved;
    }
}
