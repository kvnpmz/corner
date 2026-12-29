using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.BatchPosts;
using static Gia.BatchMath;

namespace Gia;

/// Keep owner decisions, agent judgments and uncertain matches distinct.
public sealed class BatchLinks(BatchStore store)
{
    public const string FileName="links.json";
    static readonly HashSet<string> Common=Words("""
        a an and are as at be by can do does during for from gets getting goes going has have her him his how in
        into is it its man marv men not of off on one or out own she so that the their them there they this to together two
        until was way what when where while who why will with woman you your gus agent agents after before about
        """).ToHashSet();
    static readonly string[] Priority=["confirmed","judged"];
    static readonly Regex Word=new("[a-z]{3,}");
    static readonly Regex Ending=new("(ing|ions?|ers?|ed|es|s|e|y|al)$");
    readonly Dictionary<string,HashSet<string>> stems=[];

    sealed record Film(int Whole,DateTimeOffset Finished,HashSet<string> Story,HashSet<string> Said);
    sealed record Group(int? Whole,Dictionary<string,JsonObject> Posts)
    {
        public DateTimeOffset Posted;
        public HashSet<string> Words=[];
    }
    sealed record Fit(double Score,List<string> Why);

    internal HashSet<string> Stems(string text)
    {
        if (stems.TryGetValue(text,out var found)) return found;
        var set=Word.Matches(text.ToLowerInvariant().Replace("'s","")).Select(m=>m.Value)
            .Where(w=>!Common.Contains(w)).Select(w=>w.Length>4 ? Ending.Replace(w,"") : w).ToHashSet();
        if (stems.Count<50000) stems[text]=set;
        return set;
    }

    Film? Facts(int n)
    {
        var source=new BatchFilm(store.Context,n);
        var record=new BatchRecords(store).Load(n);
        if (!source.Accepts(record)) return null;
        if (source.Finished() is not DateTimeOffset finished || source.Seconds() is not double seconds || seconds==0) return null;
        var card=source.Card();
        var told=record?["described"] as JsonObject ?? [];
        var story=Stems(string.Join(' ',source.Title,card.GetValueOrDefault("Story"),told.S("caption"),told.S("premise"),
            told.S("setting"),told.S("opening_picture"),told.S("escalation"),told.S("conflict")));
        var said=Stems(string.Join(' ',source.Lines().Select(r=>r.Text)
            .Concat(new[]{"Ending","Setting","Objects"}.Select(k=>card.GetValueOrDefault(k,""))))).Except(story).ToHashSet();
        return new((int)Math.Floor(seconds+1e-6),finished,story,said);
    }

    public JsonObject Decisions() => store.Load(FileName) ??
        new JsonObject {["confirmed"]=new JsonObject(),["judged"]=new JsonObject(),["rejected"]=new JsonObject()};

    double Alike(JsonObject a,JsonObject b)
    {
        string ca=a.S("caption"),cb=b.S("caption");
        if (ca!="" && Space(ca).Equals(Space(cb),StringComparison.OrdinalIgnoreCase)) return 1;
        var x=Stems(ca);
        var y=Stems(cb);
        return x.Count>0 && y.Count>0 ? (double)x.Intersect(y).Count()/x.Union(y).Count() : 0;
    }

    static double Apart(JsonObject a,JsonObject b)
    {
        double gap=Math.Abs((Published(a)-Published(b)).TotalHours);
        return a.B("exact_time") && b.B("exact_time") ? gap : Math.Max(0,gap-12);
    }

    static int? Whole(JsonObject post) => post.S("platform") switch
    {
        "youtube"=>post.I("shown_seconds")-1,"tiktok"=>post.I("shown_seconds"),_=>null
    };

    List<Group> Uploads(List<JsonObject> posts,HashSet<int> lengths,bool single)
    {
        List<Group> groups=[];
        IEnumerable<JsonObject> Ordered() => new[]{"tiktok","youtube","instagram"}.SelectMany(site=>
            posts.Where(p=>p.S("platform")==site).OrderBy(p=>p.S("published"),StringComparer.Ordinal).ThenBy(p=>p.S("id"),StringComparer.Ordinal));
        foreach (var post in single ? posts : Ordered())
        {
            string site=post.S("platform");
            var whole=Whole(post);
            if (whole!=null && !lengths.Contains(whole.Value)) continue;
            Group? best=null;
            (double,double) bestScore=default;
            if (!single)
                foreach (var g in groups)
                {
                    if (g.Posts.ContainsKey(site) || (whole!=null && g.Whole!=null && g.Whole!=whole)) continue;
                    double gap=g.Posts.Values.Min(other=>Apart(post,other));
                    if (gap>13) continue;
                    double like=g.Posts.Values.Max(other=>Alike(post,other));
                    if (like>=.5 && (best==null || (like,-gap).CompareTo(bestScore)>0)) { best=g; bestScore=(like,-gap); }
                }
            if (best!=null) best.Posts[site]=post;
            else groups.Add(new(whole,new() { [site]=post }));
        }
        foreach (var g in groups)
        {
            var exact=g.Posts.Values.Where(p=>p.B("exact_time")).Select(Published).ToArray();
            g.Posted=exact.Length>0 ? exact.Min() : g.Posts.Values.Min(p=>Published(p).AddHours(12));
            g.Words=g.Posts.Values.SelectMany(p=>Stems(p.S("caption"))).ToHashSet();
        }
        return groups;
    }

    static Fit? Score(Film film,Group group,Dictionary<string,double> weight)
    {
        if (group.Posted<film.Finished.AddHours(-6)) return null;
        List<string> why=[];
        double score=0;
        if (group.Whole!=null)
        {
            if (group.Whole!=film.Whole) return null;
            score+=3;
            why.Add($"same length, {group.Whole} s");
        }
        double hours=Math.Max(0,(group.Posted-film.Finished).TotalHours);
        score+=hours<=48 ? 2 : hours<=192 ? 0 : -3;
        why.Add($"posted {hours:F0} h after the film was finished");
        var told=group.Words.Intersect(film.Story).ToArray();
        var said=group.Words.Intersect(film.Said).ToArray();
        double words=Math.Min(8,told.Sum(w=>weight[w])+.3*said.Sum(w=>weight[w]));
        if (group.Whole==null && words<=2) return null;
        if (told.Length+said.Length!=0)
            why.Add("shares "+string.Join(", ",told.Length!=0 ? told.OrderByDescending(w=>weight[w]).ThenBy(w=>w,StringComparer.Ordinal)
                .Take(4) : said.Order(StringComparer.Ordinal).Take(3)));
        return new(score+words,why);
    }

    static IEnumerable<(int Part,int Group,double Lead)> Assign(Dictionary<(int Part,int Group),Fit> table)
    {
        Dictionary<int,int> chosen=[];
        HashSet<int> used=[];
        foreach (var ((n,g),fit) in table.OrderByDescending(k=>k.Value.Score).ThenBy(k=>k.Key))
            if (!chosen.ContainsKey(n) && fit.Score>0 && used.Add(g)) chosen[n]=g;
        double Value(int n,int g) => table.TryGetValue((n,g),out var value) ? value.Score : -99;
        int[] numbers=chosen.Keys.Order().ToArray();
        bool changed;
        do
        {
            changed=false;
            foreach (int a in numbers)
                foreach (int b in numbers)
                    if (a<b && Value(a,chosen[b])+Value(b,chosen[a])>Value(a,chosen[a])+Value(b,chosen[b])+1e-9)
                    {
                        (chosen[a],chosen[b])=(chosen[b],chosen[a]);
                        changed=true;
                    }
        } while (changed);
        var owner=chosen.ToDictionary(k=>k.Value,k=>k.Key);
        foreach (var (n,g) in chosen)
        {
            double rival=0;
            foreach (var ((other,upload),fit) in table)
                if (n==other && upload!=g)
                    rival=Math.Max(rival,owner.TryGetValue(upload,out int holder) ?
                        fit.Score+Value(holder,g)-Value(holder,upload) : fit.Score);
                else if (upload==g && other!=n && !chosen.ContainsKey(other)) rival=Math.Max(rival,fit.Score);
            yield return (n,g,Value(n,g)-rival);
        }
    }

    /// Assign one post per platform per film. Leave low margins visible as guesses.
    public Dictionary<int,JsonObject> Match(Dictionary<(string Site,string Id),JsonObject> posts,IEnumerable<int>? numbers=null)
    {
        Dictionary<int,Film> facts=[];
        foreach (int n in numbers ?? BatchFilm.Parts(store.Context))
            if (Facts(n) is Film film) facts[n]=film;
        var weight=facts.Values.SelectMany(f=>f.Story.Union(f.Said)).GroupBy(w=>w)
            .ToDictionary(g=>g.Key,g=>Math.Log((facts.Count+1d)/g.Count()));
        var saved=Decisions();
        var result=facts.Keys.ToDictionary(n=>n,_=>new JsonObject());
        HashSet<(string,string)> taken=[];
        foreach (var kind in Priority)
            foreach (var (key,sites) in saved.O(kind))
                foreach (var (site,item) in sites.Obj())
                {
                    int n=int.Parse(key);
                    if (!result.TryGetValue(n,out var row)) result[n]=row=[];
                    var entry=item.Obj();
                    string id=entry.S("id");
                    if (row.ContainsKey(site) || !taken.Add((site,id))) continue;
                    row[site]=Data.Object(new {id,state=kind,why=new[]{entry.S("why")},other_edit=entry.B("other_edit")});
                }
        var refused=saved.O("rejected").SelectMany(k=>k.Value.Obj().SelectMany(s=>s.Value.Strings()
            .Select(id=>(int.Parse(k.Key),s.Key,id)))).ToHashSet();
        var lengths=facts.Values.Select(f=>f.Whole).ToHashSet();
        foreach (bool single in new[]{false,true})
        {
            var groups=Uploads(posts.Where(k=>!taken.Contains(k.Key)).Select(k=>k.Value).ToList(),lengths,single);
            Dictionary<(int,int),Fit> table=[];
            foreach (var (n,film) in facts)
                for (int i=0;i<groups.Count;++i)
                {
                    var group=groups[i];
                    if (group.Posts.Any(p=>result[n].ContainsKey(p.Key) || refused.Contains((n,p.Key,p.Value.S("id"))))) continue;
                    var fit=Score(film,group,weight);
                    if (fit==null) continue;
                    if (single && group.Posts.Values.First() is var item && item.B("exact_time") &&
                        result[n].Any(s=>s.Value.Obj().S("state")!="uncertain" &&
                            posts.TryGetValue((s.Key,s.Value.Obj().S("id")),out var other) &&
                            other.B("exact_time") && Apart(item,other)<=1))
                    {
                        fit=fit with { Score=fit.Score+2 };
                        fit.Why.Add("posted within an hour of its other posts");
                    }
                    table[(n,i)]=fit;
                }
            foreach (var (n,i,lead) in Assign(table))
            {
                var fit=table[(n,i)];
                var group=groups[i];
                bool sure=fit.Score>=(group.Whole==null ? 8 : 5) && lead>=3;
                if (!sure && group.Posts.Count==1 && group.Whole==null && fit.Score<5) continue;
                foreach (var (site,post) in group.Posts)
                {
                    string id=post.S("id");
                    taken.Add((site,id));
                    result[n][site]=Data.Object(new
                    {
                        id,state=sure ? "matched" : "uncertain",why=fit.Why,score=Rounded(fit.Score,1),lead=Rounded(lead,1),other_edit=false
                    });
                }
            }
        }
        return result;
    }

    public void Decide(Dictionary<(string Site,string Id),JsonObject> posts,int n,string site,string id,string why,
        string kind="confirmed",bool otherEdit=false)
    {
        string label=Label(site);
        if (!posts.ContainsKey((site,id)))
            throw new Failure($"No {label} post {id} in any saved capture. Copy the ID from the end of its address.");
        if (!BatchFilm.Parts(store.Context).Contains(n)) throw new Failure($"Part {n} is not a finished film.");
        using var guard=store.Lock("links");
        var saved=Decisions();
        string part=n.ToString();
        var refused=saved.O("rejected").O(part).A(site);
        if (kind=="judged" && (saved.O("confirmed").Any(k=>k.Value.Obj()[site] is JsonObject old &&
            (k.Key==part || old.S("id")==id)) || refused.Strings().Contains(id)))
            throw new Failure("The owner has already decided about this. Only the owner can change it.");
        foreach (var name in Priority)
            foreach (var (key,sites) in saved.O(name))
                if (sites.Obj().O(site).S("id")==id || key==part) sites.Obj().Remove(site);
        var entry=Data.Object(new {id,why,date=store.Today});
        if (otherEdit) entry["other_edit"]=true;
        saved.Field(kind).Field(part)[site]=entry;
        int pos=Array.IndexOf(refused.Strings(),id);
        if (pos>=0) refused.RemoveAt(pos);
        store.Save(FileName,saved);
    }

    public void Reject(int n,string site,string id)
    {
        _=Label(site);
        using var guard=store.Lock("links");
        var saved=Decisions();
        var denied=saved.Field("rejected").Field(n.ToString());
        var row=(denied[site] ??= new JsonArray()).Arr();
        if (!row.Strings().Contains(id)) row.Add(id);
        foreach (var kind in Priority)
        {
            var slot=saved.O(kind).O(n.ToString());
            if (slot.O(site).S("id")==id) slot.Remove(site);
        }
        store.Save(FileName,saved);
    }

    public static (DateTimeOffset Posted,bool Exact) PostedTime(JsonObject post,IEnumerable<JsonObject> siblings)
    {
        var noon=Published(post);
        if (post.B("exact_time")) return (noon,true);
        var near=siblings.Where(p=>p.B("exact_time")).Select(Published).Where(t=>Math.Abs((t-noon).TotalHours)<38);
        return (near.DefaultIfEmpty(noon).MinBy(t=>(t-noon).Duration()),false);
    }
}
