using System.ComponentModel;
using System.Globalization;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.BatchMath;

namespace Gia;

public sealed record BatchLine(double At,double Until,string Speaker,string Text,double[] Marks)
{
    public JsonObject Spoken() => Data.Object(new {at=At,speaker=Speaker,text=Text});

    /// Use a saved word start when available, otherwise use the share of this line already spoken.
    public double Moment(int position)
    {
        int i=Words(Text[..position]).Length;
        if (Marks.Length>0 && Marks.Length==Words(Text).Length) return Rounded(At+Marks[i],1);
        return Rounded(At+(Until-At)*Text[..position].EnumerateRunes().Count()/Math.Max(1,Text.EnumerateRunes().Count()),1);
    }
}

public sealed record BatchShot(double At,double Until,string Place,string What);

/// Measure the delivered movie or, for an unreleased episode, the review cut.
public sealed partial class BatchFilm
{
    public const int Version=3, Fps=30;
    static readonly Regex Goon=new(@"\bgoon\w*",RegexOptions.IgnoreCase|RegexOptions.CultureInvariant);
    static readonly Regex Tokens=new(@"[A-Za-z0-9$%][A-Za-z0-9'’$%,.:]*");
    readonly string? mix;
    readonly string[]? sources;
    readonly bool original;
    readonly int number;
    readonly string probe;
    readonly JsonObject? checks;
    readonly JsonObject? shots;
    readonly string? card;
    readonly string? direction;
    readonly string? lines;
    public string? Draft { get; }
    public string? Movie { get; }
    public string State { get; }
    public string Title => (card?.TrimStart().Split('\n')[0].TrimStart('#',' ').Trim().Split('•')[^1] ?? "").Trim();
    public bool Shot => sources?.Any(path=>path.EndsWith("marv_pistol/sync.wav",StringComparison.Ordinal)) ??
        mix?.Contains(original ? "marv_pistol.SOUND" : "marv_pistol/sync.wav")==true;

    /// Keep the published original for learning even after a remake is released locally.
    public static string? Master(Context ctx,int n)
    {
        string history=ctx.Settings.Text("paths.corner");
        if (n is >0 and <=56 && history.Length>0)
        {
            string old=Files.Inside(history,"films",$"part{n}.mp4");
            if (BatchStore.Existing(old)!=null) return old;
        }
        return BatchStore.Existing(ctx.PathTo("masters",$"part{n}.mp4"));
    }

    /// A removed historical release is never replaced in the records by a comparison cut.
    public bool Accepts(JsonObject? record)
    {
        if (record?["film"] is not JsonObject film || film.S("state")!="released") return true;
        if (State!="released") return false;
        return original || film.S("path")=="" || film.S("path").StartsWith("masters/",StringComparison.Ordinal);
    }

    public static int[] Parts(Context ctx)
    {
        var live=ctx.PathTo("films");
        var parts=Contracts.Delivered(ctx,true).ToHashSet();
        if (Directory.Exists(live))
            foreach (string path in Directory.EnumerateDirectories(live))
                if (int.TryParse(Path.GetFileName(path),out int n) && n>0 && n.ToString()==Path.GetFileName(path) &&
                    BatchStore.Existing(ReleaseFiles.Candidate(ctx,n))!=null) parts.Add(n);
        return parts.Order().ToArray();
    }

    static string? ReadFile(string? path) => path==null ? null : File.ReadAllText(path).ReplaceLineEndings("\n");
    static JsonObject? Read(string? path) => path==null ? null : BatchStore.Read(path)?.AsObject();

    public BatchFilm(Context ctx,int n)
    {
        number=n;
        string name=$"part{n}";
        string? master=Master(ctx,n);
        bool old=master!=null && master!=ctx.PathTo("masters",name+".mp4");
        original=old;
        probe=ctx.Settings.Text("batch.ffprobe","ffprobe");
        string live=ctx.PathTo("films",n.ToString());
        string? FileAt(string root,string path) => BatchStore.Existing(Files.Inside(root,path));
        Movie=master ?? BatchStore.Existing(ReleaseFiles.Candidate(ctx,n));
        State=master!=null ? "released" : Movie!=null ? "review" : Directory.Exists(live) ? "in production" : "none";
        string library=old ? ctx.Settings.Text("paths.corner") : ctx.Root;
        string archive=ctx.Settings.Text("paths.archive");
        string? From(string current,params string[] history)
        {
            if (!old) return FileAt(live,current);
            if (archive.Length==0) return null;
            foreach (var root in new[]{ Files.Inside(archive,name),Files.Inside(archive,name,name) })
                foreach (var file in history)
                    if (FileAt(root,file) is string path) return path;
            return null;
        }
        string released=old ? Files.Inside(library,"films") : ctx.PathTo("masters");
        card=ReadFile(master!=null ? FileAt(released,name+".md") : FileAt(live,"card.md"));
        checks=Read(FileAt(released,name+".checks.json"));
        lines=From("out/performance.json","performance.json");
        shots=Read(From("out/shots.json","shots.json"));
        direction=From("out/direction.json","direction.json");
        if (!old && FileAt(live,"out/audio/sources.json") is string audio) sources=BatchStore.Read(audio).Strings();
        mix=ReadFile(From("sound.lua","mix.py"));
        Draft=ReadFile(old ? FileAt(library,"scripts/"+name+".md") : FileAt(live,"out/briefs/draft.md") ?? FileAt(live,"script.md"));
    }

    public string? Fingerprint()
    {
        if (Movie==null) return null;
        if (State=="released" && checks?.O("approval")["approved_sha256"] is JsonNode sha) return sha.Str();
        if (State=="review" && BatchStore.Existing(Path.Combine(Path.GetDirectoryName(Movie)!,"candidate.sha256")) is string path)
        {
            string? digest=CandidateSidecar.ReviewDigest(number,path);
            return digest!=null && Files.Sha(Movie)==digest ? digest : null;
        }
        if (card!=null && Regex.Match(card,@"\b[0-9a-f]{64}\b") is {Success:true} match) return match.Value;
        return Files.Sha(Movie);
    }

    public DateTimeOffset? Finished()
    {
        if (Movie==null) return null;
        var when=BatchStore.Local(File.GetLastWriteTimeUtc(Movie));
        if (State=="released" && checks?.O("verified").S("at") is { Length:>0 } at)
        {
            var verified=BatchStore.Local(BatchStore.When(at));
            if (verified<when) when=verified;
        }
        return BatchStore.Seconds(when);
    }

    public Dictionary<string,string> Card()
    {
        Dictionary<string,string> facts=[];
        foreach (string line in (card ?? "").Split('\n'))
        {
            var found=Regex.Match(line.Trim(),@"^(?:- \*\*)?([A-Z][A-Za-z ]{2,24}?)(?:\*\*| •|:)\s+(.+)$");
            if (found.Success) facts[found.Groups[1].Value.Trim()]=found.Groups[2].Value.Trim();
        }
        return facts;
    }

    double? GivenSeconds()
    {
        if (checks?.O("render")["frames"].IsInt()==true) return checks.O("render").N("frames")/Fps;
        if (State=="released" && shots?.N("frames") is >0) return shots.N("frames")/Fps;
        return null;
    }

    public double? Seconds()
    {
        if (GivenSeconds() is double t) return t;
        if (Movie!=null)
        {
            try
            {
                var response=ProcessTool.Run(probe,["-v","error","-show_entries","format=duration","-of","csv=p=0",Movie]);
                if (response.Code==0 && double.TryParse(response.Stdout,NumberStyles.Float,CultureInfo.InvariantCulture,out double n)) return n;
            }
            catch (Win32Exception) {}
        }
        return null;
    }

    public BatchLine[] Lines()
    {
        if (lines==null) return [];
        List<BatchLine> result=[];
        foreach (var row in BatchStore.Read(lines).Arr().Select(Data.Obj))
        {
            var text=(row.S("text") is {Length:>0} t ? t : row.S("line")).Trim();
            if (text.Length==0) continue;
            var actor=row.S("speaker") switch { "M"=>"Marv","G"=>"Gus",var name=>name };
            result.Add(new(Rounded(row.N("start")/Fps,1),Rounded(row.N("end")/Fps,1),actor,text,row["words"]?.Doubles() ?? []));
        }
        return result.ToArray();
    }

    public BatchShot[] Shots() => shots?.A("shots").Select(Data.Obj).Where(s=>s["start"]!=null && s["end"]!=null)
        .Select(s=>new BatchShot(Rounded(s.N("start")/Fps,1),Rounded(s.N("end")/Fps,1),
            s.S("set") is {Length:>0} place ? place : s.S("location"),
            s["action"] is JsonNode action && action.ToString()!="" && action is not JsonArray {Count:0} ? Plain(action) : s["id"]?.ToString() ?? "")).ToArray() ?? [];

    public string[] Songs()
    {
        var texts=sources ?? (original ? Read(direction)?.O("inputs").Keys() ?? [] : []).Where(name=>name.StartsWith("audio/music/"))
            .Append(mix ?? "").ToArray();
        return new[]{("neon_drive","Neon Drive"),("skyline","Skyline")}.Where(k=>texts.Any(t=>t.Contains(k.Item1)))
            .Select(k=>k.Item2).ToArray();
    }

    public JsonObject Measure()
    {
        var length=Seconds();
        var facts=new JsonObject {["version"]=Version};
        if (length is >0) facts["seconds"]=Rounded(length.Value,3);
        var said=Lines();
        if (said.Length>0)
        {
            int count=said.Sum(r=>Tokens.Count(r.Text));
            var quiet=said.Zip(said.Skip(1),(a,b)=>(Gap:b.At-a.Until,At:a.Until)).DefaultIfEmpty().Max();
            var first=said.FirstOrDefault(r=>Goon.IsMatch(r.Text));
            facts["opening_line"]=said[0].Spoken();
            facts["closing_line"]=said[^1].Spoken();
            facts["first_word_at"]=said[0].At;
            facts["lines"]=said.Length;
            facts["words"]=count;
            facts["voices"]=said.Select(r=>r.Speaker).Distinct().Count();
            facts["marv_share"]=Rounded((double)said.Where(r=>r.Speaker=="Marv").Sum(r=>Tokens.Count(r.Text))/count,2);
            facts["marv_speaks_last"]=said[^1].Speaker=="Marv";
            facts["longest_pause"]=Rounded(quiet.Gap,1);
            facts["longest_pause_at"]=quiet.At;
            facts["goon_count"]=said.Sum(r=>Goon.Count(r.Text));
            if (first!=null)
            {
                facts["goon_first"]=first.Moment(Goon.Match(first.Text).Index);
                facts["goon_line"]=first.Spoken();
            }
            if (length is >0) facts["quiet_ending"]=Rounded(Math.Max(0,length.Value-said[^1].Until),1);
        }
        var cuts=Shots();
        if (cuts.Length>0)
        {
            facts["shots"]=cuts.Length;
            facts["shot_seconds"]=Rounded(Median(cuts.Select(s=>s.Until-s.At)),1);
            facts["cuts_first_5s"]=cuts.Count(s=>s.At is >0 and <5);
            facts["places"]=cuts.Select(s=>s.Place).Where(x=>x!="").Distinct().Count();
        }
        if (direction!=null || sources!=null || !original && mix!=null) facts["owner_songs"]=Data.Array(Songs());
        if (mix!=null || sources!=null) facts["gunshot"]=Shot;
        return facts;
    }

    /// Count lines that survived from the first dialogue on the script page.
    public JsonObject? CompareDraft()
    {
        if (Draft==null || lines==null) return null;
        static string PlainLine(string text) => string.Join(' ',Tokens.Matches(text.ToLowerInvariant()).Select(m=>m.Value)).Trim('.',',');
        var draft=Regex.Matches(Draft.Split("\n## ",2)[0],@"^\**(Marv|Gus)\**\s*:\**\s*(.+)$",RegexOptions.Multiline)
            .Select(m=>(Speaker:m.Groups[1].Value,Text:m.Groups[2].Value.Trim())).ToArray();
        var said=Lines().Select(r=>PlainLine(r.Text)).ToArray();
        if (draft.Length==0 || said.Length==0) return null;
        string joined=string.Join(' ',said);
        return Data.Object(new
        {
            draft_words=draft.Sum(r=>Tokens.Count(r.Text)),kept_lines=draft.Count(r=>joined.Contains(PlainLine(r.Text))),
            draft_lines=draft.Length,opening_changed=!string.Join(' ',said.Take(2)).Contains(PlainLine(draft[0].Text)),
            ending_changed=!string.Join(' ',said.TakeLast(3)).Contains(PlainLine(draft[^1].Text)),
            draft_opening=$"{draft[0].Speaker}: {draft[0].Text}",draft_ending=$"{draft[^1].Speaker}: {draft[^1].Text}"
        });
    }
}
