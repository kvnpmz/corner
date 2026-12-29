using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using static Gia.BatchMath;
using static Gia.BatchFresh;

namespace Gia;

public sealed partial class BatchPlans
{
    static readonly Regex PrivateNumbers=new(@"\d\s*%|\bper cent\b|\bpercent\b|\b(views|retention|subscribers|algorithm|analytics|completion rate|stayed to watch|swipe)\b",
        RegexOptions.IgnoreCase|RegexOptions.CultureInvariant);

    static int[] Based(JsonObject entry) => entry.A("builds_on").Select(Data.Int).ToArray();

    double Close(string a,string b)
    {
        var x=links.Stems(a);
        var y=links.Stems(b);
        return x.Count>3 && y.Count>3 ? (double)x.Intersect(y).Count()/Math.Min(x.Count,y.Count) : 0;
    }

    public string[] Problems(JsonObject batch,JsonObject plan,Dictionary<int,JsonObject> saved)
    {
        var asked=new BatchLearn(store).Questions();
        int[] parts=batch.O("episodes").Keys().Select(int.Parse).ToArray();
        List<string> wrong=[];
        var extra=plan.Keys().Except(parts.Select(n=>$"part{n}")).Order(StringComparer.Ordinal).ToArray();
        if (extra.Length>0) wrong.Add(string.Join(", ",extra)+" is not part of this batch.");
        Dictionary<int,JsonObject> taken=[];
        foreach (int n in parts)
        {
            if (plan[$"part{n}"] is not JsonObject entry)
            {
                wrong.Add($"Part {n}: its block [part{n}] is missing.");
                continue;
            }
            var unknown=entry.Keys().Except(Fields).Order(StringComparer.Ordinal).ToArray();
            if (unknown.Length>0) wrong.Add($"Part {n}: unknown field {string.Join(", ",unknown)}.");
            var bad=entry.Where(k=>Fields.Contains(k.Key) && (k.Key=="builds_on" ?
                k.Value is not JsonArray array || array.Any(v=>!v.IsInt()) : !k.Value.IsString())).Select(k=>k.Key).ToArray();
            if (bad.Length!=0)
            {
                wrong.Add($"Part {n}: check {string.Join(", ",bad)}. Give builds_on as a list of part numbers and use quoted text for the other fields.");
                continue;
            }
            string lane=entry.S("lane");
            bool owned=batch.O("episodes").O(n.ToString()).S("start")!="free";
            if ((lane==Owner)!=owned)
            {
                wrong.Add($"Part {n}: "+(owned ? "there is a script or brief already, so its lane is \"owner\"." :
                    "there is no script or brief yet, so choose one of "+string.Join(", ",LaneNames)+"."));
                continue;
            }
            if (lane==Owner) continue;
            taken[n]=entry;
            string text=entry.S("direction");
            int size=Words(text).Length;
            if (size is <12 or >90) wrong.Add($"Part {n}: the direction has {size} words. Say in 12 to 90 words where to look for the idea.");
            foreach (string field in new[]{"direction","wish"})
            {
                var hit=PrivateNumbers.Match(entry.S(field));
                if (hit.Success)
                    wrong.Add($"Part {n}: the {field} says \"{hit.Value}\". Say what the story should be, not how films performed. "+
                        "Scripts are kept in Git and the numbers stay private.");
            }
            foreach (string field in new[]{"family","place"})
            {
                var options=store.Words.O(field).O("values");
                if (!options.ContainsKey(entry.S(field)))
                    wrong.Add($"Part {n}: {field} \"{entry.S(field)}\" is not one of: {string.Join(", ",options.Keys())}.");
            }
            int[] based=Based(entry);
            if (lane!="experiment" && based.Length==0)
                wrong.Add($"Part {n}: name the film or films it builds on, such as builds_on = [37].");
            foreach (int m in based.Where(m=>!saved.ContainsKey(m) || parts.Contains(m)))
                wrong.Add($"Part {n}: it builds on Part {m}, which has no record.");
            string test=entry.S("test"),side=entry.S("side");
            if (test!="" && (!asked.ContainsKey(test) || side is not ("yes" or "no")))
                wrong.Add($"Part {n}: test \"{test}\", side \"{side}\" is unknown. Copy the name of a question and a side, yes or no, from the brief.");
            else if (test!="" && asked.O(test).B("fixed"))
                wrong.Add($"Part {n}: \"{test}\" is about a fixed rule. It is never put to a test.");
            else if (test!="" && asked.O(test).S("guide",side)!=side)
                wrong.Add($"Part {n}: side \"{side}\" of \"{test}\" goes against a rule of the owner. {asked.O(test).S("guide_says")}");
            else if (side!="" && test=="") wrong.Add($"Part {n}: a side without a test.");
            foreach (int m in BatchPages.RecentFilms(saved,saved.Count))
                if (!parts.Contains(m) && Close(text,BatchPages.Told(saved,m).S("premise"))>.6)
                    wrong.Add($"Part {n}: the direction retells Part {m}, \"{saved[m].S("title")}\". Take the kind of story, not the story.");
        }
        var lanes=batch.A("lanes").Strings();
        if (taken.Count>0 && !taken.Values.Select(k=>k.S("lane")).Order().SequenceEqual(lanes.Order()))
            wrong.Add("The lanes of this batch are "+string.Join(", ",lanes)+". You may swap them between episodes.");
        wrong.AddRange(Diversity(taken,saved,parts));
        return wrong.ToArray();
    }

    IEnumerable<string> Diversity(Dictionary<int,JsonObject> taken,Dictionary<int,JsonObject> saved,int[] parts)
    {
        int most=Math.Max(1,(taken.Count*2+4)/5);
        foreach (var (field,label) in new[]{("family","story type"),("place","place")})
            foreach (string v in taken.Values.Select(e=>e.S(field)).Where(v=>v!="").Distinct().Order(StringComparer.Ordinal))
            {
                var who=taken.Where(k=>k.Value.S(field)==v).Select(k=>k.Key).ToArray();
                if (who.Length>most) yield return $"{BatchFresh.Parts(who)} share the {label} \"{v}\". At most {most} of {taken.Count} may.";
            }
        foreach (int m in taken.Values.SelectMany(Based).Distinct().Order())
        {
            var who=taken.Where(k=>Based(k.Value).Contains(m)).Select(k=>k.Key).ToArray();
            if (who.Length>most) yield return $"{BatchFresh.Parts(who)} all build on Part {m}. At most {most} of {taken.Count} may.";
        }
        var earlier=saved.Where(k=>!parts.Contains(k.Key)).ToDictionary();
        foreach (string v in BatchPages.WornOut(earlier).Where(k=>k.Field=="family").Select(k=>k.Value))
        {
            var who=taken.Where(k=>k.Value.S("family")==v).Select(k=>k.Key).ToArray();
            if (who.Length>1) yield return $"{BatchFresh.Parts(who)} all use the story type \"{v}\", which came up too often lately. Use it once at most.";
        }
        foreach (int a in taken.Keys.Order())
            foreach (int b in taken.Keys.Where(b=>a<b).Order())
                if (Close(taken[a].S("direction"),taken[b].S("direction"))>.6)
                    yield return $"Parts {a} and {b} have almost the same direction.";
    }

    /// Share the approved direction and creative advice with the writer, leaving all performance data private.
    string Assignment(JsonObject batch,JsonObject plan,int n,JsonObject found,Dictionary<int,JsonObject> saved,JsonObject questions)
    {
        var entry=plan.O($"part{n}");
        var parts=batch.O("episodes").Keys().Select(int.Parse).ToArray();
        string based=BatchPages.Listed(Based(entry).Select(m=>
            $"{saved[m].S("title")} ({Path.ChangeExtension(Contracts.Master(store.Context,m),"md")})"));
        string about=entry.S("lane") switch
        {
            "proven"=>"This kind of story has worked before"+(based!="" ? ", for example in "+based : "")+
                ". Bring a new premise. It must not feel like a sequel or a copy.",
            "variation"=>$"It starts from something that worked in part: {based}. Keep what was good about it and tell a new story. The direction says what is different this time.",
            _=>$"{store.Name} has hardly done this before, so be bold within its rules."
        };
        string writing=Files.Inside(store.Context.Home,"guides","WRITING.md");
        string family=entry.S("family"),place=entry.S("place");
        List<string> lines=[$"# The direction for Part {n}","",
            $"For the agents who write and plan this episode. {writing} decides what {store.Name} is, and it wins if anything here disagrees with it.","",
            "## Where to look for the idea","",entry.S("direction").Trim(),"",
            $"* Kind of story: {family}. {store.Words.O("family").O("values").S(family)}",
            $"* Mostly set: {place}. {store.Words.O("place").O("values").S(place)}","",about,""];
        if (entry.S("wish")!="") lines.AddRange(["## What the owner asked for","",entry.S("wish").Trim(),""]);
        if (entry.S("test")!="")
            lines.AddRange(["## Keep this through every rewrite","",questions.O(entry.S("test")).S("try_"+entry.S("side")),"",
                "This is being tried out on purpose, so the finished film has to do it. Everything else is open.",""]);
        var liked=BatchPages.Guidance(found).Select(k=>k.Entry).Where(e=>e.S("strength") is "strong" or "fair")
            .Take(3).Select(e=>"* "+e.S("if_"+e.S("side"))).ToArray();
        if (liked.Length>0)
            lines.AddRange(["## What has gone down well","",..liked,"","These are tendencies. A funnier idea beats them.",""]);
        lines.AddRange(["## Already told","","Tell a different story from these:",""]);
        foreach (int m in BatchPages.RecentFilms(saved,15).Where(m=>!parts.Contains(m)).Reverse())
        {
            string premise=BatchPages.Told(saved,m).S("premise");
            lines.Add("* "+(premise!="" ? premise : (saved[m]["intended"] as JsonObject)?.S("direction")));
        }
        var others=parts.Where(m=>m!=n && plan.O($"part{m}").S("direction")!="")
            .Select(m=>$"* Part {m}: {plan.O($"part{m}").S("direction").Trim()}").ToArray();
        if (others.Length!=0) lines.AddRange(["","Other episodes are being written at the same time. Leave these to them:","",..others]);
        return string.Join('\n',lines)+"\n";
    }

    public JsonObject Check(string name)
    {
        var batch=Load(name) ?? throw new Failure($"There is no batch {name}. Run gia batch prepare {name} first.");
        if (batch.S("state") is not ("planning" or "planned")) throw new Failure($"Batch {name} has started, so its plan is fixed.");
        var plan=ReadPlan(name);
        var found=store.Load(Home(name,BatchLearn.Findings)).Obj();
        using var guard=store.Lock("learn");
        var saved=records.Everything();
        var wrong=Problems(batch,plan,saved);
        if (wrong.Length>0) throw new Failure("The plan is not ready:\n- "+string.Join("\n- ",wrong));
        var asked=new BatchLearn(store).Questions();
        var numbers=batch.O("episodes").Keys().Select(int.Parse).ToArray();
        foreach (int n in numbers)
            if (BatchFilm.Master(store.Context,n)!=null || saved.GetValueOrDefault(n)?.O("film").S("state")=="released")
                throw new Failure($"Part {n} is not free. It has already been released.");
        foreach (int n in numbers)
        {
            var entry=plan.O($"part{n}");
            var mine=batch.O("episodes").O(n.ToString());
            string lane=entry.S("lane");
            mine["lane"]=lane;
            var intended=Data.Object(new {batch=name,lane,planned=BatchStore.Iso(store.Now),brief=batch.S("brief"),why=entry.S("why")});
            if (lane!=Owner)
            {
                string text=Assignment(batch,plan,n,found,saved,asked);
                mine["page"]=store.Write(Home(name,$"part{n}.md"),text);
                mine["page_sha"]=Files.Digest(text);
                foreach (var field in new[]{"builds_on","family","place","direction","wish"})
                    if (field=="builds_on" ? entry.A(field).Count!=0 : entry.S(field)!="") intended[field]=entry[field]!.DeepClone();
                if (entry.S("test") is {Length:>0} question)
                {
                    var q=asked.O(question);
                    string side=entry.S("side");
                    intended["test"]=Data.Object(new {question,side,ask=q.S("ask"),condition=q.S(side),asked_for=q.S("try_"+side)});
                }
            }
            records.Plan(n,intended);
        }
        batch["state"]="planned";
        batch["planned"]=BatchStore.Iso(store.Now);
        Save(batch);
        return batch;
    }
}
