using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

/// Keep proposed lessons and creative sources local, separate from the directions sent to a writer.
public sealed class BatchLedger(BatchStore store)
{
    readonly BatchPlans plans=new(store);
    const string AuditName="production.json";
    static string Fingerprint(string file) => Files.Regular(file) ? Files.Sha(file) : "unknown";
    static string Mechanism(string line)
    {
        if (Regex.IsMatch(line,"(?i)fan|enemy|friend|opponent|pretend|cover")) return "A role reversal turns an opponent into an ally.";
        if (Regex.IsMatch(line,"(?i)timer|time|late|early|clock|minute")) return "Let an everyday delay collide with an urgent deadline.";
        if (Regex.IsMatch(line,"(?i)remember|recogn|knows|evidence|secret|lie")) return "An ordinary object betrays a confident bluff.";
        return "";
    }

    public JsonObject Sources(string guides,string folder)
    {
        var cursor=store.Load("inspiration.json") ?? new JsonObject();
        var index=(cursor["ideas"]??=new JsonObject()).Obj();
        string file=Path.Combine(guides,"IDEAS.md");
        string sha=Fingerprint(file);
        if (cursor.S("guide")!=sha)
        {
            index.Clear();
            cursor["guide"]=sha;
            bool owned=false;
            if (sha!="unknown") foreach (string line in File.ReadLines(file))
            {
                if (line.StartsWith("## ")) { owned=line=="## My ideas"; continue; }
                if (!(owned ? line.StartsWith("* ") : Regex.IsMatch(line,@"^\d+\. ")) || Regex.IsMatch(line,@"\(Part \d+")) continue;
                string text=Regex.Replace(line,@"^(?:\*|\d+\.)\s+","");
                string mechanism=Mechanism(text);
                if (mechanism!="") index[Files.Digest(text)]=Data.Object(new {owned,mechanism});
            }
        }
        string videos=Path.Combine(folder,"videos");
        if (Directory.Exists(videos) && new DirectoryInfo(videos).LinkTarget==null)
        {
            var media=(cursor["media"]??=new JsonObject()).Obj();
            int skip=cursor.I("offset"),count=0;
            foreach (string path in Directory.EnumerateFiles(videos,"*.mp4").Skip(skip).Take(4))
            {
                count++;
                if (!Files.Regular(path)) continue;
                var stat=new FileInfo(path);
                string id=Files.Digest(Path.GetFileName(path)),stamp=$"{stat.Length}-{stat.LastWriteTimeUtc.Ticks}";
                if (media.O(id).S("stamp")==stamp) continue;
                var probe=ProcessTool.Run("ffprobe",["-v","error","-protocol_whitelist","file,pipe","-show_entries","format=duration",
                    "-of","default=nk=1:nw=1",path],store.Root,5);
                if (probe.Code!=0 || !double.TryParse(probe.Stdout.Trim(),out double duration) || duration<=0) continue;
                string mechanism=duration<8 ? "Try a short setup and immediate reversal." : "Allow a longer buildup before a sudden change.";
                media[id]=Data.Object(new {stamp,mechanism});
            }
            cursor["offset"]=count==4 ? skip+count : 0;
        }
        store.Save(store.PathAt("inspiration.json"),cursor);
        var used=plans.Everything().SelectMany(b=>b.O("episodes").Select(e=>e.Value.Obj().S("idea"))).ToHashSet();
        var sample=new JsonObject();
        foreach (var row in index.Concat(cursor.O("media")).OrderByDescending(x=>x.Value.Obj().B("owned"))
                     .Where(x=>!used.Contains(x.Key)).DistinctBy(x=>x.Value.Obj().S("mechanism")).Take(4))
            sample[row.Key]=row.Value.Obj().S("mechanism");
        return sample;
    }

    public JsonArray Lessons(JsonObject found,JsonObject numbers)
    {
        if (!numbers.B("fresh") || numbers.O("platforms").Any(k=>k.Value.Obj().N("hours")>store.Knobs.O("data").N("fresh_hours"))) return [];
        return Data.Array(BatchPages.Guidance(found).Where(k=>k.Entry.S("strength") is "strong" or "fair")
            .Where(k=>k.Entry.A("platforms").Select(Data.Obj).Where(p=>p.S("grade") is "clear" or "likely")
                .All(p=>(p.N("yes_median")>p.N("no_median"))==(k.Entry.S("side")=="yes")))
            .Take(3).Select(k=>new {key=k.Key,change=k.Entry.S("if_"+k.Entry.S("side")),measure=k.Entry.S("measure"),
                confidence=k.Entry.S("strength"),evidence=BatchPages.Evidence(k.Entry),review=store.Now.AddDays(14).ToString("yyyy-MM-dd"),
                reverse="Withdraw if the effect reverses, the platforms disagree or the evidence ages out."}));
    }

    public void Snapshot(JsonObject batch)
    {
        string name=batch.S("name");
        batch["initial_bytes"]=BatchOperations.Bytes(store.Context,BatchPlans.Parse(name));
        var found=store.Load(plans.Home(name,BatchLearn.Findings)).Obj();
        batch["lessons"]=Lessons(found,batch.O("numbers"));
        batch["ideas"]=Sources(Path.Combine(store.Context.Home,"guides"),Path.Combine(store.Root,"..","instagram_ideas"));
        var pages=new JsonObject();
        foreach (string file in new[]{BatchPages.Brief,BatchPages.Learnings}) pages[file]=Fingerprint(store.PathAt(file));
        batch["sources"]=pages;
        batch["baseline"]=Fingerprint(store.Context.PathTo("benchmarks","AUDIT-57-66.md"));
        foreach (var previous in plans.Everything().Where(b=>b.S("contract")==BatchTen.Contract && b.S("state")=="finished"))
            Update(previous);
    }

    public static bool Released(string root,int n,string sha)
    {
        string stem=Path.Combine(root,"masters","part"+n);
        if (sha.Length!=64 || !Files.Regular(stem+".checks.json") || !Files.Regular(stem+".md")) return false;
        var proof=Files.Load(stem+".checks.json").Obj();
        return proof.I("episode")==n && proof.O("approval").S("approved_sha256")==sha && proof.O("verified").S("master_sha256")==sha &&
            File.ReadAllText(stem+".md").Contains(sha) && Fingerprint(stem+".mp4")==sha;
    }

    public void Update(JsonObject batch,IReadOnlyDictionary<int,JsonObject>? reviews=null)
    {
        if (batch.S("contract")!=BatchTen.Contract) return;
        string name=batch.S("name");
        int[] parts=BatchPlans.Parse(name);
        var rows=batch.O("episodes").Select(k=>k.Value.Obj()).ToArray();
        var released=parts.Where(n=>Released(store.Root,n,batch.O("episodes").O(n.ToString()).O("finished").S("sha256"))).ToArray();
        var sessions=rows.SelectMany(m=>m.A("sessions")).Select(Data.Obj).ToArray();
        var previous=plans.Everything().LastOrDefault(x=>x.S("contract")==BatchTen.Contract && x.S("state")=="finished" &&
            string.CompareOrdinal(x.S("prepared"),batch.S("prepared"))<0 && x.O("episodes").All(e=>e.Value!["finished"]!=null));
        var record=Data.Object(new {name,parts,released,state=batch.S("state"),previous=previous?.S("name"),reference="57-66",
            started=batch.S("prepared"),supervisors=batch.I("supervisors"),producer=batch["producer"],previous_plans=batch.A("previous_plans"),sessions,
            retries=Math.Max(0,sessions.Length-rows.Count(m=>m.A("sessions").Count!=0)-rows.Sum(m=>m.O("revisions").Count)),
            owner_notes=rows.Sum(m=>m.O("revisions").Count),issues=rows.Select(m=>m.S("stopped")).Where(s=>s!=""),
            seconds_in_sessions=sessions.Where(s=>s["ended"]!=null).Sum(s=>(BatchStore.When(s.S("ended"))-BatchStore.When(s.S("started"))).TotalSeconds),
            story=parts.ToDictionary(n=>n,n=>store.Load(new BatchStory(store,n).Marker)?.Keys().Where(k=>k is "script" or "workprint")
                .ToDictionary(k=>k,k=>store.Load(new BatchStory(store,n).Marker)!.O(k).Count)),
            used=rows.Where(m=>m["finished"]!=null && m.S("idea")!="").Select(m=>m.S("idea")).Distinct(),
            films=batch["episodes"],lessons=batch["lessons"],unknown="active minutes, story minutes, first acceptance, queue, redraws, uncached input, output, credits and fixed estimate pending verified metrics"});
        string path=plans.Home(name,AuditName);
        if (batch["operations"] is JsonObject measurements && batch.S("state")=="finished")
        {
            record["operations"]=measurements.DeepClone();
            record["unknown"]="agent active minutes, total interventions, first acceptance, story minutes, uncached input, output, credits and costs";
            record["operational_advice"]=Data.Array(BatchOperations.Advice(measurements,previous?["operations"] as JsonObject,record.I("retries")));
        }
        if (!JsonNode.DeepEquals(store.Load(path),record)) store.Save(path,record);
        new BatchShelf(store).Refresh(batch,reviews);
        string tables=plans.Home(name,"comparison.md");
        if (released.Length!=parts.Length || File.Exists(tables) || store.Root!=store.Context.Home) return;
        try
        {
            var code=new AuditCode(store.Context);
            var current=Audit.Batch(store.Context,code,parts);
            if (current.Films.Count!=parts.Length) throw new Failure("Incomplete session evidence.");
            var old=Audit.Batch(store.Context,code,previous==null ? Enumerable.Range(57,10).ToArray() : BatchPlans.Parse(previous.S("name")));
            store.Write(tables,AuditReport.Draft(store.Context,code,old,current,null));
        }
        catch (Exception error) when (error is Failure or IOException)
        {
            store.Write(plans.Home(name,"pending.txt"),"Comparative tables pending. "+error.Message);
        }
    }

    public JsonObject? Report(string name) => store.Load(plans.Home(name,AuditName));

    public static void AfterRelease(Context ctx,int n,Result result)
    {
        if (!BatchStory.Active(ctx,n)) return;
        try
        {
            var store=new BatchStore(ctx);
            using var guard=store.Lock("prepare");
            var plans=new BatchPlans(store);
            string name=store.Load(new BatchStory(store,n).Marker).Obj().S("batch");
            new BatchLedger(store).Update(plans.Load(name).Obj());
        }
        catch (Exception) { result.Note("Batch reconciliation pending at next prepare."); }
    }
}
