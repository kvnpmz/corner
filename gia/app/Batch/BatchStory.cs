using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

/// Tie each creative decision to the words, timing and media the reviewer actually used.
public sealed class BatchStory(BatchStore store,int n)
{
    public const string Blind="After one listen, what is the problem, why does it happen, what changes at the end and what did you have to guess?";
    public static readonly string[] Dimensions=["clarity","hook","comedy and rhyme","performance","face and wardrobe","blocking and motion","paint","sound","subtitles","timing"];
    const string Early="out/work/early/night/workprint.mp4",Captions="out/candidate.srt";
    string Movie => "out/"+ReleaseFiles.ReviewName(Film("out"),n);
    string Film(string path) => store.Context.PathTo("films",n.ToString(),path);
    string Home(string file) => store.PathAt("hands_off","part"+n,file);
    public string Marker => Home("story-v2.json");
    string Hash(string path) => BatchStore.Existing(Film(path))!=null ? Files.Sha(Film(path)) : throw new Failure($"Missing films/{n}/{path}");
    static string Plain(string s) => Regex.Replace(s.Trim(),@"\s+"," ");
    static void Require(bool ok,string issue)
    {
        if (!ok) throw new Failure(issue);
    }

    static void Judgment(JsonObject evidence,params string[] fields)
    {
        HashSet<string> seen=[];
        foreach (string key in fields)
        {
            string text=Plain(evidence.S(key));
            Require(text.Split(' ').Length>=6 && seen.Add(text) && text.Distinct().Count()>10,
                $"Give a specific judgment about {key}, citing the beat and why it works.");
        }
    }

    public static void Script(string script,string brief,JsonObject proof,JsonArray? cues=null)
    {
        string[] lines=script.ReplaceLineEndings("\n").Split('\n');
        var spoken=Voicebank.ScriptLines(script).Values.ToArray();
        Require(spoken.Length>=2,"Use unique **M / line_id** dialogue lines.");
        var text=spoken.Select(m=>Plain(m.Text)).ToArray();
        int exchange=Array.FindIndex(spoken,m=>m.Actor!=spoken[0].Actor);
        Require(exchange>=1 && text.Take(exchange+1).Any(s=>Regex.IsMatch(s,@"(?i)\bgoon\b")),"Say goon in the first exchange.");
        Require(spoken[^1].Actor=="M","Marv must speak last.");
        foreach (var line in text)
        {
            Require(!Regex.IsMatch(line,@"[\p{Pd}−]"),"No subtitle dashes: "+line);
            Require(!Regex.IsMatch(line,@"(?i)\b(two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|one hundred)\b"),"Use figures: "+line);
        }
        foreach (var key in new[]{"setup","payoff"})
        {
            string sentence=proof.S(key);
            Require(sentence.Length is >=20 and <=260 && lines.Contains(sentence) && brief.ReplaceLineEndings("\n").Split('\n').Contains(sentence),
                $"Carry the same {key} sentence through script and brief.");
        }
        Require(proof.S("setup")!=proof.S("payoff"),"Separate setup from payoff.");
        var fixedBlock=Regex.Match(brief,@"(?ms)^### Fixed\s*(.*?)(?=^#|\z)").Groups[1].Value;
        foreach (Match quote in Regex.Matches(fixedBlock,"[“\"]([^”\"\\n]+)[”\"]"))
            Require(string.Join(" ",text).Contains(Plain(quote.Groups[1].Value)),"Restore fixed words: "+quote.Value);
        int opening=-1,last=-1;
        foreach (var key in new[]{"problem","rule","turn","rhyme"})
        {
            string line=proof.S(key);
            int index=Array.IndexOf(text,line);
            Require(index>=0,$"Point {key} to an exact spoken line. A prop alone cannot supply a cause.");
            if (key=="problem") opening=index;
            if (key=="rhyme") Require(index==text.Length-1,"The payoff changed. Check the last rhyme.");
            Require(index>=last,"Explain the causes in story order.");
            last=index;
        }
        Judgment(proof,"stakes","causes","referents","numbers","deadpan","laugh");
        if (cues==null) return;
        var timed=cues.Select(Data.Obj).ToArray();
        Require(Plain(string.Join(" ",timed.Select(c=>c.S("text"))))==string.Join(" ",text),"Spoken script and timed subtitles disagree.");
        int length=string.Join(" ",text.Take(opening+1)).Length;
        Require(Plain(string.Join(" ",timed.TakeWhile(c=>c.I("end")<=315).Select(c=>c.S("text")))).Length>=length,
            "Establish the immediate problem by about 10 seconds.");
    }

    public static void Compare(JsonObject sheet)
    {
        foreach (string dimension in Dimensions)
        {
            var item=sheet.O(dimension);
            Require(item.I("part") is >=57 and <=66 && item.S("at").Trim()!="" && item.S("result") is "parity" or "improvement",
                $"{dimension}: resolve regression or uncertainty against a beat from Parts 57–66.");
            Judgment(item,"why");
        }
        Judgment(sheet,"watched","heard","limits");
    }

    string Inputs(string stage)
    {
        if (stage=="script") return Files.Digest(string.Join("|",Hash("script.md"),Hash("brief.md"),Hash("out/story.json")));
        string prior=stage=="workprint" ? "script" : "workprint";
        string parent=Home(prior+".json");
        Require(BatchStore.Existing(parent)!=null,$"Missing {prior} evidence.");
        string snapshot=Files.Sha(parent);
        Check(prior);
        string[] files=stage=="workprint" ? [Early,Captions,"out/prepared.json","out/clarity.json"] :
            [Movie,"out/parity.json","card.md","notes.md","out/checks/review-packet.json"];
        return Files.Digest(snapshot+"|"+string.Join("|",files.Select(Hash)));
    }

    string Listening(string sha) => Home("listen-"+sha+".json");

    bool Current(JsonObject? record,string stage,string digest)
    {
        if (record==null || record.S("stage")!=stage || record.S("inputs")!=digest) return false;
        if (stage=="script")
            return BatchStore.Existing(Film("out/batch-reference.json"))!=null && Hash("out/batch-reference.json")==record.S("reference");
        string sha=Hash(stage=="workprint" ? Early : Movie);
        if (record.S("sha256")!=sha || BatchStore.Existing(Listening(sha))==null || Files.Sha(Listening(sha))!=record.S("listen"))
            return false;
        return stage=="workprint" || BatchStore.Existing(Film("out/checks/"+Viewing.Name))!=null &&
            Hash("out/checks/"+Viewing.Name)==record.S("look");
    }

    public void Check(string stage)
    {
        var record=store.Load(Home(stage+".json"));
        Require(Current(record,stage,Inputs(stage)),$"Missing or stale {stage} evidence. Run gia batch story {n} {stage}.");
    }

    public static bool Active(Context ctx,int n) =>
        File.Exists(ctx.PathTo("films",n.ToString(),"out","batch-reference.json")) ||
        File.Exists(ctx.PathTo("realkevbase_analytics","learning","hands_off","part"+n,"story-v2.json")) ||
        !string.IsNullOrEmpty(Environment.GetEnvironmentVariable("SHOWRUNNER_LEARNING")) &&
            File.Exists(new BatchStory(new BatchStore(ctx),n).Marker);

    public static void Before(Context ctx,int n,bool candidate)
    {
        if (!Active(ctx,n)) return;
        var story=new BatchStory(new BatchStore(ctx),n);
        story.Check(candidate ? "workprint" : "script");
        ProductionLibrary.Frozen(ctx,n);
    }

    public string Record(string stage)
    {
        Require(stage is "script" or "workprint" or "review","Choose script, workprint or review.");
        using var guard=store.Lock("story"+n);
        var marker=store.Load(Marker) ?? throw new Failure($"No checked batch direction for Part {n}.");
        string digest=Inputs(stage);
        string page=Home(stage+".json");
        var prior=store.Load(page);
        if (Current(prior,stage,digest)) return $"Part {n} {stage} already checked.";
        var failures=marker.O(stage);
        Require(failures.Count<2,"Held after one correction. "+failures.LastOrDefault().Value);
        string Read(string path) => File.ReadAllText(Film(path));
        JsonObject Evidence(string path) => BatchStore.Read(Film(path)).Obj();
        var services=new BatchServices(store);
        string sha=stage=="script" ? "" : Hash(stage=="workprint" ? Early : Movie);
        var record=Data.Object(new {stage,inputs=digest,sha256=sha,at=BatchStore.Iso(store.Now)});
        if (stage!="script")
        {
            string audio=Listening(sha);
            if (prior?.S("sha256")!=sha || BatchStore.Existing(audio)==null || prior.S("listen")!=Files.Sha(audio))
            {
                string source=Film(stage=="workprint" ? Early : Movie);
                var heard=services.Reply("listen",source,"--local");
                Require(heard.I("exit")==0 && heard.B("local") && heard.S("source")==source && heard.N("seconds")>=49 &&
                    Files.Sha(source)==sha,"Listen to the full current soundtrack.");
                store.Save(audio,heard);
            }
            record["listen"]=Files.Sha(audio);
        }
        try
        {
            Script(Read("script.md"),Read("brief.md"),Evidence("out/story.json"),stage=="script" ? null : Subtitles.Read(Read(Captions)));
            if (stage=="workprint")
            {
                var timed=Evidence("out/clarity.json");
                Require(timed.S("sha256")==sha,"Review this workprint by its full SHA-256.");
                Judgment(timed,"opening","ending","picture","humor");
            }
            if (stage=="review")
            {
                var sheet=Evidence("out/parity.json");
                Require(sheet.S("sha256")==sha,"Compare this exact candidate.");
                Compare(sheet);
                if (marker.S("recurring")!="")
                    record["recurring"]=Data.Array(BatchRecurring.Review(store.Context,n,sha,marker.S("recurring")));
            }
        }
        catch (Failure error) when (stage!="review")
        {
            failures[digest]=error.Message;
            marker[stage]=failures;
            store.Save(Marker,marker);
            throw;
        }
        if (stage=="review")
        {
            var look=services.Reply("look",n.ToString());
            Require(look.I("exit")==0 && look.O("look").S("by")!="" && look.O("look").S("sha256")==sha,
                "Resolve fresh visual review for the exact candidate.");
            record["look"]=Hash("out/checks/"+Viewing.Name);
        }
        Require(Inputs(stage)==digest,"Inputs changed during review.");
        if (stage=="script")
        {
            Files.Save(Film("out/batch-reference.json"),marker.O("reference"));
            Files.Own(Film("out/batch-reference.json"),store.Root);
            record["reference"]=Hash("out/batch-reference.json");
        }
        Require(Current(record,stage,digest),"Review evidence changed before it could be saved.");
        store.Save(page,record);
        return $"Part {n} {stage} evidence saved.";
    }
}
