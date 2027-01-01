using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.BatchMath;

namespace Gia;

public sealed record BatchPreparation(string Text,JsonObject Numbers,string[] Gaps,int[] Undescribed);

/// Keep the plan, frozen evidence, episode pages and progress in the private learning folder.
public sealed partial class BatchPlans(BatchStore store)
{
    public const string Plan="plan.toml",State="batch.json",Owner="owner";
    public static readonly string[] LaneNames=["proven","variation","experiment"];
    public static readonly string[] Fields=["lane","builds_on","family","place","direction","wish","test","side","why","idea","recurring"];
    static readonly string[] Shared=["MASTER","Story","WRITING","PLAN_NEXT","Brief","Prompts","FILMMAKING","CONTRACT","DIRECTING"];
    readonly BatchServices services=new(store);
    readonly BatchRecords records=new(store);
    readonly BatchLinks links=new(store);

    /// A page an earlier batch froze may have been retired since. Only pages still tracked can go stale.
    public static bool Tracks(string file) => Shared.Any(guide=>file==$"guides/{guide}.md");

    public string Meaning(string lane) => lane switch
    {
        "proven"=>"a kind of story that has worked, with a new premise in a new world",
        "variation"=>"something that worked in part, with one thing changed on purpose",
        "experiment"=>$"something {store.Name} has hardly done",
        "owner"=>"a script or brief was already there, so it was made as it is",
        _=>throw new Failure("Unknown batch lane.")
    };

    public static int[] Parse(string text)
    {
        string joined=Regex.Replace(text.Trim().ToLowerInvariant(),@"\s*(?:-|–|\bto\b|\bthrough\b)\s*","-");
        SortedSet<int> numbers=[];
        foreach (var piece in Regex.Split(joined,@"\s*(?:,|\+|\band\b|\s)\s*"))
        {
            if (piece=="") continue;
            var m=Regex.Match(piece,@"^([0-9]+)(?:-([0-9]+))?$");
            if (!m.Success || !int.TryParse(m.Groups[1].Value,out int from) || from<1 ||
                !int.TryParse(m.Groups[m.Groups[2].Success ? 2 : 1].Value,out int to) || to<from || to-from>1000000)
                throw new Failure($"Cannot read \"{text}\" as episode numbers. Write them like 52-56.");
            foreach (int n in Enumerable.Range(from,to-from+1)) numbers.Add(n);
        }
        if (numbers.Count==0) throw new Failure("Which episodes? Write them like 52-56.");
        return numbers.ToArray();
    }

    public static string NameOf(IEnumerable<int> parts)
    {
        List<(int Start,int End)> runs=[];
        foreach (int n in parts)
            if (runs.Count!=0 && n==runs[^1].End+1) runs[^1]=(runs[^1].Start,n);
            else runs.Add((n,n));
        return string.Join('+',runs.Select(r=>r.Start==r.End ? r.Start.ToString() : $"{r.Start}-{r.End}"));
    }

    public static string Name(string text) => NameOf(Parse(text));

    public string Home(string name,params string[] paths)
    {
        if (Name(name)!=name) throw Failure.Usage("Use the batch's short name.");
        var root=store.PathAt("batches",name);
        return Files.Inside(root,paths);
    }

    public JsonObject? Load(string name)
    {
        var batch=store.Load(Home(name,State));
        if (batch!=null && (batch.S("name")!=name || !batch.O("episodes").Keys().SequenceEqual(Parse(name).Select(n=>n.ToString()))))
            throw new Failure($"The saved batch does not describe {name}. Restore its record.");
        return batch;
    }

    public void Save(JsonObject batch) => store.Save(Home(batch.S("name"),State),batch);

    public JsonObject[] Everything()
    {
        string root=store.PathAt("batches");
        if (!Directory.Exists(root)) return [];
        return Directory.EnumerateDirectories(root).Order(StringComparer.Ordinal).Select(Path.GetFileName)
            .Where(name=>name!=null && Regex.IsMatch(name,@"^[0-9]+(?:[-+][0-9]+)*$"))
            .Select(name=>Load(name!)).OfType<JsonObject>().Where(batch=>batch.S("state")!="dropped")
            .OrderBy(batch=>batch.S("prepared"),StringComparer.Ordinal).ToArray();
    }

    public string Script(int n) => store.Context.PathTo("films",n.ToString(),"script.md");
    public string Brief(int n) => store.Context.PathTo("films",n.ToString(),"brief.md");
    public static bool Written(string path) => BatchStore.Existing(path)!=null && new FileInfo(path).Length>0;

    public JsonObject Drafts(int n)
    {
        var drafts=new JsonObject();
        foreach (string path in new[]{Script(n),Brief(n)}.Where(Written))
            drafts[Path.GetFileName(path)]=Files.Sha(path);
        return drafts;
    }

    /// Choose lanes by how far short each is in the rolling window of twenty planned films.
    public static string[] Lanes(Dictionary<int,JsonObject> saved,int count,JsonObject mix)
    {
        var past=saved.OrderBy(k=>k.Key).Select(k=>(k.Value["intended"] as JsonObject)?.S("lane"))
            .Where(l=>l!=null && LaneNames.Contains(l)).TakeLast(Math.Max(0,20-count)).ToArray();
        var have=LaneNames.ToDictionary(lane=>lane,lane=>past.Count(l=>l==lane));
        List<string> chosen=[];
        foreach (int total in Enumerable.Range(past.Length+1,count))
        {
            string lane=LaneNames.Reverse().MaxBy(l=>mix.N(l)*total-100*have[l])!;
            have[lane]++;
            chosen.Add(lane);
        }
        return chosen.OrderBy(l=>Array.IndexOf(LaneNames,l)).ToArray();
    }

    public static string[] GivenLanes(string text,int count)
    {
        string[] pieces=text.Trim().Split('/');
        if (pieces.Length!=3 || pieces.Any(p=>!p.All(char.IsAsciiDigit) || !int.TryParse(p,out _)) ||
            pieces.Sum(p=>long.Parse(p))!=count)
            throw new Failure($"Write the lanes as proven/variation/experiment with a sum of {count}, such as {count}/0/0.");
        return LaneNames.SelectMany((lane,i)=>Enumerable.Repeat(lane,int.Parse(pieces[i]))).ToArray();
    }

    public (string? Start,string Word) Begun(int n)
    {
        if (BatchFilm.Master(store.Context,n)!=null || records.Load(n)?.O("film").S("state")=="released")
            return (null,"released");
        string word=services.Reply("prompt","check",n.ToString()).S("state","unknown");
        return (word switch { "planned"=>"brief","free"=>Written(Script(n)) ? "script" : "free",_=>null },word);
    }

    public Dictionary<int,string> Claim(int[] parts,string name)
    {
        foreach (var other in Everything())
        {
            var shared=parts.Where(n=>other.O("episodes").ContainsKey(n.ToString())).Order().ToArray();
            string batch=other.S("name");
            if (batch!=name && other.S("state")!="finished" && shared.Length!=0)
                throw new Failure($"{BatchFresh.Parts(shared)} already belong to batch {batch}, which is not finished. "+
                    $"To go on with it: gia batch status {batch}. To give it up: gia batch drop {batch}");
        }
        Dictionary<int,string> start=[];
        List<string> wrong=[];
        foreach (int n in parts)
        {
            var (kind,word)=Begun(n);
            if (kind==null) wrong.Add(word=="released" ? $"Part {n} is not free. It was published already. Make a standalone experiment with gia fork {n}." : $"Part {n} is not free. GIA says: {word}.");
            else start[n]=kind;
        }
        if (wrong.Count!=0) throw new Failure(string.Join('\n',wrong)+"\nNothing was started. Choose other numbers.");
        return start;
    }

    public static string Template(int[] parts,Dictionary<int,string> starts,string[] lanes,bool ten=false)
    {
        int next=0;
        List<string> lines=[];
        foreach (int n in parts)
        {
            string mine=starts[n]!="free" ? Owner : lanes[next++];
            lines.AddRange([$"[part{n}]",$"lane = \"{mine}\"","recurring = \"\""]);
            if (mine!=Owner)
                lines.AddRange(["builds_on = []","family = \"\"","place = \"\"","direction = \"\"","idea = \"\"","wish = \"\"","test = \"\"","side = \"\""]);
            if (ten && mine!=Owner) lines.AddRange(["opening = \"\"","payoff = \"\""]);
            lines.AddRange(["why = \"\"",""]);
        }
        return string.Join('\n',lines);
    }

    public (JsonObject Batch,BatchPreparation? New) Prepare(int[] parts,string? wanted=null,Action<JsonObject>? freeze=null)
    {
        string name=NameOf(parts);
        var old=Load(name);
        if (old!=null && (old.S("state")!="planning" || old.S("contract")==BatchTen.Contract)) return (old,null);
        var start=Claim(parts,name);
        var fresh=new BatchFresh(store);
        using var guard=store.Lock("learn");
        records.Refresh();
        var data=BatchResults.Load(store);
        var (found,saved)=new BatchLearn(store).Update(data);
        var now=fresh.State(data.Captures);
        var others=saved.Where(k=>!parts.Contains(k.Key)).ToDictionary();
        string text=new BatchPages(store).Publish(found,others,now);
        int count=start.Values.Count(kind=>kind=="free");
        var chosen=!string.IsNullOrEmpty(wanted) ? GivenLanes(wanted,count) : Lanes(freeze!=null && count==10 ? [] : others,count,store.Knobs.O("mix"));
        string empty=Template(parts,start,chosen,freeze!=null);
        string path=Home(name,Plan);
        if (BatchStore.Existing(path)==null || (old!=null && Files.Digest(File.ReadAllText(path).ReplaceLineEndings("\n"))==old.S("empty_plan")))
            store.Write(path,empty);
        store.Write(Home(name,BatchPages.Brief),text);
        store.Save(Home(name,BatchLearn.Findings),found);
        var batch=Data.Object(new
        {
            name,state="planning",rule13=true,prepared=BatchStore.Iso(store.Now),brief=Files.Digest(text),numbers=now,lanes=chosen,
            empty_plan=Files.Digest(empty),episodes=parts.ToDictionary(n=>n,n=>new {start=start[n]})
        });
        freeze?.Invoke(batch);
        new BatchLedger(store).Snapshot(batch,found,others);
        Save(batch);
        return (batch,new(text,now,fresh.Coverage(data.Table,saved).Concat(BatchFresh.Moved(found)).ToArray(),fresh.Undescribed(saved)));
    }

    public JsonObject ReadPlan(string name)
    {
        string path=Home(name,Plan);
        if (BatchStore.Existing(path)==null) throw new Failure($"There is no plan at {path}.");
        if (OperatingSystem.IsLinux()) File.SetUnixFileMode(path,UnixFileMode.UserRead|UnixFileMode.UserWrite);
        Files.Own(path,store.Root);
        try { return new SessionRegistry(File.ReadAllText(path),Plan).Parse(false); }
        catch (Failure e) { throw new Failure($"{path} cannot be read: {e.Message}. Put every text in one pair of double quotation marks."); }
    }

    public JsonObject Guides()
    {
        JsonObject found=[];
        foreach (string guide in Shared)
        {
            string name=$"guides/{guide}.md";
            string path=Files.Inside(store.Context.Home,name);
            if (BatchStore.Existing(path)==null) continue;
            string text=File.ReadAllText(path).ReplaceLineEndings("\n");
            // Keep the original snapshot key so older batches can request a fresh revision.
            if (guide=="DIRECTING")
            {
                foreach (string chapter in Catalog.DirectingChapters)
                {
                    string file=Files.Inside(store.Context.Home,"guides",chapter);
                    if (BatchStore.Existing(file)!=null)
                        text+="\n"+chapter+" "+Files.Digest(File.ReadAllText(file).ReplaceLineEndings("\n"));
                    else if (text.Contains("("+chapter+")",StringComparison.Ordinal))
                        throw Failure.Refuse($"Restore guides/{chapter} before starting a batch.");
                }
            }
            found[name]=Files.Digest(text);
        }
        return found;
    }
}
