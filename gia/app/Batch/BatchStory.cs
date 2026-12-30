using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace Gia;

/// Tie each creative decision to the words, timing and media the reviewer actually used.
public sealed class BatchStory(BatchStore store,int n)
{
    public const string Blind="After one listen, what is the problem, why does it happen, what changes at the end and what did you have to guess?";
    public static readonly string[] Dimensions=["clarity","hook","comedy and rhyme","performance","face and wardrobe","blocking and motion","paint","sound","subtitles","timing"];
    const string Early="out/work/early/night/workprint.mp4",Movie="out/candidate.mp4",Captions="out/candidate.srt";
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
        var spoken=lines.Select(x=>Regex.Match(x,@"^\*\*(\w+) / ([\w.]+)\*\*\s+(.+)$")).Where(m=>m.Success).ToArray();
        Require(spoken.Length>=2 && spoken.Select(m=>m.Groups[2].Value).Distinct().Count()==spoken.Length,"Use unique **M / line_id** dialogue lines.");
        var text=spoken.Select(m=>Plain(m.Groups[3].Value)).ToArray();
        int exchange=Array.FindIndex(spoken,m=>m.Groups[1].Value!=spoken[0].Groups[1].Value);
        Require(exchange>=1 && text.Take(exchange+1).Any(s=>Regex.IsMatch(s,@"(?i)\bgoon\b")),"Say goon in the first exchange.");
        Require(spoken[^1].Groups[1].Value=="M","Marv must speak last.");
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
        string[] files=["script.md","brief.md","out/story.json"];
        if (stage!="script") files=[..files,Early,Captions,"out/prepared.json","out/clarity.json"];
        if (stage=="review") files=[..files,Movie,"out/parity.json","card.md","notes.md","out/checks/review-packet.json"];
        return Files.Digest(string.Join("|",files.Select(Hash)));
    }

    public void Check(string stage)
    {
        var record=store.Load(Home(stage+".json"));
        Require(record!=null && record.S("inputs")==Inputs(stage),$"Missing or stale {stage} evidence. Run gia batch story {n} {stage}.");
    }

    public static bool Active(Context ctx,int n) => File.Exists(ctx.PathTo("realkevbase_analytics","learning","hands_off","part"+n,"story-v2.json"));

    public static void Before(Context ctx,int n,bool candidate)
    {
        if (!Active(ctx,n)) return;
        var story=new BatchStory(new BatchStore(ctx),n);
        story.Check(candidate ? "workprint" : "script");
    }

    public string Record(string stage)
    {
        Require(stage is "script" or "workprint" or "review","Choose script, workprint or review.");
        using var guard=store.Lock("story"+n);
        var marker=store.Load(Marker) ?? throw new Failure($"No checked batch direction for Part {n}.");
        if (stage!="script") Check(stage=="review" ? "workprint" : "script");
        string digest=Inputs(stage);
        string page=Home(stage+".json");
        if (store.Load(page)?.S("inputs")==digest) return $"Part {n} {stage} already checked.";
        var failures=marker.O(stage);
        Require(failures.Count<2,"Held after one correction. "+failures.LastOrDefault().Value);
        string Read(string path) => File.ReadAllText(Film(path));
        JsonObject Evidence(string path) => BatchStore.Read(Film(path)).Obj();
        var services=new BatchServices(store);
        string sha=stage=="script" ? "" : Hash(stage=="workprint" ? Early : Movie);
        if (stage!="script" && store.Load(Home("listen-"+sha+".json"))==null)
        {
            var heard=services.Reply("listen",Film(stage=="workprint" ? Early : Movie),"--local");
            Require(heard.B("local") && heard.N("seconds")>=49,"Listen to the full soundtrack.");
            store.Save(Home("listen-"+sha+".json"),heard);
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
        }
        Require(Inputs(stage)==digest,"Inputs changed during review.");
        if (stage=="script")
        {
            Files.Save(Film("out/batch-reference.json"),marker.O("reference"));
            Files.Own(Film("out/batch-reference.json"),store.Root);
        }
        store.Save(page,Data.Object(new {stage,inputs=digest,sha256=sha,at=BatchStore.Iso(store.Now)}));
        return $"Part {n} {stage} evidence saved.";
    }
}
