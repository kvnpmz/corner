using System.Net;
using System.Text;
using System.Text.Json.Nodes;

namespace Gia;

public static partial class Dialogue
{
    const int Rate = 48000;

    /// Write the requested stereo extracts and a local page against the exact reviewed frame clock.
    public static void Inspect(ReviewMovie clip,string[]? keys,bool dry,Listening? ears=null,string? ask=null)
    {
        if (clip.Checks == null) throw Failure.Refuse("speech review needs matching checks for this movie");
        string path = ReviewMovie.Inside(clip.Context.Out,Path.Combine(Path.GetDirectoryName(clip.Checks)!,"audio-review.json"));
        string digest = Files.Sha(path);
        if (Files.Load(path) is not JsonObject report || report.S("sha256") != clip.Sha)
            throw Failure.Refuse("audio review does not match the movie SHA");
        clip.Files["speech_report"]=clip.Rel(path);
        clip.Data["speech_report_sha256"]=digest;
        var rows = Flagged(report,clip.Count,keys);
        clip.Data["speech"]=new JsonArray(rows);
        if (rows.Length == 0)
        {
            clip.Lines.Add("No flags or long internal pauses, so nothing was heard. Name the lines that matter with --line ID,ID");
            return;
        }
        string folder = $"work/comparisons/speech-{clip.Sha[..12]}-{digest[..12]}";
        string name = string.Join('-',keys ?? []);
        if (name.Length > 80) name=Files.Digest(name)[..12];
        string page = clip.Destination(folder,keys?.Length > 0 ? $"line-{name}.html" : "index.html");
        clip.Files["listening_page"]=clip.Rel(page);
        clip.Lines.Add((dry ? "Planned " : "Open ")+clip.Rel(page));
        clip.Lines.Add("Compare pronunciation, timing, stress and delivery. ASR cannot judge these"+
            (ears == null ? ", --listen adds a second opinion." : "."));
        List<string> html = [
            "<!doctype html><html lang=\"en\"><meta charset=\"utf-8\"><title>Dialogue review</title>",
            "<style>body{font:18px/1.5 system-ui;max-width:48rem;margin:auto;padding:2rem}"+
            "audio{display:block;width:100%}section{border-top:1px solid #999}code{overflow-wrap:anywhere}</style>",
            $"<h1>Part {clip.Episode} · Dialogue</h1><code>{clip.Sha}</code>",
            "<p>Listen in context first. Check consonants, stress, pacing and delivery against the direction. "+
            "Transcript differences, timing and correlation are advisory.</p>"
        ];
        byte[] pcm = [];
        if (!dry)
        {
            pcm=Recording.Decode(clip.Path,2,Rate);
            if (pcm.Length/4 < clip.Count*1600L || pcm.Length/4 > clip.Count*1600L+1024)
                throw Failure.Refuse("decoded sample count differs from the checked frame clock");
            clip.Unchanged();
        }
        List<string> labels = [];
        static string Escape(string value) => WebUtility.HtmlEncode(value);
        foreach (var row in rows)
        {
            string id = row.S("id");
            int a = row.I("startSample"),b = row.I("endSample");
            string reason=string.Join(", ",row.A("reasons").Strings());
            string label=$"{id} {(double)a/Rate:F3}–{(double)b/Rate:F3}s · "+(reason.Length > 0 ? reason : "requested");
            html.Add($"<section><h2>{Escape(label)}</h2><p>{Escape(row.S("text"))}</p><p>{Escape(row.S("direction"))}</p>");
            foreach (var (tag,pad) in new[] {("context",Rate/2),("line",0)})
            {
                string file = $"{id}-{tag}.wav",wav = clip.Destination(folder,file);
                row[tag+"_clip"]=clip.Rel(wav);
                html.Add($"<a href=\"{file}\">{tag} WAV</a><audio controls preload=\"none\" aria-label=\"{id} {tag}\" src=\"{file}\"></audio>");
                if (dry) continue;
                int start = Math.Max(0,a-pad)*4,end = Math.Min(clip.Count*1600,b+pad)*4;
                if (!Previews.SaveReview(wav,Recording.Wav(pcm.AsSpan(start,end-start),2,Rate))) Files.Own(wav,clip.Context.Film);
            }
            labels.Add(label);
            html.Add($"<details><summary>Nano</summary>Isolated · {Escape(row.S("heard"))}"+
                     $"<br>Padded · {Escape(row.S("padded","no retry"))}</details></section>");
        }
        if (!dry)
        {
            clip.Unchanged();
            if (!Previews.SaveReview(page,Encoding.UTF8.GetBytes(string.Join('\n',html)+"</html>"))) Files.Own(page,clip.Context.Film);
            if (ears != null) Advice(clip,rows,keys?.Length > 0,ears,ask);
        }
        foreach (var (row,label) in rows.Zip(labels))
        {
            string[] findings = row.A("findings").Strings();
            clip.Lines.Add($"{label} • {(findings.Length > 0 ? string.Join(" • ",findings) : row.S("text"))} • {row.S("context_clip")}");
        }
    }

    static Recording? Locked(ReviewMovie clip,JsonObject row)
    {
        try
        {
            var events = Files.Load(ReviewMovie.Inside(clip.Context.Out,"performance.json")).Arr();
            var part = events.Select(Data.Obj).FirstOrDefault(e => e.S("id") == row.S("id"));
            if (part == null || part.I("startSample") != row.I("startSample") || part.I("endSample") != row.I("endSample"))
                return null;
            string path = Files.Inside(clip.Context.Root,part.S("path"));
            if (!Files.Regular(path)) path = Voicebank.Recording(clip.Context,part);
            return Files.Sha(path) == part.S("sha256") ? new Recording(path) : null;
        }
        catch (Exception e) when (ReviewFiles.Missing(e)) { return null; }
    }

    static Dictionary<string,Enquiry> Questions(ReviewMovie clip,JsonObject row,bool askedFor,string? ask)
    {
        string where = FormattableString.Invariant($"{clip.Path}@{row.N("startSample")/Rate:F5}:{row.N("endSample")/Rate:F5}");
        var plan = new Dictionary<string,Enquiry>();
        if (ask != null)
        {
            plan["asked"]=new(ask,[new(where,room:.25)]);
            return plan;
        }
        bool differs = !row.B("wordsMatch",true);
        var words = differs ? Differing(row.S("text"),row.S("heard")) : null;
        if (words is { } choice)
        {
            var line = new Recording(where);
            row["words"] = new JsonArray(choice.Caption,choice.Heard);
            plan["wording"]=new("Which does the speaker say?",[line],[choice.Caption,choice.Heard]);
            if (Locked(clip,row) is { } take)
                plan["versus"]=new($"Which recording sounds more like it says \"{choice.Caption}\" than \"{choice.Heard}\"?",[line,take]);
        }
        string written = $"This is one line from a film: \"{row.S("text")}\" ";
        Recording? extended = null;
        if (askedFor || row.N("correlation",1) < .9 || differs && words == null)
            plan["glitch"]=new(written+"Is a word broken by a dropout, a stutter or a click?",[extended=new(where,room:.25)],["yes","no"]);
        if (askedFor || row.N("internalQuietMs") >= 350)
            plan["pause"]=new(written+"Is there a pause that breaks a phrase where a speaker would not normally pause?",
                [extended ?? new(where,room:.25)],["yes","no"]);
        return plan;
    }

    static string[] Findings(JsonObject row,Dictionary<string,JsonObject> reports)
    {
        if (reports.TryGetValue("asked",out var asked)) return [Hearing.Spoken(asked)];
        List<string> found = [];
        if (reports.TryGetValue("wording",out var wording))
        {
            string[] choice = row.A("words").Strings();
            string verdict = wording.S("verdict");
            if (reports.GetValueOrDefault("versus")?.S("verdict") == "B")
                found.Add($"\"{choice[0]}\" is clearer in the locked take, check the trim and mix");
            else if (choice.Contains(verdict)) found.Add($"sounds like \"{verdict}\"");
            else found.Add($"unsure between \"{choice[0]}\" and \"{choice[1]}\"");
        }
        foreach (var (key,clear) in new[] { ("glitch","no glitch heard"),("pause","pauses sound natural") })
            if (reports.TryGetValue(key,out var report))
                found.Add(report.S("verdict") switch
                {
                    "yes" => report.A("answers")[0].Obj().S("heard"),
                    "no" => clear,
                    _ => "unsure about a "+key
                });
        return found.ToArray();
    }

    static void Advice(ReviewMovie clip,JsonObject[] rows,bool askedFor,Listening ears,string? ask)
    {
        List<Dictionary<string,Enquiry>> plans = [];
        JsonObject[] reports;
        try
        {
            foreach (var row in rows) plans.Add(Questions(clip,row,askedFor,ask));
            clip.Unchanged();
            reports=ears.Ask(plans.SelectMany(p => p.Values).ToArray());
        }
        catch (Exception e) when (e is Failure or IOException)
        {
            clip.Data["listening"]="unavailable: "+e.Message;
            clip.Lines.Add("Listening unavailable • "+e.Message+(e is Failure { Next: { } next } ? " • "+next : ""));
            foreach (var (row,plan) in rows.Zip(plans))
                if (plan.Count > 0) Hearing.Note(clip.Context,[plan.First().Value.Clips[0]],line:row.S("id"),error:e.Message);
            return;
        }
        int index=0;
        foreach (var (row,plan) in rows.Zip(plans))
        {
            if (plan.Count == 0) continue;
            var answers=plan.Keys.ToDictionary(key => key,_ => reports[index++]);
            var findings=Findings(row,answers);
            row["findings"]=Data.Array(findings);
            Hearing.Note(clip.Context,[plan.First().Value.Clips[0]],answers.Values.ToArray(),findings,row.S("id"));
            row["listening"]=Data.Array(answers.Values.Select(r => new {question=r["question"],verdict=r["verdict"],
                heard=r.A("answers").Select(a => a.Obj().S("heard"))}));
        }
        clip.Data["listening"]="advice";
    }
}
