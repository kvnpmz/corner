using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.Data;

namespace Gia;

public static partial class Status
{
    static (string Heading,string Text) Notes(string text,string? sha)
    {
        var groups=new List<(string Hash,string Text)>();
        string heading="",words="";
        void End() { if (words.Trim().Length>0) groups.Add((heading,words.Trim())); }
        foreach (string line in text.ReplaceLineEndings("\n").Split('\n'))
        {
            if (!line.StartsWith(Packet.Heading,StringComparison.Ordinal)) { words+=line+"\n"; continue; }
            End();
            heading=line[Packet.Heading.Length..].Trim();
            words="";
        }
        End();
        string ours=string.Join("\n",groups.Where(g=>sha!=null && g.Hash==sha).Select(g=>g.Text));
        if (ours.Length>0) return ("Notes on this movie",ours);
        var (name,latest)=groups.Count>0 ? groups[^1] : ("","nobody has written anything yet");
        return (name.Length>0 ? "No notes on this movie yet. The latest are about "+name[..Math.Min(12,name.Length)] :
            "Notes that name no movie",latest);
    }

    static (string Cut,string[] Files)? Since(Context ctx,int n,JsonArray attempts)
    {
        if (!Repository.Present(ctx)) return null;
        var movies=new List<(long When,string Kind,string Commit)>();
        foreach (var row in attempts.Select(Gia.Data.Obj))
            if (row["movie"]!=null && row["commit"]!=null && DateTimeOffset.TryParse(row.S("ended"),out var end)
                && Regex.IsMatch(row.S("commit"),@"^[\da-f]{40,64}$"))
                movies.Add((end.ToUnixTimeSeconds(),"candidate",row.S("commit")));
        try
        {
            foreach (string row in Repository.Git(ctx,"for-each-ref","--format=%(committerdate:unix) %(refname:lstrip=3) %(objectname)",
                         $"refs/gia/part{n}/candidate",$"refs/gia/part{n}/workprint").Split('\n'))
            {
                var fields=row.Split(' ');
                if (fields.Length==3 && long.TryParse(fields[0],out long time)) movies.Add((time,fields[1],fields[2]));
            }
            if (movies.Count==0) return null;
            var (_,kind,id)=movies.Max();
            string path=$"films/{n}/";
            var changes=Repository.Git(ctx,"diff","--name-only","-z",id,"--",path)+"\0"+
                Repository.Git(ctx,"ls-files","-z","-o","--exclude-standard","--",path);
            return (kind,changes.Split('\0',StringSplitOptions.RemoveEmptyEntries)
                .Where(p=>p.StartsWith(path,StringComparison.Ordinal)).Select(p=>p[path.Length..])
                .Where(p=>!p.StartsWith("out/") && !p.EndsWith(".partial.mp4")).Distinct().Order(StringComparer.Ordinal).ToArray());
        }
        catch (Exception e) when (ReviewFiles.Missing(e)) { return null; }
    }

    /// Bring the original decisions, approved hash, timeline and newest notes into the next revision.
    public static (string[] Lines,JsonObject Data) ResumeLines(Context ctx,int n,JsonObject now,string? candidate,bool brief)
    {
        ctx.Episode=n;
        string folder=ctx.Film;
        if (!Directory.Exists(folder)) return ([],new());
        string PathOf(string name) => Files.Inside(folder,name);
        string[] names=["brief.md","card.md","script.md","voices.lua","out/approved.json","scene.lua","set.lua","blocking.lua",
            "sound.lua","checks.lua","out/prepared.json","out/work/early/night/workprint.mp4","out/"+ReleaseFiles.ReviewName(ctx.Out,n),
            "out/checks/review-packet.md","notes.md"];
        var files=names.Where(name=>Files.Singular(PathOf(name))).ToArray();
        var info=Object(new {folder,files,candidate_sha256=candidate,@fixed=System.Array.Empty<string>(),references=System.Array.Empty<string>()});
        var lines=new List<string>{folder+" • "+string.Join(", ",files)};
        if (candidate!=null) lines.Add("Candidate SHA-256 • "+candidate);
        if (!brief && Files.Singular(Contracts.Contract(ctx,n))) lines.Add($"Live map • gia inspect --map {n}");
        try
        {
            var sections=Briefs.Sections(Briefs.Split(Contracts.Text(PathOf("brief.md")),"the brief").Film);
            foreach (var (section,title) in new[]{("Story","Story"),("Fixed","Fixed in the brief • later owner notes take precedence"),
                         ("References","References in the brief")})
            {
                string value=sections.GetValueOrDefault(section,"").ReplaceLineEndings("\n");
                string[] entries=value.Length>0 ? value.Split('\n') : [];
                info[section.ToLowerInvariant()]=Node(entries);
                if (entries.Length==0) continue;
                lines.Add(title);
                if (section=="Story") entries=[string.Join(" ",entries)];
                if (entries.Length>16 || entries.Sum(s=>s.Length)>3200)
                    lines.Add($"  See brief.md or --json for all {entries.Length} lines");
                else lines.AddRange(entries);
            }
        }
        catch (Exception e) when (ReviewFiles.Missing(e)) { lines.Add("No readable brief here. Recover the owner’s decisions before changing the film."); }
        int first=-1,frames=0;
        if (!brief)
        foreach (string name in new[]{"out/performance.json","out/shots.json","out/checks/audio-review.json"})
        {
            string path=PathOf(name);
            if (!Files.Singular(path)) continue;
            try
            {
                var data=Files.Load(path);
                if (name.EndsWith("performance.json"))
                {
                    var entries=data.Arr().Select(Gia.Data.Obj).Select(row=>new object[]{row.S("id"),row.S("speaker"),row.I("start"),row.I("end"),row.S("text")}).ToArray();
                    info["lines"]=Node(entries);
                    first=lines.Count;
                    lines.Add("Lines as locked • ID, speaker, first and last frame");
                    lines.AddRange(entries.Select(a=>$"  {a[0]} {a[1]} {a[2]}-{(int)a[3]-1} {a[4]}"));
                }
                else if (name.EndsWith("shots.json"))
                {
                    frames=data.Obj().I("frames");
                    var shots=data.Obj().A("shots").Select(Gia.Data.Obj).ToArray();
                    info["shots"]=Node(shots.Select(shot=>shot.S("id")));
                    lines.Add("Shots • "+string.Join(", ",shots.Select(s=>$"{s.S("id")} {s.I("start")}-{s.I("end")-1}")));
                }
                else if (candidate!=null && data.Obj().S("sha256")==candidate && frames>0)
                {
                    var rows=Dialogue.Flagged(data.Obj(),frames);
                    info["inspect"]=Node(rows.Select(row=>row.S("id")));
                    if (rows.Length>0) lines.Add($"gia review {n} --speech --listen • "+Jobs.Clip(string.Join(", ",rows.Select(Dialogue.Because)),200));
                }
            }
            catch (Exception e) when (ReviewFiles.Missing(e)) { lines.Add("Unreadable "+Path.GetFileName(path)); }
        }
        if (now["approved"]!=null)
        {
            info["approved"]=now.S("approved");
            lines.Add("Approved by the owner • "+now.S("approved"));
        }
        var rounds=Attempts.Rounds(ctx);
        if (Since(ctx,n,rounds) is var (kind,changes))
        {
            info["changed"]=Node(changes);
            lines.Add($"Changed since the last {kind} • "+(changes.Length>0 ? Jobs.Clip(string.Join(", ",changes),400) : "nothing"));
        }
        var warnings=Jobs.Read(Verification.Receipt(ctx))?["warnings"] as JsonArray ??
            Jobs.Read(Verification.Receipt(ctx,false))?["warnings"] as JsonArray ?? [];
        info["warnings"]=Node(warnings);
        foreach (var warning in warnings.OfType<JsonObject>().Take(6))
            lines.Add(Jobs.Clip($"Open warning • {warning["check"]} • {warning["message"]}",300));
        if (warnings.Count>6) lines.Add($"{warnings.Count-6} more warnings in --json");
        if (rounds.Count>0)
        {
            info["rounds"]=rounds.Count;
            lines.Add($"On record • {Attempts.Count(rounds.Count)}, gia evidence {n} --history lists them");
        }
        if (files.Contains("notes.md"))
        {
            var (about,text)=Notes(File.ReadAllText(PathOf("notes.md")),candidate);
            if (text.Length>1200) { about+=" (last 1200 characters)"; text=text[^1200..]; }
            info["notes_tail"]=Regex.Replace(text.Trim(),@"\s+"," ");
            lines.Add($"{about} • {info["notes_tail"]}");
        }
        if (first>=0 && lines.Count+4>=60)
        {
            lines.RemoveRange(first,1+info.A("lines").Count);
            lines.Insert(first,"Locked dialogue and frames in --json");
        }
        return (lines.ToArray(),info);
    }
}
