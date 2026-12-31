using System.Text.Json.Nodes;
using static Gia.BatchFresh;
using static Gia.BatchMath;
using static Gia.BatchPages;
using static Gia.BatchPosts;
using static Gia.BatchStore;

namespace Gia;

/// Build the full answers for the learning commands.
public sealed class BatchAnswers(BatchStore store)
{
    readonly BatchRecords records=new(store);
    readonly BatchFresh fresh=new(store);
    readonly BatchLearn learn=new(store);
    static readonly Dictionary<string,string> States=new()
    {
        ["confirmed"]="confirmed by the owner",["judged"]="an agent compared the caption with the film",
        ["matched"]="length, time and words agree and nothing else fits",["uncertain"]="only a guess, so it is left out of every comparison"
    };

    public IEnumerable<string> Missing(JsonObject now,int[] undescribed,IEnumerable<string> gaps)
    {
        yield return now.S("text");
        foreach (var gap in gaps) yield return gap;
        foreach (var (site,why) in fresh.LastAttempt()) yield return $"The last collection got nothing new from {Label(site)}: {why}.";
        if (fresh.Current(now).Count==0)
        {
            yield return $"TO DO: newer numbers. Tell the owner: \"{Request}\"";
            yield return $"       Then run, up to three times: gia batch refresh --wait {store.Knobs.O("data").N("wait_minutes")}";
        }
        if (undescribed.Length!=0)
        {
            yield return $"TO DO: {BatchFresh.Parts(undescribed)} {(undescribed.Length==1 ? "has" : "have")} no description of the finished film yet.";
            yield return "       Run: gia batch describe --missing";
        }
    }

    public string[] Learn()
    {
        using var guard=store.Lock("learn");
        var report=records.Refresh();
        var data=BatchResults.Load(store,remember:true);
        var (found,saved)=learn.Update(data);
        var now=fresh.State(data.Captures);
        new BatchPages(store).Publish(found,saved,now);
        new BatchIdeas(store).Index();
        List<string> lines=[];
        if (report.New.Count+report.Changed.Count>0)
            lines.Add($"Measured {BatchFresh.Parts(report.New.Concat(report.Changed).Order())}.");
        lines.AddRange(Missing(now,fresh.Undescribed(saved),fresh.Coverage(data.Table,saved).Concat(Moved(found))));
        lines.AddRange([$"Compared {found.A("films").Count} films and wrote","  "+store.PathAt(Learnings),"  "+store.PathAt(Brief)]);
        return lines.ToArray();
    }

    public string[] Replay(string path,DateTimeOffset asOf)
    {
        path=Files.Inside(store.Context.Home,Path.GetFullPath(path));
        if (Directory.Exists(path) && Directory.EnumerateFileSystemEntries(path).Any())
            throw new Failure($"{path} is not empty. Name a new folder.");
        if (path==store.Learning || path.StartsWith(store.Learning+"/",StringComparison.Ordinal))
            throw new Failure("Choose a folder outside the real records.");
        var target=new BatchStore(store.Context,path,asOf);
        target.Folder(path);
        var write=new BatchRecords(target);
        foreach (var r in records.Everything().Values)
            if (r["film"] is JsonObject film && film.S("finished") is {Length:>0} made && When(made)<=asOf)
                write.Save(r.Merge(new JsonObject { ["intended"]=null }));
        if (store.Load(BatchLinks.FileName) is JsonObject links) target.Save(BatchLinks.FileName,links);
        var data=BatchResults.Load(target,asOf);
        var (found,saved)=new BatchLearn(target).Update(data);
        new BatchPages(target).Publish(found,saved,new BatchFresh(target).State(data.Captures));
        return [FormattableString.Invariant($"With what was known on {asOf:MMMM d 'at' HH:mm}: {found.A("films").Count} films compared."),
            "  "+target.PathAt(Learnings),"  "+target.PathAt(Brief)];
    }

    public string[] Ask(string measure,string? yes=null,string? no=null,bool traits=false)
    {
        if (traits)
            return ["A condition compares one of these with a value, for example: goon_first <= 5 and stakes = high",
                "  "+string.Join(", ",learn.KnownTraits().Order(StringComparer.Ordinal))];
        var data=BatchResults.Load(store);
        var saved=records.Everything();
        var only=BatchLearn.Scope(data.Table,saved,store.First);
        if (string.IsNullOrEmpty(yes))
        {
            var (found,looked)=learn.Leads(data.Table,saved,only,[measure],true);
            return [$"{Capital(BatchResults.Measures[measure].Name)}: {looked} comparisons, strongest first. With that many, some look good by accident.",
                ..found.Take(15).Select(LeadLine).DefaultIfEmpty("Nothing stands out.")];
        }
        var question=Data.Object(new
        {
            ask=yes,yes,no,measure,yes_is="films with "+yes,no_is=string.IsNullOrEmpty(no) ? "the others" : "films with "+no
        });
        var entry=learn.Judge(data.Table,saved,"ask",question,only);
        var main=MainResult(entry);
        return [$"{Capital(Say(entry.S("strength")))}: {BatchLearn.Strengths[entry.S("strength")]}.",
            ..entry.A("platforms").Select(p=>ResultLine(entry,p.Obj())),
            $"- Films: {Films(main.A("yes").Select(Data.Int),20)} against {Films(main.A("no").Select(Data.Int),20)}."];
    }

    public IEnumerable<string> Stories()
    {
        var saved=records.Everything();
        yield return "Every story so far, newest first.";
        foreach (var n in RecentFilms(saved,saved.Count).Reverse())
        {
            var told=Told(saved,n);
            var details=string.Join(", ",new[]{told.S("family"),told.S("place")}.Where(s=>s!=""));
            yield return $"{RecentStory(saved,n)} ({(details=="" ? "planned" : details)})";
        }
    }

    static string Clip(string text,int count) => string.Concat(text.EnumerateRunes().Take(count));

    public IEnumerable<string> Posts(bool all)
    {
        var data=BatchResults.Load(store);
        int shown=0;
        HashSet<(string,string)> used=[];
        foreach (var (n,row) in data.Matches.OrderByDescending(k=>k.Key))
            foreach (var (site,slot) in row)
            {
                string id=slot.Obj().S("id"),state=slot.Obj().S("state");
                used.Add((site,id));
                if (!all && state!="uncertain") continue;
                shown++;
                var post=data.Posts.GetValueOrDefault((site,id)) ?? [];
                yield return $"Part {n} {records.Load(n)?.S("title")} on {Label(site)}: {state}";
                yield return $"  \"{Clip(post.S("caption"),90)}\" {Clip(post.S("published"),16)} {post.S("url")}";
                yield return "  because: "+string.Join("; ",slot.Obj().A("why").Strings());
                if (state=="uncertain")
                {
                    yield return $"  If it is right: gia batch confirm {n} {site} {id}";
                    yield return $"  If it is wrong: gia batch reject {n} {site} {id}";
                }
            }
        if (shown==0) yield return "No match needs checking.";
        var since=data.Posts.Where(p=>used.Contains(p.Key)).Select(p=>Published(p.Value)).DefaultIfEmpty(DateTimeOffset.MaxValue).Min();
        var loose=data.Posts.Where(k=>!used.Contains(k.Key) && Published(k.Value)>=since)
            .Select(k=>k.Value).OrderByDescending(p=>p.S("published"),StringComparer.Ordinal).Take(12).ToArray();
        if (loose.Length==0 || !all && !data.Matches.Any(k=>k.Key>=store.First && k.Value.Count is >0 and <3)) yield break;
        yield return "";
        yield return "Posts from the same weeks that belong to no episode:";
        foreach (var p in loose) yield return $"  {Label(p.S("platform"))} {p.S("id")} {Clip(p.S("published"),10)} \"{Clip(p.S("caption"),70)}\"";
        yield return "If one of them shows an episode: gia batch confirm N PLATFORM ID";
    }

    public string Decide(string verb,int n,string site,string post,string? reason,bool edit)
    {
        string id=post.Contains('/') ? Id(post) : post;
        var links=new BatchLinks(store);
        if (verb=="reject")
        {
            links.Reject(n,site,id);
            return $"Remembered: {Label(site)} {id} does not show Part {n}.";
        }
        bool judged=verb=="link";
        links.Decide(Collect(Captures(store)),n,site,id,judged || !string.IsNullOrEmpty(reason) ? reason! : "confirmed by the owner",
            judged ? "judged" : "confirmed",edit);
        return judged ? $"Noted as an agent's judgment: {Label(site)} {id} shows Part {n}. The owner can overrule it." :
            $"Remembered: {Label(site)} {id} shows Part {n}.";
    }

    static string Reading(JsonObject s)
    {
        (string Key,string Label,string Unit)[] pairs=[("views","views",""),("stayed","stayed","%"),("viewed","viewed","%"),
            ("completion","full video","%"),("watch","watched"," s"),("share_rate","shares per 1,000",""),
            ("save_rate","saves per 1,000",""),("followers","followers","")];
        return string.Join(", ",pairs.Where(k=>s[k.Key]!=null).Select(k=>Num(s.N(k.Key),k.Unit)+" "+k.Label));
    }

    public IEnumerable<string> Film(int n)
    {
        var record=records.Load(n) ?? throw new Failure($"Part {n} has no record. Run gia batch learn first.");
        var told=record["described"] as JsonObject ?? [];
        var meant=record["intended"] as JsonObject ?? [];
        var m=record["measured"] as JsonObject ?? [];
        yield return $"Part {n} • {record.S("title")}";
        if (record["film"] is JsonObject {Count:>0} film)
            yield return $"  {film.S("path")}, {m.N("seconds"):F1} s, {film.S("state")}, description {records.State(record)}";
        if (told.Count>0)
        {
            yield return "  "+told.S("premise");
            yield return "  "+string.Join(", ",Fields.Where(k=>told.S(k.Key)!="").Select(k=>k.Value+": "+told.S(k.Key)));
            string twists=string.Join("; ",(told["twists"] as JsonArray ?? []).Select(t=>$"{t.Obj()["at"]} s {t.Obj().S("what")}"));
            yield return $"  clear at {told["premise_clear_at"]?.ToString() ?? "?"} s, turns at {Plain(told["turns"] ?? new JsonArray())}, twists: {(twists=="" ? "none" : twists)}";
            if (told.S("rhyme")!="") yield return "  rhyme: "+told.S("rhyme");
        }
        if (m["opening_line"] is JsonObject opening)
        {
            yield return $"  first line at {m["first_word_at"]} s, {opening.S("speaker")}: {opening.S("text")}";
            yield return $"  goon first at {m["goon_first"]?.ToString() ?? "—"} s, {m.I("goon_count")} times";
        }
        if (meant.Count>0)
        {
            yield return $"  meant to be: {meant.S("lane")} {meant.S("family")}. {meant.S("direction")}";
            if (meant["test"] is JsonObject test)
            {
                bool? delivered=BatchLearn.Check(records.Traits(record),test.S("condition"));
                yield return $"  tries out: {test.S("asked_for")} Delivered: {delivered?.ToString() ?? "None"}";
            }
        }
        var row=BatchResults.Load(store).Table.GetValueOrDefault(n) ?? [];
        foreach (string site in Sites)
        {
            if (row[site] is not JsonObject p) { yield return $"  {Label(site)}: no post found"; continue; }
            yield return $"  {Label(site)}: {Clip(p.S("caption"),70)} ({p.S("id")}, {States[p.S("state")]}{(p.B("other_edit") ? ", another edit" : "")})";
            yield return $"    posted {When(p.S("published")):yyyy-MM-dd HH:mm}{(p.B("exact_time") ? "" : ", the hour is taken from another platform or assumed")}";
            var last=p.A("seen")[^1].Obj();
            foreach (var (name,_,low,_,_) in BatchResults.Checkpoints)
            {
                if (p.O("at")[name] is JsonObject point)
                {
                    string when=point.B("approximate") ? $" (roughly, read at {Math.Round(point.N("age"))} h)" : "";
                    yield return $"    after {name}{when}: {Reading(point)}";
                }
                else yield return $"    after {name}: "+(last.N("age")>=low ?
                    "missing, nobody collected numbers around that time" : "not that old when it was last read");
            }
            yield return $"    latest, after {last.N("age"):F0} h: {Reading(last)}";
        }
    }
}
