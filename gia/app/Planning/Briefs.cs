using System.Text.RegularExpressions;

namespace Gia;

/// Assemble a brief from the planner's own film section and the shared production instructions.
public static class Briefs
{
    public const string Film = "## This film";
    public const string Shared = "## How to work";
    private const string Guide = "Brief.md";
    private static readonly Regex Mark = new(@"\n+<!-- gia brief 1, shared text ([0-9a-f]{64}) -->\s*\z");
    private static readonly Regex Mention = new(@"(?<![\w./-])(?:/workspace/|\.\./|archive/|films/|masters/|library/|app/|house/|reference/)[\w./+-]*\w");

    public static string PathFor(Context ctx,int n) => Contracts.PathFor(ctx,n,"brief.md");
    internal static string GuidePath(Context ctx,string name)
    {
        var local = ctx.PathTo("guides",name);
        return Path.Exists(local) ? local : Files.Inside(ctx.Home,"guides",name);
    }

    private static string Series(Context ctx) => ctx.Settings.Text("series.name","GIA");
    private static Regex Head(Context ctx) => new(
        @"^# (?:" + Regex.Escape(Series(ctx)) + @"|The Corner) • Part (?<n>\S+)(?: • (?<title>.+?))?[ \t\r]*$",RegexOptions.Multiline);

    private static int[] Find(string text,string label) =>
        Regex.Matches(text,"^"+Regex.Escape(label)+@"[ \t\r]*$",RegexOptions.Multiline).Select(m => m.Index).ToArray();

    public static (string Intro,string Film,string Shared) Split(string text,string name)
    {
        var starts = Find(text,Film);
        var ends = Find(text,Shared);
        if (starts.Length != 1 || ends.Length != 1 || ends[0] < starts[0])
            throw Failure.Refuse($"{name} needs one \"{Film}\" section followed by one \"{Shared}\" section");
        return (text[..starts[0]],text[starts[0]..ends[0]],text[ends[0]..]);
    }

    public static (string Intro,string Film,string Shared) Template(Context ctx) =>
        Split(Contracts.Text(GuidePath(ctx,Guide)).Replace("\r\n","\n").Replace("{{series}}",Series(ctx)),Guide);

    /// Identify only the shared portions, independent of the planner's title and story.
    public static string Fingerprint(Context ctx,string text)
    {
        var (intro,_,shared) = Split(Mark.Replace(text,"\n"),"the brief");
        intro = Head(ctx).Replace(intro,m => m.Value.Split(" • ",3)[0]+" • Part "+m.Groups["n"].Value,1);
        return Files.Digest(intro.Trim()+"\n\n"+shared.Trim());
    }

    public static string Compose(Context ctx,int n,string title,string film,string? earlier = null)
    {
        var (intro,_,shared) = earlier == null ? Template(ctx) : Split(Mark.Replace(earlier,"\n"),"the brief");
        if (earlier != null)
            intro = Head(ctx).Replace(intro,m => $"{m.Value.Split(" • ",3)[0]} • Part {n} • {title}",1);
        string Fill(string text) => text.Replace("{{N}}",n.ToString()).Replace("{{title}}",title);
        var brief = Fill(intro)+film.Replace("{{N}}",n.ToString()).Trim()+"\n\n"+Fill(shared).Trim()+"\n";
        return brief+$"\n<!-- gia brief 1, shared text {Fingerprint(ctx,brief)} -->\n";
    }

    public static (string? Title,string Film) Supplied(Context ctx,string text)
    {
        text = text.Replace("\r\n","\n");
        var head = Head(ctx);
        var title = head.Match(text).Groups["title"].Value.Trim();
        var starts = Find(text,Film);
        var ends = Find(text,Shared);
        if (starts.Length > 1 || ends.Length > 1)
            throw Failure.Refuse($"Keep one \"{Film}\" section in the file");
        if (ends.Length == 1 && (starts.Length == 0 || ends[0] < starts[0]))
            throw Failure.Refuse($"Put the film's own text under \"{Film}\"");
        var film = starts.Length == 0 ? Film+"\n"+head.Replace(text,"") : text[starts[0]..(ends.Length == 0 ? text.Length : ends[0])];
        return (title.Length > 0 && !title.Contains("{{") ? title : null,Mark.Replace(film,""));
    }

    public static Dictionary<string,string> Sections(string film)
    {
        var parts = Regex.Split(film,@"^### +(.+?)[ \t\r]*$",RegexOptions.Multiline);
        var answers = new Dictionary<string,string>();
        for (int i = 1; i+1 < parts.Length; i += 2) answers[parts[i]] = parts[i+1].Trim();
        return answers;
    }

    /// Report every reason the draft cannot yet start production.
    public static string[] Problems(Context ctx,string text,int n)
    {
        var found = new List<string>();
        var head = Head(ctx).Match(text);
        if (!head.Success || head.Groups["n"].Value != n.ToString())
            found.Add($"The first heading must be \"# {Series(ctx)} • Part {n} • title\"");
        else if (string.IsNullOrWhiteSpace(head.Groups["title"].Value)) found.Add("The film has no title");
        var marks = Regex.Matches(text,@"\{\{.*?\}\}|\{\{|\}\}",RegexOptions.Singleline)
            .Select(m => m.Value[..Math.Min(m.Length,40)]).Distinct().ToArray();
        if (marks.Length > 0)
        {
            var list = string.Join(", ",marks);
            found.Add("unfinished placeholders "+list[..Math.Min(list.Length,200)]);
        }
        var other = Regex.Matches(text,@"(?:episodes/part|films/)(\d+)").Where(m => m.Groups[1].Value != n.ToString())
            .OrderBy(m => m.Groups[1].Length).ThenBy(m => m.Groups[1].Value).FirstOrDefault();
        if (other != null) found.Add($"paths of another episode, {other.Value}, use films/{n}");
        if (Regex.IsMatch(text,@"episodes/part(?!\d)|films/(?!\d|part\d+\.mp4)"))
            found.Add($"an episode path without its number, use films/{n}");
        if (Regex.IsMatch(text,@"(?<![\w./-])next/(?:EPISODE|SCRIPT|PROMPT|candidate|cues|voices|checks|work|media|run|build)"))
            found.Add($"a path in next/, the retired layout, use films/{n}");
        string film;
        try { film = Split(text,"the brief").Film; }
        catch (Failure error) { return [..found,error.Message]; }
        foreach (var (name,body) in Sections(film))
            if (body.Length == 0) found.Add($"nothing is written under \"### {name}\"");
        var mark = Mark.Match(text);
        if (!mark.Success) found.Add("It was not written by gia prompt save, so its shared text cannot be trusted");
        else if (mark.Groups[1].Value != Fingerprint(ctx,text)) found.Add($"The shared text outside \"{Film}\" was changed");
        return found.ToArray();
    }

    public static string[] Cautions(Context ctx,int n,string text)
    {
        var found = new List<string>();
        var missing = Mention.Matches(text).Select(m => m.Value).Distinct().Where(name =>
        {
            if (Regex.IsMatch(name,$@"films/{n}(?!\d)")) return false;
            var original = Regex.Match(name,@"^films/part([1-9]\d*)\.mp4$");
            if (original.Success && int.TryParse(original.Groups[1].Value,out var part))
                return !File.Exists(Contracts.Master(ctx,part));
            if (Path.Exists(Path.Combine(ctx.Root,name))) return false;
            return !name.StartsWith("archive/corner/",StringComparison.Ordinal) ||
                !Path.Exists(Path.Combine(ctx.Settings.Text("paths.archive"),name[15..]));
        }).Take(4).ToArray();
        if (missing.Length > 0) found.Add("not found on this machine "+string.Join(", ",missing));
        try
        {
            var mark = Mark.Match(text);
            if (mark.Success && mark.Groups[1].Value != Fingerprint(ctx,Compose(ctx,n,"x",Film+"\nx")))
                found.Add($"Its shared text is older than {Guide}, saving it again brings it up to date");
            var gone = Sections(Template(ctx).Film).Keys.Except(Sections(Split(text,"the brief").Film).Keys).ToArray();
            if (gone.Length > 0) found.Add("no section "+string.Join(", ",gone));
        }
        catch (Failure error) { found.Add(error.Message); }
        return found.ToArray();
    }

    public static (string? Text,string? Digest) Saved(Context ctx,int n)
    {
        string path = PathFor(ctx,n);
        if (!Path.Exists(path)) return (null,null);
        string text = Contracts.Text(path);
        return (text,Files.Digest(text));
    }

    private static string? Name(Context ctx,string? text)
    {
        var title = Head(ctx).Match(text ?? "").Groups["title"].Value;
        return title.Length > 0 ? title : null;
    }

    public static string? Title(Context ctx,int n) => Name(ctx,Saved(ctx,n).Text);

    public static string Draft(Context ctx,int n,string text,string? title=null,string? earlier=null)
    {
        var (found,film) = Supplied(ctx,text);
        title = Regex.Replace((title ?? found ?? "").Trim(),@"\s+"," ");
        if (title.Length == 0)
            throw Failure.Usage($"Please name the film with --title, or start the file with \"# {Series(ctx)} • Part {n} • title\"");
        var brief = Compose(ctx,n,title,film,earlier);
        var wrong = Problems(ctx,brief,n);
        if (wrong.Length != 0) throw Failure.Refuse("Finish the brief first. "+string.Join(". ",wrong));
        return brief;
    }

    /// Check the current revision again inside the claim lock, even after a successful preview.
    public static (string Text,string Digest,string State,bool Running) Save(
        Context ctx,int n,string text,string? title,string? replace,bool preview)
    {
        using var claim = preview ? null : Locks.Take(ctx,"new",-1);
        Contracts.Between(ctx);
        var (word,why,hint) = Contracts.State(ctx,n);
        bool running = word == "production";
        using var film = running && !preview ? Locks.Film(ctx,n) : null;
        if (running)
        {
            Contracts.Guard(ctx,n);
            if (replace == null)
                throw Failure.Refuse($"{why}. To revise its brief, add --replace and the SHA-256 that gia prompt check {n} prints",hint);
        }
        else if (word is not ("free" or "planned")) throw Failure.Refuse(why,hint);
        var (old,sha) = Saved(ctx,n);
        if (old != null && replace == null)
            throw Failure.Refuse($"Part {n} already has a brief, SHA-256 {sha}. Name that SHA-256 with --replace to revise it",$"gia prompt check {n}");
        if (replace != sha)
            throw Failure.Refuse(old == null ? $"Part {n} has no brief to replace" :
                $"The brief changed since you read it, it is now SHA-256 {sha}",$"gia prompt check {n}");
        var brief = Draft(ctx,n,text,title ?? Supplied(ctx,text).Title ?? Name(ctx,old),running ? old : null);
        string state = preview ? "checked, not written" : old == null ? "new plan" : "revision";
        if (running)
        {
            var history = Contracts.PathFor(ctx,n,"out","briefs",sha![..12]+".md");
            if (Path.Exists(history))
            {
                if (Contracts.Text(history) != old) throw Failure.Refuse($"Different brief already stored at {history}");
            }
            else if (!preview) Contracts.Write(ctx,history,old!);
        }
        if (!preview) Contracts.Write(ctx,PathFor(ctx,n),brief,old != null);
        return (brief,Files.Digest(brief),state,running);
    }
}
